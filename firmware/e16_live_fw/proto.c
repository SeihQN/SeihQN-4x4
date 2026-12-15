/*
 * E16 Live firmware: messages from Live and drawing. See proto.h.
 */
#include "proto.h"

#include <string.h>

#include "font_bold.h"

/* ------------------------------------------------------------------ settings */

/* LED rings. The stock firmware never drives a channel above ~85 (leds.h);
 * Live sends 0-127 per channel, scaled to 0-LED_MAX here. */
#define LED_MAX             60
#define RING_FIRST_LED      0   /* LED where an arc starts (0 = as wired) */
#define RING_CLOCKWISE      1   /* 1: arcs grow clockwise */

/* Label screen layout (bold 7x12 font). */
#define TITLE_Y             0
#define SEPARATOR_Y         12
#define ROW_Y0              14
#define ROW_PITCH           12
#define COLUMN_WIDTH        32
#define LABEL_CHARS         4
#define TITLE_CHARS         16
#define TITLE_PITCH         8   /* 16 x 8 = 128: title characters 4k start over knob column k */

/* Extra characters for the labels (same size as the bold font):
 * 0x7F = stop button (small square, as on an empty clip slot in Live),
 * 0x80 = play triangle. */
#define CHAR_STOP           0x7F
#define CHAR_PLAY           0x80
static const uint16_t icon_stop[FONTB_WIDTH] = {0x000, 0x0F8, 0x0F8, 0x0F8, 0x0F8, 0x0F8, 0x000};
static const uint16_t icon_play[FONTB_WIDTH] = {0x000, 0x1FC, 0x0F8, 0x070, 0x020, 0x000, 0x000};

/* ------------------------------------------------------------------ state */

static const uint8_t HEADER[] = {0xF0, 0x00, 0x21, 0x5B, 0x02, 0x01, 0x06};

static uint8_t fb_main[FB_BYTES];          /* what the display shows */
static uint8_t *fb = fb_main;            /* where drawing goes (v17: the new view while it slides in) */
static bool hold_flush;                /* v21: proto_tick() doesn't send to the display (see tick_flush) */
static uint8_t dirty_pages;             /* bit per page that changed since the last flush */
static uint8_t sysex[SYSEX_BUF];
static size_t sysex_len;
static bool in_sysex;
static bool overflow;
static bool connected;
static uint8_t unpacked[FB_BYTES + 8];

/* v36: beat boxes (see cmd_beat_boxes) */
#define BB_MAX              8
static uint8_t bb_n;                    /* boxes (0 = off) */
static uint8_t bb_rect[BB_MAX][4];      /* x, y, w, h on the screen (outline included) */
static bool bb_playing;
static bool bb_fillup;                  /* v37: boxes 1..the playing beat all filled (the bar fills up), not one moving box */
static bool bb_blink;                   /* v38: empty again halfway each beat (on the off-beat): the boxes pulse with the beat */
static uint16_t bb_msgs;                /* v39: how many 06 19 have come in (the report tells Live, to spot lost ones) */
static bool bb_countdown;               /* v39: the playing beat's box and every box after it filled: beat 1 = all, the last beat = the last box (the bar counts down) */
static uint32_t bb_bar_ms, bb_start;    /* bar length; hw_millis() when the bar started */
static int bb_shown = -1;               /* the box filled now (-1 = none) */

/* Bar lines (v6): under each cell in line_cells a line grows from 0 to the
 * full width over one bar, on the E16's own clock. Live sends the bar length
 * and where in the bar it is with each styled-labels message. */
#define BAR_LINES           0       /* v28: no growing line under playing clips (they flip every beat) */
static unsigned line_cells;
static uint32_t bar_ms;
static uint32_t bar_start;              /* hw_millis() when the bar started */
static uint8_t line_width[16];          /* what is drawn now, per cell */
#define LINE_FULL           (COLUMN_WIDTH - 2)
#define NAME_SLOTS_ALL      20      /* 4 title columns + 16 cells */
#define LINE_OFFSET         10          /* pixel row just under the text (1 px below the baseline) */
static bool names_active;              /* v7: the full-name screen is shown */
static bool sliding;                   /* v16: a slide between two views is running */

/* ------------------------------------------------------------------ helpers */

static size_t unpack7(const uint8_t *in, size_t len, uint8_t *out, size_t max)
{
    size_t n = 0;
    for (size_t i = 0; i < len; i += 8) {
        uint8_t prefix = in[i];
        for (size_t j = 1; j < 8 && i + j < len; j++) {
            if (n >= max) {
                return n;
            }
            out[n++] = (uint8_t)(in[i + j] | ((prefix >> (j - 1)) & 1 ? 0x80 : 0));
        }
    }
    return n;
}

/* Drawing is limited to this box (a scrolling name stays inside its cell). */
static int clip_x0 = 0, clip_x1 = FB_WIDTH - 1, clip_y0 = 0, clip_y1 = FB_PAGES * 8 - 1;

static void set_pixel(int x, int y, bool on)
{
    if (x < clip_x0 || x > clip_x1 || y < clip_y0 || y > clip_y1) {
        return;
    }
    uint8_t *byte = &fb[(y / 8) * FB_WIDTH + x];
    uint8_t bit = (uint8_t)(1u << (y % 8));
    *byte = on ? (uint8_t)(*byte | bit) : (uint8_t)(*byte & ~bit);
    dirty_pages |= (uint8_t)(1u << (y / 8));
}

static void text_pitch(int x, int y, const char *text, int max_chars, bool black, int pitch);

static const uint16_t *glyph_of(unsigned char c)
{
    if (c == CHAR_STOP) {
        return icon_stop;
    }
    if (c == CHAR_PLAY) {
        return icon_play;
    }
    if (c < FONTB_FIRST || c > FONTB_LAST) {
        c = c == 0x92 ? ' ' : '?';   /* 0x92: the E16 font's invisible character */
    }
    return fontb[c - FONTB_FIRST];
}

void proto_text(int x, int y, const char *text, int max_chars, bool black)
{
    text_pitch(x, y, text, max_chars, black, FONTB_WIDTH);
}

static void text_pitch(int x, int y, const char *text, int max_chars, bool black, int pitch)
{
    for (int i = 0; text[i] && (max_chars < 0 || i < max_chars); i++) {
        const uint16_t *glyph = glyph_of((unsigned char)text[i]);
        for (int col = 0; col < FONTB_WIDTH; col++) {
            uint16_t bits = glyph[col];
            for (int row = 0; row < FONTB_HEIGHT; row++) {
                if (bits >> row & 1) {
                    set_pixel(x + i * pitch + col, y + row, !black);
                }
            }
        }
    }
}

void proto_clear(void)
{
    memset(fb, 0, FB_BYTES);
    dirty_pages = 0xFF;
}

void proto_flush(void)
{
    for (int page = 0; page < FB_PAGES; page++) {
        if (dirty_pages & (1u << page)) {
            hw_display_page(page, &fb_main[page * FB_WIDTH]);
        }
    }
    dirty_pages = 0;
}

const uint8_t *proto_framebuffer(void)
{
    return fb;
}

bool proto_connected(void)
{
    return connected;
}

/* ------------------------------------------------------------------ commands */

/* Tell Live a screen is on the display, so it can send the next one
 * (06 5D 'L'): screens never queue up on the way. */
static void send_drawn(void)
{
    static const uint8_t drawn[] = {0xF0, 0x00, 0x21, 0x5B, 0x02, 0x01, 0x06, 0x5D, 'L', 0xF7};
    hw_send(drawn, sizeof(drawn));
}

/* v24: the setup page's settings, as Live sends them (first byte: format 1).
 * The E16 uses the slide times and name speed itself and keeps the whole
 * block, so it can save it and hand it back to Live after power-on. */
#define SETTINGS_MAX        32
static uint8_t settings_blob[SETTINGS_MAX];
static size_t settings_len;
static uint32_t ticker_px_per_s = 24;   /* name scrolling speed */
static int slide_ms_x = 170;            /* 0 = no slide */
static int slide_ms_y = 100;

static int title_style = 1;             /* v26: titles / scene names: 0 flat, 1 round disc, 2 left side round */

