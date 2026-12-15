/*
 * E16 Live: custom firmware for the OXI E16, made for the SEIHQN 4x4 remote
 * script. It behaves like the E16's remote mode, but draws everything itself
 * and at once:
 *
 *   Knobs     relative CC 1-16 on channel 1 (1-63 clockwise, 65-127 counter-
 *             clockwise), faster turns send bigger steps
 *   Pushes    note 0-15 on channel 1 (127 pressed, note off released)
 *   Shift     note 16
 *   From Live the remote-mode SysEx: rings, labels, framebuffer (see proto.h)
 *
 *   Shift + push 11 held 2 s: restart into the bootloader (to install other
 *   firmware, e.g. the official one). Switching on with knobs 15+16 held and
 *   Shift pressed does the same, whatever firmware is installed. The loop
 *   that times the held push and restarts into the bootloader is adapted from
 *   the OXI E16 SDK examples (MIT licence).
 *
 * Never writes to the chip's own flash. From v24 it can keep the setup page's
 * settings in the external flash, but only when you push Save, and only in a
 * 4 KB sector that is blank (never used) or already holds its own settings:
 * the official firmware's data is never overwritten.
 */
#include <stdbool.h>
#include <stdint.h>

#include "display.h"
#include "enc.h"
#include "leds.h"
#include "midi.h"
#include "proto.h"
#include "storage.h"
#include <string.h>
#include "system.h"
#include "usb.h"

#define CHANNEL             0       /* MIDI channel 1 */
#define CC_FIRST            1       /* knob 1 = CC 1 */
#define SHIFT_NOTE          16
#define BOOTLOADER_HOLD_MS  2000
#define POWER_OFF_HOLD_MS   2000   /* v36: Shift + push 12 alone, held: switch off */
#define SEND_TIMEOUT_MS     20

/* A knob's steps are collected for ENC_SEND_GAP_MS and sent as one message,
 * so one click is one message (the script scrolls one step per message).
 * Acceleration: messages closer together than these gaps count double/quadruple. */
#define ENC_SEND_GAP_MS     10
#define ACCEL_FAST_MS       30
#define ACCEL_MEDIUM_MS     60

static bool leds_changed;

/* ------------------------------------------------------------------ hw_* for proto.c */

void hw_display_page(int page, const uint8_t *bytes)
{
    display_write(page, 0, bytes, FB_WIDTH);
}

void hw_led(int ring, int led, uint8_t r, uint8_t g, uint8_t b)
{
    leds_set(ring, led, r, g, b);
}

uint32_t hw_millis(void)
{
    return system_millis();
}

void hw_leds_changed(void)
{
    leds_changed = true;
}

void hw_send(const uint8_t *bytes, size_t len)
{
    uint32_t start = system_millis();
    while (!midi_write(MIDI_USB, bytes, len)) {
        if (!midi_usb_connected() || system_millis() - start > SEND_TIMEOUT_MS) {
            return;   /* no computer, or it isn't reading: drop it */
        }
    }
}

/* ------------------------------------------------------------------ settings in the external flash */

#define SETTINGS_MAGIC      0x4C363145u   /* "E16L" */
#define SETTINGS_SEARCH     64            /* sectors to look through, from the end */

typedef struct {
    uint32_t magic;
    uint8_t len;
    uint8_t data[32];
} saved_settings_t;

static bool storage_ok;
static uint32_t settings_addr = UINT32_MAX;   /* our sector, or a blank one for the first save */
static bool settings_ours;                    /* settings_addr holds our settings */

static bool sector_blank(uint32_t addr)
{
    uint8_t buf[256];
    for (uint32_t at = 0; at < STORAGE_SECTOR_SIZE; at += sizeof(buf)) {
        storage_read(addr + at, buf, sizeof(buf));
        for (size_t i = 0; i < sizeof(buf); i++) {
            if (buf[i] != 0xFF) {
                return false;
            }
        }
    }
    return true;
}

