#ifndef PROTO_H
#define PROTO_H

/*
 * E16 Live firmware: the part that understands the messages from Live and
 * draws. No hardware calls here, so it can be tested on a computer; the
 * hardware side (main.c, or a test harness) provides the hw_* functions.
 *
 * Messages are the OXI remote-mode SysEx the e16_dj scripts already send
 * (F0 00 21 5B 02 01 06 <cmd> ... F7):
 *   55  enter remote mode   -> answered with 06 53 ('S'), plus 'L' and the version
 *   00  exit remote mode    -> ignored (we are always in "remote mode")
 *   04  LED rings           -> 7-bit packed groups of (index, r, g, b, amount msb, lsb, bipolar)
 *   03  labels              -> 7-bit packed 16-char title + 16 labels of 4 chars,
 *                              drawn here in our own layout (bold font, title left aligned)
 *   02  framebuffer         -> 7-bit packed bytes in SSD1306 page order, written from
 *                              the top-left; fewer than 1024 bytes updates only the top part
 *   0A  pages (E16 Live)    -> 7-bit packed: first page, then the bytes from that page on
 *   0B  styled labels (E16 Live) -> as 03, plus 3 bytes: inverted title columns (bits 0-3),
 *                              inverted labels 1-8, inverted labels 9-16 (~100 bytes per screen)
 * Labels may use 0x7F (stop square) and 0x80 (play triangle), from v5.
 * From v6, 0B may add 6 bytes: cells with a bar line (2), bar length in ms (2),
 * ms into the bar (2); the E16 then grows those lines from 0 to full every bar itself.
 *   0C  full names (v7)     -> inverted title (1), inverted cells (2), bar lines (2), bar ms (2),
 *                              ms into the bar (2), then 20 x (length, up to 16 chars): 4 title
 *                              columns + 16 cells; names longer than the cell scroll through it
 *   0D  full names (v12)    -> as 0C, with 2 more header bytes (after ms into the bar):
 *                              cells shown centred and still
 *   0E  full names (v13)    -> as 0D, with 4 more header bytes: track numbers of the 4 titles
 *                              (drawn small and fixed on the left; the name rolls beside it)
 *   0F  full names (v14)    -> as 0D, with 20 more header bytes: a number for every name
 *                              (4 titles, 16 cells; 0 = none)
 *   10  full names (v16)    -> as 0F, with 3 more bytes before the numbers: columns moved,
 *                              rows moved (signed), right edge of the sideways slide (0 = all);
 *                              the screen slides from the old to the new view
 *   11  settings (v24)      -> 7-bit packed: format 1, sideways slide ms (2), up/down slide ms (2),
 *                              name speed px/s (1), then Live's own settings (kept, not used); 0 ms = no slide
 *   12  save settings (v24) -> saved on the E16; answer 06 12 'L' + packed ok byte
 *   14  forget settings     -> erased; answer 06 14 'L' + packed ok byte
 *   15  beats per bar (v27) -> 1 byte (not packed); playing clip cells flip every beat
 *   16  ring patterns (v30) -> 7-bit packed groups of (ring, LED bits 0-6, 7-13, 14-15, r, g, b)
 *   17  ring overlays (v31) -> same groups: those LEDs in that colour on top, until the ring is drawn again (v33: ring + 16 = 2nd layer, v34: ring + 32 = 3rd)
 *   18  ring start (v35)    -> 1 byte (not packed): LED 0-15 where arcs (04) start; patterns and
 *                              overlays are not moved (Live turns those itself)
 *   19  beat boxes (v36)    -> 7-bit packed: boxes n (0-8), playing (v37: + 2 = fill up the bar; v38: + 4 = empty on the off-beat), bar ms (3, low first), ms into the bar (3),
 *                              n x (x, y, w, h): the E16 fills the box of the playing beat on its own clock
 *                              (kept over new screens; labels or a new hello end it)
 * After 55 (enter) a v24 E16 with saved settings also sends 06 13 'L' + the packed settings.
 * After labels, framebuffer and pages the E16 answers 06 5D 'L' ("drawn"),
 * so Live sends the next screen only when this one is shown.
 */

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#define PROTO_VERSION       39
#define FB_WIDTH            128
#define FB_PAGES            8
#define FB_BYTES            (FB_WIDTH * FB_PAGES)
#define RINGS               16
#define RING_LEDS           16
#define SYSEX_BUF           1536    /* a packed full screen is 1171 bytes + header */

/* Provided by the hardware side. */
void hw_display_page(int page, const uint8_t *bytes);           /* 128 bytes */
void hw_led(int ring, int led, uint8_t r, uint8_t g, uint8_t b);
void hw_leds_changed(void);                                     /* call leds_show() soon */
void hw_send(const uint8_t *bytes, size_t len);                 /* to Live over USB MIDI */
uint32_t hw_millis(void);                                       /* milliseconds since start */
size_t hw_settings_load(uint8_t *buf, size_t max);              /* v24: saved settings (0 = none) */
bool hw_settings_save(const uint8_t *data, size_t len);          /* only when the user pushes Save */
bool hw_settings_erase(void);

void proto_init(void);

/* Feed every byte that arrives from Live over USB. */
void proto_feed(uint8_t byte);

/* Call often: animates the bar lines. */
void proto_tick(void);

/* True once Live has said hello (enter remote mode) since power-on. */
bool proto_connected(void);

/* v36: the LED where arcs start (Live sends 4 when the E16 is turned 90 degrees left). */
int proto_ring_start(void);

/* Draw a text line in the bold font into the frame buffer (for the start screen). */
void proto_text(int x, int y, const char *text, int max_chars, bool black);
void proto_clear(void);
void proto_flush(void);          /* send the changed pages to the display */

/* For tests: the frame buffer and the last ring colour set per LED. */
const uint8_t *proto_framebuffer(void);

#endif