static void apply_settings(void)
{
    if (settings_len < 6 || settings_blob[0] != 1) {
        return;
    }
    slide_ms_x = settings_blob[1] | settings_blob[2] << 8;
    slide_ms_y = settings_blob[3] | settings_blob[4] << 8;
    slide_ms_x = slide_ms_x > 2000 ? 2000 : slide_ms_x;
    slide_ms_y = slide_ms_y > 2000 ? 2000 : slide_ms_y;
    if (settings_blob[5] >= 1) {
        ticker_px_per_s = settings_blob[5];
    }
    if (settings_len >= 12 && settings_blob[11] <= 2) {
        title_style = settings_blob[11];
    }
}

/* 7-bit packing for messages to Live: a byte with the top bits, then 7 bytes. */
static size_t pack7(const uint8_t *in, size_t len, uint8_t *out)
{
    size_t o = 0;
    for (size_t i = 0; i < len; i += 7) {
        uint8_t top = 0;
        size_t at = o++;
        for (size_t j = 0; j < 7 && i + j < len; j++) {
            top |= (uint8_t)((in[i + j] >> 7) << j);
            out[o++] = in[i + j] & 0x7F;
        }
        out[at] = top;
    }
    return o;
}

static void send_reply(uint8_t cmd, const uint8_t *data, size_t len)
{
    uint8_t msg[16 + SETTINGS_MAX * 2];
    size_t n = 0;
    static const uint8_t head[] = {0xF0, 0x00, 0x21, 0x5B, 0x02, 0x01, 0x06};
    memcpy(msg, head, sizeof(head));
    n = sizeof(head);
    msg[n++] = cmd;
    msg[n++] = 'L';
    n += pack7(data, len, &msg[n]);
    msg[n++] = 0xF7;
    hw_send(msg, n);
}

static void write_fb(size_t offset, const uint8_t *data, size_t n)
{
    for (size_t i = 0; i < n && offset + i < FB_BYTES; i++) {
        size_t at = offset + i;
        if (fb[at] != data[i]) {
            fb[at] = data[i];
            dirty_pages |= (uint8_t)(1u << (at / FB_WIDTH));
        }
    }
}

/* v35: where arcs start can be set from Live (06 18), e.g. 4 when the E16 is
 * turned 90 degrees left, so an arc still starts at the top as you see it.
 * Back to the default on every hello, so a script that doesn't send it gets arcs as before. */
static int ring_first = RING_FIRST_LED;

int proto_ring_start(void)
{
    return ring_first;
}

static void cmd_enter(void)
{
    ring_first = RING_FIRST_LED;
    bb_n = 0;   /* v36 */
    bb_shown = -1;
    /* Same answer as the stock firmware (06 53), plus 'L' and our version so a
     * script can tell this firmware apart. */
    static const uint8_t ack[] = {0xF0, 0x00, 0x21, 0x5B, 0x02, 0x01, 0x06, 0x53, 'L', PROTO_VERSION, 0xF7};
    hw_send(ack, sizeof(ack));
    connected = true;
    if (settings_len) {
        send_reply(0x13, settings_blob, settings_len);   /* v24: the settings saved on the E16 */
    }
}

static uint8_t scale(uint8_t v)
{
    if (v > 127) {
        v = 127;
    }
    return (uint8_t)((v * LED_MAX + 63) / 127);
}

static int ring_led(int position)
{
    int led = RING_CLOCKWISE ? ring_first + position : ring_first - position;
    return ((led % RING_LEDS) + RING_LEDS) % RING_LEDS;
}

/* v31: what each ring shows (base), and an overlay that lights some of its
 * LEDs in another colour on top (e.g. red sides for a muted track). Drawing
 * the ring again clears the overlay; Live sends it again after the ring. */
static uint8_t ring_base[RINGS][RING_LEDS][3];
static unsigned overlay_mask[RINGS];
static uint8_t overlay_rgb[RINGS][3];
static unsigned overlay2_mask[RINGS];   /* v33: a second overlay (e.g. solo on top of mute) */
static uint8_t overlay2_rgb[RINGS][3];
static unsigned overlay3_mask[RINGS];   /* v34: a third overlay (mute, solo and playing at once) */
static uint8_t overlay3_rgb[RINGS][3];
static uint8_t ring_pulse[RINGS];   /* v32: brightness 0-255 of the base (0 = as sent) */

static void ring_set(int ring, int led, uint8_t r, uint8_t g, uint8_t b)
{
    ring_base[ring][led][0] = r;
    ring_base[ring][led][1] = g;
    ring_base[ring][led][2] = b;
    unsigned k = ring_pulse[ring] ? ring_pulse[ring] : 255;
    hw_led(ring, led, (uint8_t)(r * k / 255), (uint8_t)(g * k / 255), (uint8_t)(b * k / 255));
}

static void ring_show(int ring)
{
    unsigned k = ring_pulse[ring] ? ring_pulse[ring] : 255;
    for (int led = 0; led < RING_LEDS; led++) {
        if (overlay_mask[ring] >> led & 1) {
            hw_led(ring, led, overlay_rgb[ring][0], overlay_rgb[ring][1], overlay_rgb[ring][2]);
        } else if (overlay2_mask[ring] >> led & 1) {
            hw_led(ring, led, overlay2_rgb[ring][0], overlay2_rgb[ring][1], overlay2_rgb[ring][2]);
        } else if (overlay3_mask[ring] >> led & 1) {
            hw_led(ring, led, overlay3_rgb[ring][0], overlay3_rgb[ring][1], overlay3_rgb[ring][2]);
        } else {
            hw_led(ring, led, (uint8_t)(ring_base[ring][led][0] * k / 255), (uint8_t)(ring_base[ring][led][1] * k / 255),
                   (uint8_t)(ring_base[ring][led][2] * k / 255));
        }
    }
}

/* amount 0-16383 lights an arc of whole LEDs (rounded).
 * bipolar: the arc grows from the middle LED either way (8192 = centre). */
static void draw_ring(int ring, uint8_t r, uint8_t g, uint8_t b, unsigned amount, bool bipolar)
{
    if (ring < 0 || ring >= RINGS) {
        return;
    }
    if (amount > 16383) {
        amount = 16383;
    }
    r = scale(r);
    g = scale(g);
    b = scale(b);
    uint8_t level[RING_LEDS] = {0};   /* 0-255 brightness per position */
    if (!bipolar) {
        unsigned lit = (amount * RING_LEDS + 8191u) / 16383u;   /* rounded to whole LEDs */
        for (unsigned p = 0; p < RING_LEDS; p++) {
            level[p] = p < lit ? 255 : 0;
        }
    } else {
        int centre = RING_LEDS / 2;
        int offset = (int)amount - 8192;   /* -8192 .. 8191 */
        unsigned span256 = (unsigned)((offset < 0 ? -offset : offset) * (RING_LEDS / 2) * 256 / 8192);
        level[centre] = 255;   /* the centre always shows */
        for (int k = 0; k < RING_LEDS / 2; k++) {
            unsigned start = (unsigned)k * 256u;
            uint8_t v = span256 >= start + 256u ? 255 : span256 > start ? (uint8_t)(span256 - start) : 0;
            int p = offset < 0 ? centre - 1 - k : centre + 1 + k;
            if (p >= 0 && p < RING_LEDS) {
                level[p] = v;
            }
        }
    }
    overlay_mask[ring] = 0;
    overlay2_mask[ring] = 0;
    overlay3_mask[ring] = 0;
    for (int p = 0; p < RING_LEDS; p++) {
        ring_set(ring, ring_led(p),
                 (uint8_t)(r * level[p] / 255), (uint8_t)(g * level[p] / 255), (uint8_t)(b * level[p] / 255));
    }
}

static void cmd_rings(const uint8_t *payload, size_t len)
{
    size_t n = unpack7(payload, len, unpacked, sizeof(unpacked));
    for (size_t i = 0; i + 7 <= n; i += 7) {
        const uint8_t *g = &unpacked[i];
        draw_ring(g[0], g[1], g[2], g[3], ((unsigned)g[4] << 7) | g[5], g[6] != 0);
    }
    hw_leds_changed();
}

/* 06 16 (v30): rings as patterns, 7-bit packed groups of (ring, LEDs 0-6,
 * LEDs 7-13, LEDs 14-15, r, g, b): the LEDs whose bit is set light up in the
 * colour, the others go dark. LED numbers as wired (no rotation). */