/* Our sector if there is one; else the last blank sector (for the first save). */
static void find_settings_sector(void)
{
    uint32_t size = storage_size();
    uint32_t blank = UINT32_MAX;
    for (uint32_t k = 1; k <= SETTINGS_SEARCH && k * STORAGE_SECTOR_SIZE <= size; k++) {
        uint32_t addr = size - k * STORAGE_SECTOR_SIZE;
        uint32_t magic;
        storage_read(addr, &magic, sizeof(magic));
        if (magic == SETTINGS_MAGIC) {
            settings_addr = addr;
            settings_ours = true;
            return;
        }
        if (blank == UINT32_MAX && magic == 0xFFFFFFFFu && sector_blank(addr)) {
            blank = addr;
        }
    }
    settings_addr = blank;
    settings_ours = false;
}

size_t hw_settings_load(uint8_t *buf, size_t max)
{
    if (!storage_ok || !settings_ours) {
        return 0;
    }
    saved_settings_t saved;
    storage_read(settings_addr, &saved, sizeof(saved));
    size_t len = saved.len <= sizeof(saved.data) && saved.len <= max ? saved.len : 0;
    memcpy(buf, saved.data, len);
    return len;
}

bool hw_settings_save(const uint8_t *data, size_t len)
{
    if (!storage_ok || settings_addr == UINT32_MAX || len > sizeof(((saved_settings_t *)0)->data)) {
        return false;   /* no flash, or no sector we may use */
    }
    saved_settings_t saved;
    memset(&saved, 0xFF, sizeof(saved));
    saved.magic = SETTINGS_MAGIC;
    saved.len = (uint8_t)len;
    memcpy(saved.data, data, len);
    if (!storage_erase(settings_addr, sizeof(saved))) {
        return false;
    }
    storage_write(settings_addr, &saved, sizeof(saved));
    settings_ours = true;
    return true;
}

bool hw_settings_erase(void)
{
    if (!storage_ok || !settings_ours) {
        return true;   /* nothing saved */
    }
    if (!storage_erase(settings_addr, STORAGE_SECTOR_SIZE)) {
        return false;
    }
    settings_ours = false;   /* the sector is blank again */
    return true;
}

/* ------------------------------------------------------------------ helpers */

static void send3(uint8_t a, uint8_t b, uint8_t c)
{
    const uint8_t msg[] = {a, b, c};
    hw_send(msg, sizeof(msg));
}

static void start_screen(void)
{
    proto_clear();
    proto_text(0, 0, "E16 LIVE", -1, false);
    proto_text(0, 20, "firmware v38", -1, false);
    proto_text(0, 40, "waiting for Live", -1, false);
    proto_flush();
}

/* v36: the E16's own push for a position as you see it (turned 90 degrees left:
 * its top row is your left column). */
static int phys_of(int logical, bool turned)
{
    if (!turned) {
        return logical;
    }
    int r = logical / 4, c = logical % 4;
    return c * 4 + (3 - r);
}

static void bootloader_screen(void)
{
    proto_clear();
    proto_text(0, 20, "BOOTLOADER...", -1, false);
    proto_flush();
}

/* v36: shown while switching off. If the power line doesn't cut the power
 * (it was never tried on the hardware), it stays: then unplug. */
static void off_screen(void)
{
    proto_clear();
    proto_text(0, 14, "E16 OFF", -1, false);
    proto_text(0, 34, "Still on? Unplug", -1, false);
    proto_flush();
}

/* ------------------------------------------------------------------ main */