static void cmd_ring_patterns(const uint8_t *payload, size_t len)
{
    size_t n = unpack7(payload, len, unpacked, sizeof(unpacked));
    for (size_t i = 0; i + 7 <= n; i += 7) {
        const uint8_t *g = &unpacked[i];
        int ring = g[0];
        if (ring >= RINGS) {
            continue;
        }
        unsigned mask = (unsigned)(g[1] & 0x7F) | (unsigned)(g[2] & 0x7F) << 7 | (unsigned)(g[3] & 0x03) << 14;
        uint8_t r = scale(g[4]), gg = scale(g[5]), b = scale(g[6]);
        overlay_mask[ring] = 0;
        overlay2_mask[ring] = 0;
        overlay3_mask[ring] = 0;
        for (int led = 0; led < RING_LEDS; led++) {
            bool on = mask >> led & 1;
            ring_set(ring, led, on ? r : 0, on ? gg : 0, on ? b : 0);
        }
    }
    hw_leds_changed();
}

/* 06 17 (v31): overlays, packed groups as 16: (ring, LED bits 0-6, 7-13,
 * 14-15, r, g, b). Those LEDs show the colour on top of the ring until the
 * ring is drawn again; no bits = no overlay. */
static void cmd_ring_overlays(const uint8_t *payload, size_t len)
{
    size_t n = unpack7(payload, len, unpacked, sizeof(unpacked));
    for (size_t i = 0; i + 7 <= n; i += 7) {
        const uint8_t *g = &unpacked[i];
        int ring = g[0] & 0x0F;
        int layer = g[0] >> 4;   /* v33: ring + 16 = the second overlay; v34: ring + 32 = the third */
        if (g[0] >= 3 * RINGS) {
            continue;
        }
        unsigned mask = (unsigned)(g[1] & 0x7F) | (unsigned)(g[2] & 0x7F) << 7 | (unsigned)(g[3] & 0x03) << 14;
        uint8_t *rgb = layer == 2 ? overlay3_rgb[ring] : layer == 1 ? overlay2_rgb[ring] : overlay_rgb[ring];
        if (layer == 2) {
            overlay3_mask[ring] = mask;
        } else if (layer == 1) {
            overlay2_mask[ring] = mask;
        } else {
            overlay_mask[ring] = mask;
        }
        rgb[0] = scale(g[4]);
        rgb[1] = scale(g[5]);
        rgb[2] = scale(g[6]);
        ring_show(ring);
    }
    hw_leds_changed();
}

static void fill(int x, int y, int w, int h)
{
    for (int yy = y; yy < y + h; yy++) {
        for (int xx = x; xx < x + w; xx++) {
            set_pixel(xx, yy, true);
        }
    }
}

/* The label screen. title_inverted: bit k = title column k (characters
 * 4k..4k+3) white with black text; cells_inverted: bit i = label i. */
static void draw_labels(size_t n, unsigned title_inverted, unsigned cells_inverted, bool columns)
{
    char text[TITLE_CHARS + 1];
    proto_clear();
    memset(line_width, 0, sizeof(line_width));
    for (int k = 0; k < 4; k++) {
        if (title_inverted >> k & 1) {
            fill(k * COLUMN_WIDTH, TITLE_Y, COLUMN_WIDTH - 1, FONTB_HEIGHT);
        }
    }
    if (n >= TITLE_CHARS && columns) {
        /* Styled labels: 4 names of 4 characters, one per knob column, with a gap */
        for (int k = 0; k < 4; k++) {
            memcpy(text, &unpacked[k * 4], 4);
            text[4] = 0;
            proto_text(k * COLUMN_WIDTH + (title_inverted >> k & 1 ? 1 : 0), TITLE_Y, text, 4, title_inverted >> k & 1);
        }
    } else if (n >= TITLE_CHARS) {
        /* Plain labels: one title line across the full width */
        memcpy(text, unpacked, TITLE_CHARS);
        text[TITLE_CHARS] = 0;
        text_pitch(0, TITLE_Y, text, TITLE_CHARS, false, TITLE_PITCH);
    }
    for (int x = 0; x < FB_WIDTH; x += 2) {
        set_pixel(x, SEPARATOR_Y, true);   /* dotted line under the title */
    }
    for (int i = 0; i < 16; i++) {
        size_t at = TITLE_CHARS + (size_t)i * LABEL_CHARS;
        if (at + LABEL_CHARS > n) {
            break;
        }
        memcpy(text, &unpacked[at], LABEL_CHARS);
        text[LABEL_CHARS] = 0;
        int x = (i % 4) * COLUMN_WIDTH, y = ROW_Y0 + (i / 4) * ROW_PITCH;
        bool inverted = cells_inverted >> i & 1;
        if (inverted) {
            fill(x, y - 1, COLUMN_WIDTH - 1, ROW_PITCH);
        }
        proto_text(x + (inverted ? 1 : 0), y, text, LABEL_CHARS, inverted);
    }
    proto_flush();
    send_drawn();
}

static void cmd_labels(const uint8_t *payload, size_t len)
{
    line_cells = 0;
    sliding = false;
    names_active = false;
    draw_labels(unpack7(payload, len, unpacked, sizeof(unpacked)), 0, 0, false);
}

/* 06 0B (E16 Live): labels as 06 03, then 3 bytes: title columns inverted
 * (bits 0-3), labels 1-8 inverted, labels 9-16 inverted. */
static void cmd_styled_labels(const uint8_t *payload, size_t len)
{
    names_active = false;
    size_t n = unpack7(payload, len, unpacked, sizeof(unpacked));
    size_t base = TITLE_CHARS + 16 * LABEL_CHARS;
    unsigned title = n > base ? unpacked[base] : 0;
    unsigned cells = (n > base + 1 ? unpacked[base + 1] : 0) | (n > base + 2 ? (unsigned)unpacked[base + 2] << 8 : 0);
    /* v6: cells with a bar line (2 bytes), bar length in ms (2), ms into the bar (2) */
    line_cells = 0;
    if (n >= base + 9) {
        const uint8_t *e = &unpacked[base + 3];
        unsigned cells_lines = e[0] | (unsigned)e[1] << 8;
        uint32_t length = e[2] | (uint32_t)e[3] << 8;
        uint32_t into = e[4] | (uint32_t)e[5] << 8;
        if (cells_lines && length >= 100) {
            line_cells = cells_lines;
            bar_ms = length;
            bar_start = hw_millis() - (into % length);
        }
    }
    draw_labels(n < base ? n : base, title, cells, true);
    proto_tick();   /* the lines at once */
}

/* ------------------------------------------------------------------ v7: full names, scrolling */

#define NAME_MAX            16
#define NAME_SLOTS          20      /* 0-3: title columns, 4-19: the 16 cells */
#define TICKER_GAP          12      /* pixels between the end of a name and its repeat */
#define CELL_TEXT_WIDTH     (COLUMN_WIDTH - 3)  /* 29 px: 4 characters fit, 3 px gap to the next cell */
#define DRUM                1       /* scrolling names look printed round a turning drum */

/* Drum, left side only: screen column u of a strip `width` pixels wide shows
 * the name at arc position offset + drum_arc16(u, width) / 16. The right half
 * is flat; the left half is a quarter cylinder of radius width/2 (x = R sin a,
 * arc = R a), so letters squeeze together as they roll away on the left.
 * ASIN_T[i] = (asin(-1 + i/32) + pi/2) * 1024. */
static const uint16_t ASIN_T[33] = {
    0, 257, 364, 447, 517, 580, 637, 690, 740, 787, 832, 875, 917, 958, 997, 1035, 1072,
    1109, 1145, 1180, 1215, 1249, 1283, 1317, 1350, 1383, 1415, 1448, 1480, 1512, 1544, 1576, 1608};

static int drum_arc16(int u, int width)
{
    /* x = (u + 0.5 - R) / R with R = width / 2, worked in 1/64ths */
    int twice_r = width;                                   /* 2R */
    int x64 = ((2 * u + 1 - twice_r) * 64) / twice_r;      /* -64 .. 64 */
    if (x64 >= 0) {
        /* flat: arc = R*pi/2 + x*R  (R*pi/2 = 1608 * R / 1024) */
        return (1608 * twice_r * 8) / 1024 + (x64 * twice_r * 8) / 64;
    }
    int t = x64 + 64;                                      /* 0 .. 64 -> table 0 .. 32 */
    int i = t / 2, frac = t % 2;
    int asin1024 = ASIN_T[i] + (i < 32 ? (ASIN_T[i + 1] - ASIN_T[i]) * frac / 2 : 0);
    return (asin1024 * twice_r * 8) / 1024;                /* arc * 16 = asin * R * 16 */
}

/* v26: round the whole drum, both sides narrowing: x from -1 to 1 maps to
 * arc = (asin(x) + pi/2) * R. For x > 0, asin(x) + pi/2 = pi - (asin(-x) + pi/2). */
static int disc_arc16(int u, int width)
{
    int twice_r = width;
    int x64 = ((2 * u + 1 - twice_r) * 64) / twice_r;      /* -64 .. 64 */
    int neg = x64 > 0;
    int t = (neg ? -x64 : x64) + 64;                       /* 0 .. 64 */
    int i = t / 2, frac = t % 2;
    int asin1024 = ASIN_T[i] + (i < 32 ? (ASIN_T[i + 1] - ASIN_T[i]) * frac / 2 : 0);
    if (neg) {
        asin1024 = 3217 - asin1024;                        /* pi * 1024 */
    }
    return (asin1024 * twice_r * 8) / 1024;
}

/* Small 4x7 digits for the numbers (bit 0 = top). */
#define DIGIT_W             4
#define DIGIT_H             7
#define DIGIT_ADVANCE       5
static const uint8_t DIGITS4[10][DIGIT_W] = {
    {0x3E, 0x41, 0x41, 0x3E}, {0x00, 0x42, 0x7F, 0x40}, {0x62, 0x51, 0x49, 0x46}, {0x41, 0x49, 0x49, 0x36},
    {0x18, 0x14, 0x12, 0x7F}, {0x27, 0x45, 0x45, 0x39}, {0x3E, 0x49, 0x49, 0x30}, {0x01, 0x71, 0x09, 0x07},
    {0x36, 0x49, 0x49, 0x36}, {0x06, 0x49, 0x49, 0x3E}};
#define DIGIT_TOP           2       /* rows 2-8: as tall as the capitals, bottom aligned */

static char names[NAME_SLOTS][NAME_MAX + 1];
static uint8_t name_len[NAME_SLOTS];
static unsigned names_title_inv, names_cells_inv;
static unsigned names_centered;          /* v12: cells shown centred and still (row names) */
static uint8_t slot_number[NAME_SLOTS_ALL]; /* v13/v14: number fixed left of a name (0 = none): titles, scenes */
static uint32_t name_start[NAME_SLOTS];   /* when each name started scrolling */
static int16_t name_offset[NAME_SLOTS];

/* v27: a playing clip's cell (one with a bar line) flashes inverted on every
 * beat (v29: for the first quarter of the beat). */
static int beats_per_bar = 4;
static bool beat_flip;

static bool compute_flip(void)
{
    if (!line_cells || bar_ms < 100 || beats_per_bar < 1) {
        return false;
    }
    uint32_t into = (hw_millis() - bar_start) % bar_ms;
    /* v29: inverted at the start of every beat, normal again after a quarter beat */
    uint32_t pos = into * (uint32_t)beats_per_bar * 4u / bar_ms;   /* quarter beats into the bar */
    return pos % 4u == 0;
}

static bool name_inverted(int slot)
{
    if (slot < 4) {
        return names_title_inv >> slot & 1;
    }
    bool inv = names_cells_inv >> (slot - 4) & 1;
    if (beat_flip && (line_cells >> (slot - 4) & 1)) {
        inv = !inv;
    }
    return inv;
}

static int name_width(int slot)
{
    return name_len[slot] * FONTB_WIDTH;
}

/* Every name turns (v11), short ones too; only empty cells and a lone icon
 * (the stop square) stay still. */
static bool name_centered(int slot)
{
    return slot >= 4 && (names_centered >> (slot - 4) & 1);
}

static bool name_scrolls(int slot)
{
    if (name_len[slot] == 0 || name_centered(slot)) {
        return false;
    }
    if (name_len[slot] == 1 && ((unsigned char)names[slot][0] == CHAR_STOP || (unsigned char)names[slot][0] == CHAR_PLAY)) {
        return false;
    }
    return true;
}

/* One turn of the drum: the name plus a gap, at least DRUM_MIN_PERIOD so a
 * short name doesn't show twice side by side. */
#define DRUM_MIN_PERIOD     40
static int number_space(int slot);

static int name_period(int slot)
{
    if (title_style == 0) {
        /* v25: titles and scene names (flat, beside their number) scroll out
         * completely before they come back in from the right */
        return name_width(slot) + (CELL_TEXT_WIDTH - number_space(slot));
    }
    int period = name_width(slot) + TICKER_GAP;
    return period < DRUM_MIN_PERIOD ? DRUM_MIN_PERIOD : period;
}

static int name_scroll_offset(int slot, uint32_t now)
{
    if (!name_scrolls(slot)) {
        return 0;
    }
    uint32_t period = (uint32_t)name_period(slot);
    return (int)(((now - name_start[slot]) * ticker_px_per_s / 1000u) % period);
}

/* Pixels taken by the small number left of a name (0 = none). */
static int number_space(int slot)
{
    int n = slot_number[slot];
    if (!n) {
        return 0;
    }
    int count = n >= 100 ? 3 : n >= 10 ? 2 : 1;
    return count * DIGIT_ADVANCE + 2;   /* the number's block and a pixel of space */
}

/* Redraw one name inside its cell, shifted left by offset pixels (it wraps). */
static void draw_name(int slot, int offset)
{
    int x0, y0, y1, ty;
    if (slot < 4) {
        x0 = slot * COLUMN_WIDTH;
        ty = TITLE_Y;
        y0 = TITLE_Y;
        y1 = TITLE_Y + FONTB_HEIGHT - 1;
    } else {
        int i = slot - 4;
        x0 = (i % 4) * COLUMN_WIDTH;
        ty = ROW_Y0 + (i / 4) * ROW_PITCH;
        y0 = ty - 1;
        y1 = ty + ROW_PITCH - 2;
        line_width[i] = 0xFF;   /* the cell is cleared: its bar line is redrawn next */
    }
    bool inverted = name_inverted(slot);
    clip_x0 = x0;
    clip_x1 = x0 + CELL_TEXT_WIDTH - 1;
    clip_y0 = y0;
    clip_y1 = y1;
    for (int y = y0; y <= y1; y++) {
        for (int x = clip_x0; x <= clip_x1; x++) {
            set_pixel(x, y, inverted);
        }
    }
    int left = 0;   /* pixels used by a track number */
    if (slot_number[slot]) {
        char digits[4];
        int n = slot_number[slot], count = 0;
        do {
            digits[count++] = (char)(n % 10);
            n /= 10;
        } while (n && count < 3);
        /* v27: the number sits in a block of the opposite colour */
        int box = count * DIGIT_ADVANCE + 1;
        for (int y = y0; y < y1; y++) {
            for (int x = x0; x < x0 + box; x++) {
                set_pixel(x, y, !inverted);
            }
        }
        for (int d = count - 1, x = x0 + 1; d >= 0; d--, x += DIGIT_ADVANCE) {
            for (int col = 0; col < DIGIT_W; col++) {
                for (int row = 0; row < DIGIT_H; row++) {
                    if (DIGITS4[(int)digits[d]][col] >> row & 1) {
                        set_pixel(x + col, ty + DIGIT_TOP + row, inverted);
                    }
                }
            }
        }
        left = box + 1;
    }
    /* Track titles and scene names (the ones with a number) scroll flat;
     * clip names roll round the drum. */
    if (DRUM && name_scrolls(slot) && title_style != 0) {
        int period = name_period(slot);
        int width = CELL_TEXT_WIDTH - left;
        bool disc = title_style == 1;   /* v26: round on both sides; v27: clip names too */
        for (int u = 0; u < width; u++) {
            int arc = disc ? disc_arc16(u, width) : drum_arc16(u, width);
            int at = (offset * 16 + arc) / 16 % period;   /* position on the drum */
            if (at >= name_width(slot)) {
                continue;   /* the gap between end and start */
            }
            uint16_t bits = glyph_of((unsigned char)names[slot][at / FONTB_WIDTH])[at % FONTB_WIDTH];
            for (int row = 0; row < FONTB_HEIGHT; row++) {
                if (bits >> row & 1) {
                    set_pixel(x0 + left + u, ty + row, !inverted);
                }
            }
        }
    } else if (name_centered(slot)) {
        int spare = CELL_TEXT_WIDTH - name_width(slot);
        proto_text(x0 + (spare > 0 ? spare / 2 : 0), ty, names[slot], name_len[slot], inverted);
    } else {
        if (left) {
            clip_x0 = x0 + left;   /* flat text passes beside the number, not over it */
        }
        int tx = x0 + left + (left ? 0 : (inverted ? 1 : 0)) - offset;
        proto_text(tx, ty, names[slot], name_len[slot], inverted);
        if (name_scrolls(slot)) {
            proto_text(tx + name_period(slot), ty, names[slot], name_len[slot], inverted);
        }
    }
    clip_x0 = 0;
    clip_x1 = FB_WIDTH - 1;
    clip_y0 = 0;
    clip_y1 = FB_PAGES * 8 - 1;
    name_offset[slot] = (int16_t)offset;
}