int main(void)
{
    system_init();
    display_init();
    leds_init();
    enc_init();
    midi_init();
    storage_ok = storage_init();
    if (storage_ok) {
        find_settings_sector();
    }
    proto_init();
    start_screen();
    leds_clear();
    leds_show();

    bool pressed[ENC_COUNT] = {false};
    bool shift = false;
    uint32_t last_turn[ENC_COUNT] = {0};
    int pending[ENC_COUNT] = {0};
    uint32_t combo_since = 0;
    uint32_t off_since = 0;   /* v36 */

    for (;;) {
        uint32_t now = system_millis();

        /* From Live. The SDK collects USB data once per millisecond, and the
         * Mac sends long SysEx in small pieces: ~3 bytes per ms, 0.4 s per
         * screen. While data is arriving, ask for the next piece at once
         * (usb_unlock() runs the USB service now, not at the next tick). */
        uint8_t byte;
        bool got = false;
        while (midi_read_byte(MIDI_USB, &byte)) {
            proto_feed(byte);
            got = true;
        }
        if (got) {
            usb_lock();
            usb_unlock();
        }

        /* Knobs */
        for (int i = 0; i < ENC_COUNT; i++) {
            pending[i] += enc_read(i);
            if (pending[i] == 0 || now - last_turn[i] < ENC_SEND_GAP_MS) {
                continue;
            }
            int steps = pending[i] > 0 ? 1 : -1;   /* one message = one step, however many the knob counted */
            pending[i] = 0;
            uint32_t gap = now - last_turn[i];
            last_turn[i] = now;
            int factor = gap < ACCEL_FAST_MS ? 4 : gap < ACCEL_MEDIUM_MS ? 2 : 1;
            int value = steps * factor;
            if (value > 63) {
                value = 63;
            } else if (value < -63) {
                value = -63;
            }
            send3((uint8_t)(0xB0 | CHANNEL), (uint8_t)(CC_FIRST + i), (uint8_t)(value > 0 ? value : 128 + value));
        }

        /* Pushes */
        for (int i = 0; i < ENC_COUNT; i++) {
            bool down = enc_pressed(i);
            if (down != pressed[i]) {
                pressed[i] = down;
                if (down) {
                    send3((uint8_t)(0x90 | CHANNEL), (uint8_t)i, 127);
                } else {
                    send3((uint8_t)(0x80 | CHANNEL), (uint8_t)i, 0);
                }
            }
        }
        bool shift_down = enc_shift_pressed();
        if (shift_down != shift) {
            shift = shift_down;
            send3((uint8_t)((shift ? 0x90 : 0x80) | CHANNEL), SHIFT_NOTE, shift ? 127 : 0);
        }

        /* v36: two free pushes in Live's Shift layer, at the same place as you see
         * the E16, also when it's turned 90 degrees left (Live tells us: ring start 4):
         *   Shift + push 11 alone, 2 s: bootloader (was Shift + push 1, which a long
         *   Stop all on a turned E16 could set off);
         *   Shift + push 12 alone, 2 s: switch off (Shift switches it on again). */
        int held = 0;
        for (int i = 0; i < ENC_COUNT; i++) {
            held += pressed[i] ? 1 : 0;
        }
        bool turned = proto_ring_start() == 4;
        int boot_push = phys_of(10, turned), off_push = phys_of(11, turned);
        if (shift && pressed[boot_push] && held == 1) {
            if (combo_since == 0) {
                combo_since = now ? now : 1;
            } else if (now - combo_since >= BOOTLOADER_HOLD_MS) {
                bootloader_screen();
                leds_clear();
                while (!leds_show()) {
                }
                system_delay_ms(300);
                system_enter_bootloader();
            }
        } else {
            combo_since = 0;
        }
        if (shift && pressed[off_push] && held == 1) {
            if (off_since == 0) {
                off_since = now ? now : 1;
            } else if (now - off_since >= POWER_OFF_HOLD_MS) {
                off_screen();
                leds_clear();
                while (!leds_show()) {
                }
                system_delay_ms(300);
                system_power_off();
            }
        } else {
            off_since = 0;
        }

        proto_tick();   /* bar lines grow on the E16's own clock */

        /* Rings: send when changed and the previous frame is out */
        if (leds_changed && leds_show()) {
            leds_changed = false;
        }
    }
}