/* 06 0C (E16 Live v7): inverted title columns (1 byte), inverted cells (2),
 * cells with a bar line (2), bar ms (2), ms into the bar (2); then 20 names,
 * each a length byte and up to 16 characters: 4 title columns, 16 cells.
 * Names longer than their cell scroll through it continuously. */
static void long_labels(size_t n, size_t header);

/* ------------------------------------------------------------------ v16: sliding */

/* When Live scrolls, the old and the new screen slide: tracks sideways by a
 * column, rows up or down by a row. The new screen is drawn, kept aside, and
 * pieced together with the old one frame by frame. */
static uint8_t slide_old[FB_BYTES];
static uint8_t slide_new[FB_BYTES];
static int slide_dx, slide_dy;          /* steps: +1 = content moves left / up */
static int slide_x0, slide_x1, slide_y0, slide_y1;   /* the part that moves */
static int slide_distance, slide_ms;
static uint32_t slide_start;
static int slide_last = -1;
static int8_t pending_dx, pending_dy;
static uint8_t pending_x1;
static bool pending_slow, slide_slow;

static bool buf_pixel(const uint8_t *buf, int x, int y)
{
    return buf[(y / 8) * FB_WIDTH + x] >> (y % 8) & 1;
}

static bool slide_redraw;   /* a name in the new view moved on: compose again */

/* One frame of the slide. The view coming in is drawn live (its names keep
 * turning); only the part that leaves comes from the old picture. */
/* v19: the panel redraws itself line by line (~6.4 ms per pass) and we can't
 * see where it is. A picture changed during a pass shows torn: a faint copy a
 * few pixels off. So the slide moves at most once per pass, by a pixel or two,
 * which keeps any tear to that pixel or two. */
#define SLIDE_FRAME_MS      7
#define SLIDE_MAX_STEP_Y    2
#define SLIDE_MAX_STEP_X    3
static uint32_t slide_frame_at;

static void slide_frame(void)
{
    uint32_t now = hw_millis();
    int s = slide_last < 0 ? 0 : slide_last;
    if (slide_last < 0 || now - slide_frame_at >= (slide_slow ? 30u : SLIDE_FRAME_MS)) {
        if (slide_last >= 0 && slide_slow) {
            s += 1;
        } else if (slide_last >= 0) {
            /* where the slide should be by now (slide_ms in all), at most a few px further */
            uint32_t elapsed = now - slide_start;
            int target = elapsed >= (uint32_t)slide_ms ? slide_distance
                                                       : (int)(elapsed * (uint32_t)slide_distance / (uint32_t)slide_ms);
            int most = slide_dx ? SLIDE_MAX_STEP_X : SLIDE_MAX_STEP_Y;
            int needed = slide_ms > 0 ? (slide_distance * SLIDE_FRAME_MS + slide_ms - 1) / slide_ms : slide_distance;
            if (most < needed) {
                most = needed;   /* a short slide time set in the setup page wins */
            }
            if (target > s + most) {
                target = s + most;
            }
            if (target > s) {
                s = target;
            }
        }
        slide_frame_at = now;
    } else if (!slide_redraw) {
        return;   /* not yet time for the next step */
    }
    if (s == slide_last && !slide_redraw) {
        return;
    }
    slide_last = s;
    slide_redraw = false;
    memcpy(fb_main, slide_new, FB_BYTES);   /* outside the sliding part: the new view */
    dirty_pages = 0xFF;
    if (s >= slide_distance) {
        sliding = false;
        for (int slot = 0; slot < NAME_SLOTS; slot++) {
            name_offset[slot] = -1;   /* the next tick draws every turning name where it is now */
        }
        return;
    }
    int d = slide_distance;
    for (int y = slide_y0; y < slide_y1; y++) {
        for (int x = slide_x0; x < slide_x1; x++) {
            /* q: where this pixel is in the old view; the new view starts d further */
            bool on;
            if (slide_dx > 0) {
                int q = x + s;
                on = q - d >= slide_x0 ? buf_pixel(slide_new, q - d, y) : buf_pixel(slide_old, q, y);
            } else if (slide_dx < 0) {
                int q = x - s;
                on = q + d < slide_x1 ? buf_pixel(slide_new, q + d, y) : buf_pixel(slide_old, q, y);
            } else if (slide_dy > 0) {
                int q = y + s;
                on = q - d >= slide_y0 ? buf_pixel(slide_new, x, q - d) : buf_pixel(slide_old, x, q);
            } else {
                int q = y - s;
                on = q + d < slide_y1 ? buf_pixel(slide_new, x, q + d) : buf_pixel(slide_old, x, q);
            }
            uint8_t *byte = &fb_main[(y / 8) * FB_WIDTH + x];
            uint8_t bit = (uint8_t)(1u << (y % 8));
            *byte = on ? (uint8_t)(*byte | bit) : (uint8_t)(*byte & ~bit);
        }
    }
}

/* v17: a slide is planned before the new view is drawn, so the names in it
 * can be drawn where they will be when the slide ends (no jump afterwards).
 * A new step while a slide runs doesn't snap it to its end: the slide goes on
 * from what is on the display, over what was left plus the new step. */
static int plan_axis;          /* 0 none, 1 sideways, 2 up/down */
static int plan_px;            /* signed: + = content moves left / up */
static int plan_ms;
static int plan_x1;

/* Pixels still to go in the running slide (signed), and on which axis. */
static int slide_left(int *axis)
{
    if (!sliding) {
        *axis = 0;
        return 0;
    }
    int s = slide_last < 0 ? 0 : slide_last;
    *axis = slide_dx ? 1 : 2;
    int left = slide_distance - s;
    return (slide_dx ? slide_dx : slide_dy) > 0 ? left : -left;
}

static void slide_plan(void)
{
    int dx = pending_dx, dy = pending_dy;
    pending_dx = pending_dy = 0;
    int carry_axis, carry = slide_left(&carry_axis);
    plan_axis = 0;
    plan_px = 0;
    plan_ms = 0;
    if (dx && dy) {
        return;   /* both at once: just show the new screen */
    }
    int axis = dx ? 1 : dy ? 2 : carry_axis;
    if (axis == 0 || (carry_axis && carry_axis != axis)) {
        return;   /* nothing moved, or the other way than the running slide */
    }
    int unit = axis == 1 ? COLUMN_WIDTH : ROW_PITCH;
    int px = carry + (axis == 1 ? dx : dy) * unit;
    int x1 = axis == 1 ? (pending_x1 ? pending_x1 : FB_WIDTH) : FB_WIDTH;
    if (sliding && axis == 1 && slide_x1 != x1) {
        return;   /* the sliding part changed width */
    }
    int room = axis == 1 ? x1 : 4 * ROW_PITCH;
    int size = px < 0 ? -px : px;
    if (size == 0 || size > room) {
        return;   /* back where it was, or a jump of more than the screen */
    }
    int full = axis == 1 ? slide_ms_x : slide_ms_y;
    if (full <= 0) {
        return;   /* sliding switched off in the settings */
    }
    plan_ms = size >= unit ? full : full * size / unit;   /* the same speed for what was left */
    if (plan_ms < 1) {
        plan_ms = 1;
    }
    plan_axis = axis;
    plan_px = px;
    plan_x1 = x1;
}

/* Start the planned slide from what is on the display (old) to what was just drawn (new). */
static void slide_begin(const uint8_t *old)
{
    sliding = false;
    if (!plan_axis) {
        return;
    }
    memcpy(slide_old, old, FB_BYTES);
    memcpy(slide_new, fb, FB_BYTES);
    int size = plan_px < 0 ? -plan_px : plan_px;
    slide_dx = plan_axis == 1 ? (plan_px > 0 ? 1 : -1) : 0;
    slide_dy = plan_axis == 2 ? (plan_px > 0 ? 1 : -1) : 0;
    if (plan_axis == 1) {
        slide_x0 = 0;
        slide_x1 = plan_x1;
        slide_y0 = 0;
        slide_y1 = FB_PAGES * 8;
    } else {
        slide_x0 = 0;
        slide_x1 = FB_WIDTH;
        slide_y0 = ROW_Y0 - 1;
        slide_y1 = ROW_Y0 - 1 + 4 * ROW_PITCH;
    }
    slide_distance = size;
    slide_ms = plan_ms;
    slide_slow = pending_slow;
    sliding = true;
    slide_start = hw_millis();
    slide_last = -1;
    slide_frame();
}


/* 06 10 (v16): as 0F with 3 more header bytes: columns moved (signed, +1 =
 * one track to the right came in), rows moved (signed), and the right edge of
 * the part that slides sideways (pixels, 0 = full width). */
static void cmd_long_labels_slide(const uint8_t *payload, size_t len);

static void cmd_long_labels(const uint8_t *payload, size_t len)
{
    size_t n = unpack7(payload, len, unpacked, sizeof(unpacked));
    names_centered = 0;
    memset(slot_number, 0, sizeof(slot_number));
    long_labels(n, 9);
}

/* 06 0D (v12): as 0C with 2 more header bytes: cells shown centred and still. */
static void cmd_long_labels_centered(const uint8_t *payload, size_t len)
{
    size_t n = unpack7(payload, len, unpacked, sizeof(unpacked));
    if (n < 11) {
        return;
    }
    names_centered = unpacked[9] | (unsigned)unpacked[10] << 8;
    memset(slot_number, 0, sizeof(slot_number));
    long_labels(n, 11);
}

/* 06 0E (v13): as 0D with 4 more header bytes: track numbers for the 4 titles. */
static void cmd_long_labels_numbered(const uint8_t *payload, size_t len)
{
    size_t n = unpack7(payload, len, unpacked, sizeof(unpacked));
    if (n < 15) {
        return;
    }
    names_centered = unpacked[9] | (unsigned)unpacked[10] << 8;
    memset(slot_number, 0, sizeof(slot_number));
    memcpy(slot_number, &unpacked[11], 4);
    long_labels(n, 15);
}

/* 06 0F (v14): as 0D with 20 more header bytes: a number for every name
 * (4 titles, then the 16 cells), drawn small and fixed on its left. */
static void cmd_long_labels_numbers(const uint8_t *payload, size_t len)
{
    size_t n = unpack7(payload, len, unpacked, sizeof(unpacked));
    if (n < 11 + NAME_SLOTS_ALL) {
        return;
    }
    names_centered = unpacked[9] | (unsigned)unpacked[10] << 8;
    memcpy(slot_number, &unpacked[11], NAME_SLOTS_ALL);
    long_labels(n, 11 + NAME_SLOTS_ALL);
}

static void cmd_long_labels_slide(const uint8_t *payload, size_t len)
{
    size_t n = unpack7(payload, len, unpacked, sizeof(unpacked));
    if (n < 14 + NAME_SLOTS_ALL) {
        return;
    }
    names_centered = unpacked[9] | (unsigned)unpacked[10] << 8;
    pending_dx = (int8_t)unpacked[11];
    pending_dy = (int8_t)unpacked[12];
    /* v20 test: steps sent x16 ask for a slow slide (1 px every 30 ms) to look at each frame */
    pending_slow = pending_dx >= 16 || pending_dx <= -16 || pending_dy >= 16 || pending_dy <= -16;
    if (pending_slow) {
        pending_dx /= 16;
        pending_dy /= 16;
    }
    pending_x1 = unpacked[13];
    memcpy(slot_number, &unpacked[14], NAME_SLOTS_ALL);
    long_labels(n, 14 + NAME_SLOTS_ALL);
}

/* Where a name that is new in this slot was before: first the cell it came
 * from by the scroll, then any cell of the same kind (title or clip cell) with
 * the same name. Returns its start time, or now for a really new name. */
static uint32_t moved_from(int slot, int move_x, int move_y, char old_names[][NAME_MAX + 1],
                           const uint8_t *old_len, const uint32_t *old_start, uint32_t now)
{
    int l = name_len[slot];
    if (l == 0) {
        return now;
    }
    int from = -1;
    if (slot < 4) {
        int c = slot + move_x;
        if (move_y == 0 && c >= 0 && c < 4) {
            from = c;
        }
    } else {
        int c = (slot - 4) % 4 + move_x, r = (slot - 4) / 4 + move_y;
        if (c >= 0 && c < 4 && r >= 0 && r < 4) {
            from = 4 + r * 4 + c;
        }
    }
    if (from >= 0 && old_len[from] == l && memcmp(old_names[from], names[slot], (size_t)l) == 0) {
        return old_start[from];
    }
    int first = slot < 4 ? 0 : 4, last = slot < 4 ? 4 : NAME_SLOTS;
    for (int k = first; k < last; k++) {
        if (old_len[k] == l && memcmp(old_names[k], names[slot], (size_t)l) == 0) {
            return old_start[k];
        }
    }
    return now;
}

static void long_labels(size_t n, size_t header)
{
    if (n < header) {
        return;
    }
    static uint8_t before[FB_BYTES];
    static char old_names[NAME_SLOTS][NAME_MAX + 1];
    static uint8_t old_len[NAME_SLOTS];
    static uint32_t old_start[NAME_SLOTS];
    int move_x = pending_dx, move_y = pending_dy;   /* for finding where a name was */
    slide_plan();
    memcpy(before, fb, FB_BYTES);   /* what is on the display now, mid-slide or not */
    sliding = false;                /* the old slide stops here; slide_begin starts the next */
    memcpy(old_names, names, sizeof(names));
    memcpy(old_len, name_len, sizeof(name_len));
    memcpy(old_start, name_start, sizeof(name_start));
    bool had_names = names_active;
    const uint8_t *e = unpacked;
    names_title_inv = e[0];
    names_cells_inv = e[1] | (unsigned)e[2] << 8;
    unsigned cells_lines = e[3] | (unsigned)e[4] << 8;
    uint32_t length = e[5] | (uint32_t)e[6] << 8;
    uint32_t into = e[7] | (uint32_t)e[8] << 8;
    size_t at = header;
    uint32_t now = hw_millis();
    for (int slot = 0; slot < NAME_SLOTS; slot++) {
        uint8_t l = at < n ? unpacked[at++] : 0;
        if (l > NAME_MAX) {
            l = NAME_MAX;
        }
        if (at + l > n) {
            l = (uint8_t)(n > at ? n - at : 0);
        }
        /* Only a new name starts from its beginning: the message that comes
         * every bar doesn't reset the names that keep turning, and a name that
         * only moved to another cell (scrolling) keeps turning where it was. */
        if (!had_names || l != old_len[slot] || memcmp(old_names[slot], &unpacked[at], l) != 0) {
            memcpy(names[slot], &unpacked[at], l);
            names[slot][l] = 0;
            name_len[slot] = l;
            name_start[slot] = had_names ? moved_from(slot, move_x, move_y, old_names, old_len, old_start, now) : now;
        }
        at += l;
    }
    line_cells = 0;
    if (cells_lines && length >= 100) {
        line_cells = cells_lines;
        bar_ms = length;
        bar_start = hw_millis() - (into % length);
    }
    names_active = true;
    beat_flip = compute_flip();
    proto_clear();
    memset(line_width, 0, sizeof(line_width));
    for (int x = 0; x < FB_WIDTH; x += 2) {
        set_pixel(x, SEPARATOR_Y, true);   /* dotted line under the title */
    }
    for (int slot = 0; slot < NAME_SLOTS; slot++) {
        draw_name(slot, name_scroll_offset(slot, now));   /* where each name is now */
    }
    hold_flush = true;
    proto_tick();   /* the bar lines, drawn into the new view (not shown yet) */
    hold_flush = false;
    slide_begin(before);   /* slides only when Live said it scrolled */
    proto_flush();
    send_drawn();
}

/* v21: long_labels() runs a tick to draw the bar lines into the new view
 * before the slide starts. That tick must not send the new view to the
 * display: shown for a moment before the slide, it looked like an overshoot. */
static void tick_flush(void)
{
    if (!hold_flush) {
        proto_flush();
    }
}

/* v32: rings of playing clips pulse with the beat: bright at the beat, a bit
 * dimmer towards the next one (PULSE_LOW of full), in 8 steps per beat. */
#define PULSE_LOW           100     /* v33: was 150 */
static void pulse_tick(void)
{
    static unsigned pulsing;   /* rings that pulsed last time */
    static uint8_t last_step = 0xFF;
    unsigned now_pulsing = names_active && bar_ms >= 100 ? line_cells : 0;
    uint8_t step = 0;
    if (now_pulsing) {
        uint32_t into = (hw_millis() - bar_start) % bar_ms;
        uint32_t beat8 = into * (uint32_t)beats_per_bar * 8u / bar_ms;
        step = (uint8_t)(beat8 % 8u);
    }
    if (now_pulsing == pulsing && step == last_step) {
        return;
    }
    uint8_t level = (uint8_t)(255 - (255 - PULSE_LOW) * step / 7);
    bool changed = false;
    for (int ring = 0; ring < RINGS; ring++) {
        bool on = now_pulsing >> ring & 1, was = pulsing >> ring & 1;
        uint8_t want = on ? level : 0;
        if (want != ring_pulse[ring] || on != was) {
            ring_pulse[ring] = want;
            ring_show(ring);
            changed = true;
        }
    }
    pulsing = now_pulsing;
    last_step = step;
    if (changed) {
        hw_leds_changed();
    }
}

/* v36: beat boxes on the E16's own clock. Live draws a screen with up to 8
 * box outlines (06 0A / 02) and tells us where they are and where in the bar
 * it is (06 19); we fill the box of the beat that is playing, to the ms, and
 * empty the others. A new screen keeps them; labels or a new hello end them. */

static void bb_fill(int k, bool on)
{
    if (k < 0 || k >= bb_n) {
        return;
    }
    const uint8_t *r = bb_rect[k];
    for (int x = r[0]; x < r[0] + r[2]; x++) {   /* v37: the outline too, so a box is always whole */
        for (int y = r[1]; y < r[1] + r[3]; y++) {
            bool edge = x == r[0] || x == r[0] + r[2] - 1 || y == r[1] || y == r[1] + r[3] - 1;
            set_pixel(x, y, edge || on);
        }
    }
}

static int bb_current(void)
{
    if (!bb_n || !bb_playing || bb_bar_ms < 100) {
        return -1;
    }
    uint32_t into = (hw_millis() - bb_start) % bb_bar_ms;
    int beat = (int)(into * bb_n / bb_bar_ms);
    if (bb_blink && (into * bb_n * 2 / bb_bar_ms) % 2) {
        return 100 + beat;   /* v38: the second half of the beat: shown empty */
    }
    return beat;
}

/* Fill the right box; with force, draw it even if it didn't change (a new screen came in). */
static bool bb_update(bool force)
{
    int cur = bb_current();
    if (cur == bb_shown && !force) {
        return false;
    }
    for (int k = 0; k < bb_n; k++) {   /* v37: every box drawn whole: filled up to the playing beat (fill-up) or just that one */
        bb_fill(k, cur >= 0 && cur < 100 && (bb_countdown ? k >= cur : bb_fillup ? k <= cur : k == cur));   /* (v38: >= 100 = the off-beat, empty; v39: count down) */
    }
    bb_shown = cur;
    return true;
}

/* 06 19 (v36), 7-bit packed: boxes n (0-8), playing (bit 0; v37: bit 1 = fill up the bar; v38: bit 2 = empty on the off-beat), bar ms (3 bytes, low first),
 * ms into the bar now (3 bytes), then n x (x, y, w, h). */
static void cmd_beat_boxes(const uint8_t *payload, size_t len)
{
    size_t n = unpack7(payload, len, unpacked, sizeof(unpacked));
    if (n < 8) {
        return;
    }
    uint8_t boxes = unpacked[0] > BB_MAX ? BB_MAX : unpacked[0];
    if (n < 8 + (size_t)boxes * 4) {
        return;
    }
    for (int k = 0; k < bb_n; k++) {   /* the old ones may sit elsewhere */
        const uint8_t *r = bb_rect[k];
        for (int x = r[0]; x < r[0] + r[2]; x++) {
            for (int y = r[1]; y < r[1] + r[3]; y++) {
                set_pixel(x, y, false);
            }
        }
    }
    bb_shown = -1;
    bb_n = boxes;
    bb_playing = (unpacked[1] & 1) != 0;
    bb_fillup = (unpacked[1] & 2) != 0;   /* v37 */
    bb_blink = (unpacked[1] & 4) != 0;    /* v38 */
    bb_countdown = (unpacked[1] & 8) != 0;   /* v39 */
    bb_msgs++;
    bb_bar_ms = unpacked[2] | (uint32_t)unpacked[3] << 8 | (uint32_t)unpacked[4] << 16;
    uint32_t into = unpacked[5] | (uint32_t)unpacked[6] << 8 | (uint32_t)unpacked[7] << 16;
    bb_start = hw_millis() - (bb_bar_ms ? into % bb_bar_ms : 0);
    memcpy(bb_rect, unpacked + 8, (size_t)boxes * 4);
    bb_update(true);
    proto_flush();
}

/* 06 1A (v39): where the beat boxes are now, for Live to compare with its own position (to find why they can be a
 * beat off): answer 06 1A 'L' + packed: boxes, flags (playing, fill up, blink, count down), bar ms (3 bytes, low
 * first), ms into the bar now (3 bytes), 06 19 messages received (2 bytes), the box shown (0xFF = none). */
static void cmd_beat_query(void)
{
    uint32_t into = bb_bar_ms ? (hw_millis() - bb_start) % bb_bar_ms : 0;
    uint8_t d[11];
    d[0] = bb_n;
    d[1] = (uint8_t)((bb_playing ? 1 : 0) | (bb_fillup ? 2 : 0) | (bb_blink ? 4 : 0) | (bb_countdown ? 8 : 0));
    d[2] = (uint8_t)(bb_bar_ms & 255); d[3] = (uint8_t)(bb_bar_ms >> 8 & 255); d[4] = (uint8_t)(bb_bar_ms >> 16 & 255);
    d[5] = (uint8_t)(into & 255); d[6] = (uint8_t)(into >> 8 & 255); d[7] = (uint8_t)(into >> 16 & 255);
    d[8] = (uint8_t)(bb_msgs & 255); d[9] = (uint8_t)(bb_msgs >> 8);
    d[10] = (uint8_t)(bb_shown < 0 ? 0xFF : bb_shown & 0xFF);
    send_reply(0x1A, d, sizeof(d));
}


void proto_tick(void)
{
    pulse_tick();
    if (bb_n && bb_update(false)) {
        tick_flush();
    }
    if (sliding) {
        if (names_active) {
            /* the new view's names keep turning while it slides in */
            uint32_t now = hw_millis();
            fb = slide_new;
            bool flip = compute_flip();
            if (flip != beat_flip) {
                beat_flip = flip;
                for (int i = 0; i < 16; i++) {
                    if (line_cells >> i & 1) {
                        draw_name(4 + i, name_scroll_offset(4 + i, now));
                        slide_redraw = true;
                    }
                }
            }
            for (int slot = 0; slot < NAME_SLOTS; slot++) {
                if (!name_scrolls(slot)) {
                    continue;
                }
                int offset = name_scroll_offset(slot, now);
                if (offset != name_offset[slot]) {
                    draw_name(slot, offset);
                    slide_redraw = true;
                }
            }
            fb = fb_main;
        }
        slide_frame();
        if (dirty_pages) {
            tick_flush();
        }
        return;
    }
    if (names_active) {
        uint32_t now = hw_millis();
        bool flip = compute_flip();
        if (flip != beat_flip) {
            beat_flip = flip;   /* playing clips: normal / inverted every beat */
            for (int i = 0; i < 16; i++) {
                if (line_cells >> i & 1) {
                    draw_name(4 + i, name_scroll_offset(4 + i, now));
                }
            }
        }
        for (int slot = 0; slot < NAME_SLOTS; slot++) {
            if (!name_scrolls(slot)) {
                continue;
            }
            int offset = name_scroll_offset(slot, now);
            if (offset != name_offset[slot]) {
                draw_name(slot, offset);
            }
        }
    }
    if (!line_cells) {
        if (dirty_pages) {
            tick_flush();
        }
        return;
    }
    uint32_t into = (hw_millis() - bar_start) % bar_ms;
    uint8_t width = BAR_LINES ? (uint8_t)(1 + into * (LINE_FULL - 1) / bar_ms) : 0;   /* 1 .. full; v28: no line */
    bool changed = false;
    for (int i = 0; i < 16; i++) {
        uint8_t want = line_cells >> i & 1 ? width : 0;
        if (want == line_width[i]) {
            continue;
        }
        int x = (i % 4) * COLUMN_WIDTH, y = ROW_Y0 + (i / 4) * ROW_PITCH + LINE_OFFSET;
        bool inv = names_active && name_inverted(4 + i);
        for (int k = 0; k < LINE_FULL; k++) {
            set_pixel(x + k, y, (k < want) != inv);   /* v27: on an inverted cell the line is dark */
        }
        line_width[i] = want;
        changed = true;
    }
    if (changed || dirty_pages) {
        tick_flush();
    }
}

/* 06 11 (v24): the setup page's settings (7-bit packed): format 1, sideways
 * slide ms (2), up/down slide ms (2), name speed px/s (1), then Live's own. */
static void cmd_settings(const uint8_t *payload, size_t len)
{
    size_t n = unpack7(payload, len, unpacked, sizeof(unpacked));
    if (n < 6 || unpacked[0] != 1) {
        return;
    }
    settings_len = n > SETTINGS_MAX ? SETTINGS_MAX : n;
    memcpy(settings_blob, unpacked, settings_len);
    apply_settings();
}

/* 06 18 (v35): the LED where arcs start, 0-15 (1 byte, not packed). Patterns
 * and overlays are not moved: Live already turns those itself. Live sends its
 * rings again afterwards. */
static void cmd_ring_start(const uint8_t *payload, size_t len)
{
    if (len >= 1 && payload[0] < RING_LEDS) {
        ring_first = payload[0];
    }
}

/* 06 15 (v27): beats per bar (the song's time signature), 1 byte. */
static void cmd_beats(const uint8_t *payload, size_t len)
{
    if (len >= 1 && payload[0] >= 1 && payload[0] <= 32) {
        beats_per_bar = payload[0];
    }
}

/* 06 12: save the settings on the E16 (only when you push Save); answers 06 12 'L' ok. */
static void cmd_save(void)
{
    uint8_t ok = settings_len && hw_settings_save(settings_blob, settings_len) ? 1 : 0;
    send_reply(0x12, &ok, 1);
}

/* 06 14: forget the saved settings (erase them); answers 06 14 'L' ok. */
static void cmd_forget(void)
{
    uint8_t ok = hw_settings_erase() ? 1 : 0;
    send_reply(0x14, &ok, 1);
}

static void cmd_framebuffer(const uint8_t *payload, size_t len)
{
    line_cells = 0;
    sliding = false;
    names_active = false;
    size_t n = unpack7(payload, len, unpacked, FB_BYTES);
    /* Written from the top-left: a shorter message only updates the top part. */
    write_fb(0, unpacked, n);
    if (bb_n) {
        bb_shown = -1;
        bb_update(true);   /* v36: the new screen has empty boxes */
    }
    proto_flush();
    send_drawn();
}

/* 06 0A: pages from a given one on (E16 Live only). Packed: first page, then
 * the bytes of that page and the ones after it. Only what changed travels. */
static void cmd_pages(const uint8_t *payload, size_t len)
{
    line_cells = 0;
    sliding = false;
    names_active = false;
    size_t n = unpack7(payload, len, unpacked, sizeof(unpacked));
    if (n >= 1 && unpacked[0] < FB_PAGES) {
        write_fb((size_t)unpacked[0] * FB_WIDTH, unpacked + 1, n - 1);
    }
    if (bb_n) {
        bb_shown = -1;
        bb_update(true);   /* v36: the new screen has empty boxes */
    }
    proto_flush();
    send_drawn();
}

static void handle_sysex(const uint8_t *m, size_t len)
{
    if (len < sizeof(HEADER) + 2 || memcmp(m, HEADER, sizeof(HEADER)) != 0) {
        return;
    }
    uint8_t cmd = m[sizeof(HEADER)];
    const uint8_t *payload = m + sizeof(HEADER) + 1;
    size_t payload_len = len - sizeof(HEADER) - 2;   /* without cmd and F7 */
    switch (cmd) {
    case 0x03: case 0x0B: case 0x0C: case 0x0D: case 0x0E: case 0x0F: case 0x10:
        bb_n = 0;   /* v36: a label screen: no beat boxes */
        bb_shown = -1;
        break;
    default: break;
    }
    switch (cmd) {
    case 0x55: cmd_enter(); break;
    case 0x04: cmd_rings(payload, payload_len); break;
    case 0x03: cmd_labels(payload, payload_len); break;
    case 0x02: cmd_framebuffer(payload, payload_len); break;
    case 0x0A: cmd_pages(payload, payload_len); break;
    case 0x0B: cmd_styled_labels(payload, payload_len); break;
    case 0x0C: cmd_long_labels(payload, payload_len); break;
    case 0x0D: cmd_long_labels_centered(payload, payload_len); break;
    case 0x0E: cmd_long_labels_numbered(payload, payload_len); break;
    case 0x0F: cmd_long_labels_numbers(payload, payload_len); break;
    case 0x10: cmd_long_labels_slide(payload, payload_len); break;
    case 0x11: cmd_settings(payload, payload_len); break;
    case 0x12: cmd_save(); break;
    case 0x14: cmd_forget(); break;
    case 0x15: cmd_beats(payload, payload_len); break;
    case 0x16: cmd_ring_patterns(payload, payload_len); break;
    case 0x17: cmd_ring_overlays(payload, payload_len); break;
    case 0x18: cmd_ring_start(payload, payload_len); break;
    case 0x19: cmd_beat_boxes(payload, payload_len); break;
    case 0x1A: cmd_beat_query(); break;   /* v39 */
    default: break;   /* 0x00 exit, and anything unknown */
    }
}

/* ------------------------------------------------------------------ input */

void proto_init(void)
{
    memset(fb, 0, FB_BYTES);
    dirty_pages = 0xFF;
    sysex_len = 0;
    in_sysex = false;
    overflow = false;
    connected = false;
    line_cells = 0;
    memset(line_width, 0, sizeof(line_width));
    names_active = false;
    settings_len = hw_settings_load(settings_blob, SETTINGS_MAX);   /* v24: saved on the E16 */
    if (settings_len > SETTINGS_MAX) {
        settings_len = 0;
    }
    apply_settings();
}

void proto_feed(uint8_t byte)
{
    if (byte == 0xF0) {
        in_sysex = true;
        overflow = false;
        sysex_len = 0;
    }
    if (!in_sysex) {
        return;   /* notes, CCs, clock from Live: not used */
    }
    if (byte >= 0xF8) {
        return;   /* real-time bytes may arrive inside a SysEx message */
    }
    if (sysex_len < sizeof(sysex)) {
        sysex[sysex_len++] = byte;
    } else {
        overflow = true;
    }
    if (byte == 0xF7) {
        in_sysex = false;
        if (!overflow) {
            handle_sysex(sysex, sysex_len);
        }
    } else if (byte & 0x80 && byte != 0xF0) {
        in_sysex = false;   /* a status byte ends a broken SysEx */
    }
}
