"""SeihQN 4x4 - the OXI E16 driver (generic step 2, 15 Dec).

Everything that is the OXI E16 itself, running the "E16 Live" firmware (firmware/e16_live_fw): its MIDI mapping in
remote mode (relative CC 1-16 for the turns, notes 0-15 for the pushes, Shift = note 16, all on the first channel), the
SysEx protocol (proto.h: hello / goodbye, label screen, ring arcs, patterns and overlays, styled clip screens, the frame
buffer, settings stored on the E16, beat boxes, 'drawn' answers), the firmware version and what each version can do,
the E16 turned 90 degrees on the desk (orientation, its info screen with the SeihQN orb), and the E16's own screen tests.

The core (seihqn4x4.py) talks to this only through drivers/base.py's ControllerDriver interface (see README.md there).
"""
import json
import math
import os

import Live
from _Framework.InputControlElement import MIDI_CC_TYPE, MIDI_NOTE_TYPE

from .base import (ControllerDriver, NUM_KNOBS, RING_PATTERNS, RING_OVERLAYS, MSG_PREFIX, LOG_PREFIX,
                   track_label, slot_playing, slot_triggered, local_read)

INVISIBLE = "\x92"  # the E16 font's zero-width character (the core uses the same one in its titles)
LABEL_CHARS = 4  # characters per knob name on the label screen

E16_CH = 0  # Live numbers MIDI channels from 0: this is the first channel, where the E16 talks in remote mode

KNOB_MAP_MODE = Live.MidiMap.MapMode.relative_smooth_two_compliment  # the E16's relative turns (1-63 up, 65-127 down)

SHIFT_NOTE = 16  # guess: the Shift button in remote mode (see README)

# SysEx to and from the E16. The byte layout is the one firmware/e16_live_fw/proto.h documents: OXI's
# manufacturer / device prefix, the remote group byte 06, then one command byte and its data, closed by F7.
SYSEX_HEADER = (0xF0, 0x00, 0x21, 0x5B, 0x02, 0x01)

_SX = SYSEX_HEADER + (0x06,)            # every command below starts like this

E16_HELLO = _SX + (0x55, 0xF7)          # proto.h 55: take over the knobs; the E16 replies ...

E16_HELLO_REPLY = _SX + (0x53,)         # ... 06 53 (+ 'L' and the firmware version on E16 Live)

E16_GOODBYE = _SX + (0x00, 0xF7)        # hand the E16 back to its own scenes

SX_LABELS = _SX + (0x03,)               # + the label screen

SX_RINGS = _SX + (0x04,)                # + the 16 ring arcs

HELLO_ANSWER_TICKS = 20  # the E16 has this long to answer the first hello ...

HELLO_AGAIN_TICKS = 20   # ... after that the hello is sent again at this interval until it answers

E16_SILENT_TEXT = "E16: no answer yet - check it's switched on and on USB"  # status bar, first missed hello

E16_READY_TEXT = "E16: hello, ready"  # status bar, the reply after a miss or a replug

def sysex_pack7(data):
    """SysEx carries 7-bit bytes only. The firmware's unpack7 (proto.c) reads groups of up to 8 bytes: first one byte
    whose bit n is the high bit of data byte n, then up to 7 data bytes with their high bit cleared."""
    data = list(data)
    out = []
    for start in range(0, len(data), 7):
        group = data[start:start + 7]
        out.append(sum(1 << n for n in range(len(group)) if group[n] & 0x80))
        out.extend(value & 0x7F for value in group)
    return tuple(out)

def sysex_unpack7(data):
    """Reverse of sysex_pack7, as the firmware does it: for every 8 bytes, the high-bits byte, then the 7 bytes it covers."""
    out = []
    pos = 0
    while pos < len(data):
        high, body = data[pos], data[pos + 1:pos + 8]
        out.extend(value | (0x80 if (high >> n) & 1 else 0) for n, value in enumerate(body))
        pos += 8
    return out

def ring_arcs_message(rings):
    """06 04: LED rings drawn as arcs. `rings` holds (ring 0-15, (red, green, blue) 0-127 each, amount 0-16383, bipolar).
    The firmware (proto.c cmd_rings) takes 7-byte groups: ring, red, green, blue, amount bits 7-13, amount bits 0-6,
    then 1 when the arc grows from the centre (bipolar), 0 when it grows from the start."""
    payload = []
    for ring, colour, amount, bipolar in rings:
        red, green, blue = colour
        payload += [ring, red, green, blue, amount >> 7 & 0x7F, amount & 0x7F, 1 if bipolar else 0]
    return SX_RINGS + sysex_pack7(payload) + (0xF7,)

def make_pattern_sysex(rings, turn=0):
    """rings: iterable of (index, (r, g, b), pattern name)."""
    raw = []
    for index, (r, g, b), name in rings:
        mask = 0
        for led in RING_PATTERNS.get(name, ()):
            mask |= 1 << ((led + turn) % 16)
        raw.extend((index, mask & 0x7F, (mask >> 7) & 0x7F, mask >> 14, r, g, b))
    return SYSEX_HEADER + (0x06, 0x16) + sysex_pack7(raw) + (0xF7,)

LABEL_TITLE_LENGTH = 16  # the title line of the label screen

def _screen_text(text, width):
    """`text` as character codes for the E16's label font, exactly `width` long: cut, or filled up with spaces.
    The font has printable ASCII and the zero-width INVISIBLE; any other character shows as '?'."""
    codes = []
    for ch in (text or "")[:width]:
        codes.append(ord(ch) if 32 <= ord(ch) < 127 or ch == INVISIBLE else ord("?"))
    return codes + [ord(" ")] * (width - len(codes))

def label_screen_message(title, labels):
    """06 03: the label screen. The firmware (proto.c draw_labels) reads 80 bytes: the title (16 characters),
    then one 4-character label per knob, knob 1 first. Labels past the 16th are left out, missing ones are blank."""
    cells = list(labels)[:NUM_KNOBS]
    cells += [""] * (NUM_KNOBS - len(cells))
    payload = _screen_text(title, LABEL_TITLE_LENGTH)
    for text in cells:
        payload += _screen_text(text, LABEL_CHARS)
    return SX_LABELS + sysex_pack7(payload) + (0xF7,)

# ============================================================ EXPERIMENT: framebuffer
# Fork e16_dj_fb (now SeihQN_4x4). On the clip pages (2 and 8) the script draws the whole
# OLED itself with the remote-mode framebuffer command (06 02): 128 x 64
# pixels, SSD1306 page layout (8 rows of 8 pixels, 128 bytes each, bit 0 =
# top pixel of the row). The payload encoding is not documented, so it can
# be switched on the E16: hold push 16 and tap push 9 to try the next
# encoding, push 16 + push 10 = test pattern, push 16 + push 11 = framebuffer
# on/off (off = the normal labels, as in the stable e16_dj).
FRAMEBUFFER = True

FRAMEBUFFER_CMD = SYSEX_HEADER + (0x06, 0x02)

FB_ENCODINGS = ("packed7", "nibbles", "low7")  # tried in this order with push 16 + push 9

FB_ENCODING = "packed7"  # same 7-bit packing as the label and ring commands

FB_PROGRESS = "bar"  # "bar" = the line fills once per bar; "clip" = once per clip loop

FB_WIDTH, FB_HEIGHT = 128, 64

FB_TITLE_Y = 0  # title row (track names)

FB_ROW_Y = (14, 26, 38, 50)  # top of each label row (12 px font, no lines under the clips)

FB_COLUMN_X = (0, 32, 64, 96)

FB_CELL_CHARS = 4  # characters per label (7 pixels each)

FB_LINE_OFFSET = 10  # progress line, pixels below the top of the label row

FB_LINE_WIDTH = 30  # full line, in pixels (one column is 32)

FB_LINE_THICKNESS = 2

FB_LINE_STEPS = 4  # the line grows in this many steps per bar (4 = one step per beat in 4/4)

FB_SPEEDS = (3, 5, 10, 20)  # gap between two screens, in 100 ms ticks; push 16 + push 12 cycles

FB_SPEED = 2  # start at FB_SPEEDS[2] = 1 screen per second (the E16 is slow with whole screens)

FB_NAV_GAP = 1  # a changed view (scrolling, clip start/stop) is sent as soon as the E16 is free

FB_SCROLL_SETTLE = 6  # ... this many ticks (0.6 s) without scrolling

FB_TIMING_LOG = False  # (28 Nov: off - it wrote into Live's log every 2 s) write fb_timing.txt next to this script: what was sent, and how long the E16 took
#   within this many seconds = send anyway

FB_MIN_INTERVAL = 0.45  # measured: the E16 shows a full screen in ~0.4 s and queues the rest:
#   never send screens faster than it can show them, so nothing piles up

FW_DRAWN = SYSEX_HEADER + (0x06, 0x5D, 0x4C)  # E16 Live: 'screen drawn'

FW_SETTINGS_REPLY = SYSEX_HEADER + (0x06, 0x13, 0x4C)  # E16 Live v24: the settings saved on it

FW_BEAT_REPORT = SYSEX_HEADER + (0x06, 0x1A, 0x4C)  # (10 Dec) E16 Live v39: where its beat boxes are (answer to 06 1A)

BB_LOCK_STEP = 0.03  # (11 Dec) the beat lock moves this share of the way to a reading behind it (likely stale) ...

BB_LOCK_STEP_AHEAD = 0.3  # ... and this share towards one ahead of it (Live's readings are late, never early)

BB_LOCK_IGNORE_MS = 60  # (11 Dec) a reading further off than this (but not a jump): ignored as stale / jitter

BB_OWD_MAX_MS = 150  # (11 Dec) at most this much added for the messages' travel time to the E16

BB_REPORT_WARN_MS = 30  # (10 Dec) the E16's boxes this far from Live: a line in the log right away

FW_SAVED_REPLY = SYSEX_HEADER + (0x06, 0x12, 0x4C)

FW_FORGOT_REPLY = SYSEX_HEADER + (0x06, 0x14, 0x4C)

FW_DRAWN_TIMEOUT = 1.0

PLAY_HOLD_S = 0.4  # a playing clip that reports "stopped" for less than this stays shown as playing

FW_PACE_SCREENS = True  # E16 Live v16+: send the next clip screen only after the last one is drawn (no queue, no lag)

FW_STYLED_LABELS_CMD = SYSEX_HEADER + (0x06, 0x0B)  # E16 Live v4: labels + inverted cells (~100 bytes)

FW_CHAR_STOP = "\x7f"  # E16 Live v5: stop square (empty clip slot with a stop button)

FW_CHAR_PLAY = "\x80"  # E16 Live v5: play triangle

FW_LONG_LABELS_CMD = SYSEX_HEADER + (0x06, 0x0C)  # E16 Live v7: full names, long ones scroll on the E16

FW_NAME_MAX = 16

FAST_SCROLL_STEPS = 3  # E16 Live: knob clicks per scroll step (2 still felt too fast)

FB_NAV_QUIET = 0  # after a changed view the line waits 1 s, so scrolling stays quick

COMBO_FB_SPEED = 11  # push 12

COMBO_FB_HYBRID = 14  # push 15: hybrid test - the E16's label screen + our own top strip (off/128/256 bytes)

FB_HYBRID_SIZES = (0, 128, 256, -256)  # -256 = strip 256, smart: reset to label mode only when needed,
#   no strip while scrolling (it returns FB_SCROLL_SETTLE ticks after the last scroll step)

COMBO_FB_PARTIAL = 12  # push 13: send a partial screen (test), cycling through FB_PARTIAL_SIZES

FB_PARTIAL_SIZES = (1023, 896, 768)  # measured: all answered in 0.02 s (stripes), so size isn't it

FB_BURST_SIZES = (1024, 1023, 512)  # push 16 + push 13: 10 screens back to back, one answer at the end

FB_BURST_COUNT = 10

COMBO_FB_TRIM = 13  # push 14: switch FB_MODE between "title" and "lines"

FB_MODE = "title"  # "title": a playing track's name flashes inverted with the beat, sent as a small
#   top strip (FB_TITLE_BYTES); the playing clip has a fixed line under its name.
#   "lines": the line under the clip grows with the bar (full screens).

FB_GRID_LINES = False  # no lines under the clips (room for the bigger font); the green ring shows the playing clip

FB_FLASH_LENGTH = 0.25  # "every beat": how long the bright (inverted) flash lasts, in beats

FB_TITLE_BLINK = "steady"  # "steady": inverted while playing, no flashing; "every beat": inverted the first half of each beat; "beat": beats 1 and 3; "bar": beat 1 only

FB_SCENE_BLINK = "steady"  # "steady": inverted while a clip in the scene plays; flashing: "every beat" = first half of each beat (E16 Live firmware;
#   with the stock firmware this falls back to "bar"), "bar" = inverted the first half of each bar, "beat" = beats 1 and 3, "off"
#   (each scene flash is a full screen, ~0.4 s of the E16's time)

FB_TITLE_BYTES = 256  # top 2 of the 8 pixel rows = the track names

FB_SHOW_SECONDS_PER_KB = 0.42  # measured: the E16 shows a full screen (1 KB) in ~0.4 s

FB_SHOW_OVERHEAD = 0.03

FB_TRIM = False

FB_PARTIAL_HOLD_TICKS = 50  # the test screen stays 5 s before the normal screen returns

COMBO_FB_ENCODING = 8  # push 9

COMBO_FB_TEST = 9  # push 10

COMBO_FB_TOGGLE = 10  # push 11

FONT_WIDTH = 7

FONT_HEIGHT = 12

# (8 Dec, SeihQN) The E16 turned 90 degrees to the left (stood on its side): knob N as you see it is still position N.
# Kept next to the script in the local settings file (drivers/base.py LOCAL_FILE, controller_local.json; it was
# e16_orientation.json) as {"turned": "left"} or "0"; changing it reloads the script.

ORIENT_CHOICES = ("0", "left")

E16_UPDATE_SHIFT_PUSH = 10  # (8 Dec) firmware v36, held 2 s: the E16's update mode (the firmware does it; turned too)

E16_OFF_SHIFT_PUSH = 11  # (8 Dec) firmware v36, held 2 s: the E16 switches off

TURNED_SCREEN_CMDS = (0x02, 0x03, 0x0A, 0x0B, 0x0C, 0x0D, 0x0E, 0x0F, 0x10)  # every E16 screen command

def orient_read(folder):
    """(8 Dec) Everything in the local settings file (base.LOCAL_FILE): "turned", and (v38) "beat_lead"."""
    return local_read(folder)

def orient_load(folder):
    value = str(orient_read(folder).get("turned", "0"))
    return value if value in ORIENT_CHOICES else "0"

def beat_lead_load(folder):
    """(8 Dec, SeihQN: the counting is just behind the beat) How many ms earlier the turned E16's beat boxes run."""
    try:
        value = int(orient_read(folder).get("beat_lead", TURNED_BEAT_LEAD_MS))
    except Exception:
        value = TURNED_BEAT_LEAD_MS
    return value if value in BEAT_LEAD_CHOICES else TURNED_BEAT_LEAD_MS

def orient_phys(index, turned):
    """Logical knob position (as you see the E16) -> the E16's own knob number."""
    if turned != "left" or not 0 <= index < 16:
        return index
    r, c = index // 4, index % 4
    return c * 4 + (3 - r)  # turned left: the E16's top row is your left column, its top right knob your top left

def orient_ring_leds(turned):
    return 4 if turned == "left" else 0  # LEDs on each ring (16, clockwise): a mark meant for the top stays on top

TURNED_FRAME_GAP_S = 0.3  # (9 Dec, SeihQN: the BPM lagged while turning) at most one turned screen per this; the latest always follows

TURNED_COUNTDOWN = True  # (10 Dec, SeihQN) beat boxes count down: beat 1 = all, beat 2 = all but the first, ... the last beat = the last box

TURNED_BEAT_LEAD_MS = 60  # (8 Dec) firmware v36 beat boxes: ms added to where Live says it is (+ = earlier boxes); the default (SeihQN: just behind the beat at 0)

BEAT_LEAD_CHOICES = tuple(range(-100, 301))  # (8 Dec, SeihQN: 1 ms steps, - / + / typed) the tablet's E16 tab; + = earlier; kept in the local settings file (controller_local.json). (10 Dec) shown on the tablet as "Delay offset" = -beat_lead

TURNED_BEAT_RESYNC_MS = 25  # resend the beat timing when the E16's clock is off by more than this

SEIHQN_ORB = (  # (8 Dec) the SEIHQN orb for the E16's screen, 26 x 26: thin white outline, the sky lit, the ridge dark, from the original logo
    ".........########.........",
    ".......############.......",
    ".....################.....",
    "....##################....",
    "...####################...",
    "..######################..",
    "..######################..",
    ".#..#####################.",
    ".#...####################.",
    "#......###################",
    "#.......##################",
    "#........#################",
    "#.............############",
    "#..............###########",
    "#...............##########",
    "#................#########",
    "#.................########",
    ".#..................#####.",
    ".#...................####.",
    "..#...................##..",
    "..#....................#..",
    "...#..................#...",
    "....#................#....",
    ".....##............##.....",
    ".......##........##.......",
    ".........########.........",
)

def turned_boxes(num):
    """(8 Dec) The beat boxes on the turned screen: (u, v, w, h) on the portrait canvas, one per beat (max 8)."""
    n = max(1, min(8, int(num)))
    gap = 2
    w = (64 - gap * (n - 1)) // n
    left = (64 - (w * n + gap * (n - 1))) // 2
    return [(left + k * (w + gap), 56, w, 14) for k in range(n)]

def turned_boxes_fb(num):
    """The same boxes on the E16's own 128 x 64 screen: (x, y, w, h) (see pt_to_fb: x = 127 - v, y = u)."""
    return [(127 - (v + h - 1), u, h, w) for u, v, w, h in turned_boxes(num)]

def pt_text(canvas, u, v, text, scale=1, value=1):
    """(8 Dec) Text into a portrait canvas (rows of 0/1, canvas[v][u], 64 wide, 128 tall), optionally scaled up."""
    w, h = len(canvas[0]), len(canvas)
    for i, char in enumerate(text):
        code = ord(char)
        columns = FONT[code - 32] if 32 <= code < 127 else FONT[ord("?") - 32]
        for dx, bits in enumerate(columns):
            for dy in range(FONT_HEIGHT):
                if bits >> dy & 1:
                    for sx in range(scale):
                        for sy in range(scale):
                            px, py = u + (i * FONT_WIDTH + dx) * scale + sx, v + dy * scale + sy
                            if 0 <= px < w and 0 <= py < h:
                                canvas[py][px] = value

def pt_rect(canvas, u, v, w, h, fill=True):
    for py in range(v, v + h):
        for px in range(u, u + w):
            if 0 <= py < len(canvas) and 0 <= px < len(canvas[0]):
                if fill or py in (v, v + h - 1) or px in (u, u + w - 1):
                    canvas[py][px] = 1

def pt_centre(canvas, v, text, scale=1):
    width = len(text) * FONT_WIDTH * scale
    pt_text(canvas, max(0, (len(canvas[0]) - width) // 2), v, text, scale)

def pt_to_fb(canvas):
    """The portrait canvas (64 x 128, as you see the E16 turned left) -> the E16's 128 x 64 screen."""
    buf = fb_blank()
    for v in range(128):
        row = canvas[v]
        x = 127 - v
        for u in range(64):
            if row[u]:
                buf[u][x] = 1
    return buf

FONT = (  # DejaVu Sans Mono Bold 11 px, one int per pixel column (bit 0 = top), ASCII 32-126
    (0, 0, 0, 0, 0, 0, 0),  # ' '
    (0, 0, 0, 446, 446, 0, 0),  # '!'
    (0, 0, 14, 0, 14, 0, 0),  # '"'
    (64, 456, 124, 462, 248, 78, 8),  # '#'
    (0, 152, 308, 2046, 308, 224, 0),  # '$'
    (78, 74, 46, 464, 336, 456, 0),  # '%'
    (0, 224, 494, 318, 482, 384, 480),  # '&'
    (0, 0, 0, 14, 0, 0, 0),  # "'"
    (0, 0, 120, 510, 771, 0, 0),  # '('
    (0, 0, 771, 510, 120, 0, 0),  # ')'
    (0, 36, 24, 126, 24, 36, 0),  # '*'
    (0, 32, 32, 248, 32, 32, 0),  # '+'
    (0, 1024, 896, 384, 0, 0, 0),  # ','
    (0, 0, 96, 96, 96, 0, 0),  # '-'
    (0, 0, 384, 384, 0, 0, 0),  # '.'
    (0, 512, 384, 112, 12, 2, 0),  # '/'
    (0, 252, 510, 258, 274, 510, 252),  # '0'
    (0, 258, 258, 510, 510, 256, 256),  # '1'
    (0, 258, 386, 322, 306, 286, 268),  # '2'
    (0, 258, 274, 274, 274, 494, 236),  # '3'
    (0, 96, 88, 76, 510, 510, 64),  # '4'
    (0, 286, 286, 274, 274, 498, 226),  # '5'
    (0, 248, 510, 278, 274, 498, 224),  # '6'
    (0, 2, 258, 482, 250, 62, 6),  # '7'
    (0, 236, 494, 274, 274, 494, 236),  # '8'
    (0, 28, 318, 290, 418, 510, 124),  # '9'
    (0, 0, 408, 408, 0, 0, 0),  # ':'
    (0, 1024, 920, 408, 0, 0, 0),  # ';'
    (0, 96, 96, 240, 144, 144, 408),  # '<'
    (0, 80, 80, 80, 80, 80, 80),  # '='
    (0, 408, 144, 144, 240, 96, 96),  # '>'
    (0, 4, 434, 430, 14, 0, 0),  # '?'
    (248, 260, 626, 650, 650, 1020, 0),  # '@'
    (0, 384, 504, 94, 94, 504, 384),  # 'A'
    (0, 510, 510, 274, 274, 494, 236),  # 'B'
    (0, 120, 252, 390, 258, 258, 132),  # 'C'
    (0, 510, 510, 258, 258, 510, 120),  # 'D'
    (0, 510, 510, 274, 274, 274, 258),  # 'E'
    (0, 510, 510, 18, 18, 18, 2),  # 'F'
    (0, 120, 252, 390, 290, 482, 484),  # 'G'
    (0, 510, 510, 16, 16, 510, 510),  # 'H'
    (0, 258, 258, 510, 510, 258, 258),  # 'I'
    (0, 128, 256, 258, 258, 510, 254),  # 'J'
    (0, 510, 510, 48, 124, 454, 386),  # 'K'
    (0, 510, 510, 256, 256, 256, 256),  # 'L'
    (0, 510, 508, 56, 56, 508, 510),  # 'M'
    (0, 510, 510, 28, 224, 510, 510),  # 'N'
    (0, 252, 510, 258, 258, 510, 252),  # 'O'
    (0, 510, 510, 34, 34, 62, 28),  # 'P'
    (0, 252, 510, 258, 258, 1022, 252),  # 'Q'
    (0, 510, 510, 34, 34, 222, 412),  # 'R'
    (0, 156, 286, 306, 306, 482, 228),  # 'S'
    (0, 2, 2, 510, 510, 2, 2),  # 'T'
    (0, 254, 510, 256, 256, 510, 254),  # 'U'
    (0, 6, 126, 480, 480, 126, 6),  # 'V'
    (30, 510, 480, 24, 480, 510, 30),  # 'W'
    (0, 258, 462, 120, 120, 462, 258),  # 'X'
    (0, 2, 30, 504, 504, 30, 2),  # 'Y'
    (0, 386, 450, 370, 282, 270, 262),  # 'Z'
    (0, 0, 1023, 1023, 513, 0, 0),  # '['
    (0, 2, 12, 112, 384, 512, 0),  # '\\'
    (0, 0, 513, 1023, 1023, 0, 0),  # ']'
    (8, 12, 6, 6, 12, 8, 0),  # '^'
    (2048, 2048, 2048, 2048, 2048, 2048, 2048),  # '_'
    (0, 1, 3, 2, 0, 0, 0),  # '`'
    (0, 192, 488, 296, 296, 504, 496),  # 'a'
    (0, 511, 511, 264, 264, 504, 240),  # 'b'
    (0, 240, 504, 408, 264, 264, 264),  # 'c'
    (0, 240, 504, 264, 264, 511, 511),  # 'd'
    (0, 240, 504, 296, 296, 312, 304),  # 'e'
    (0, 8, 510, 511, 9, 9, 0),  # 'f'
    (0, 240, 1528, 1288, 1288, 2040, 1016),  # 'g'
    (0, 511, 511, 8, 8, 504, 496),  # 'h'
    (0, 264, 264, 507, 507, 256, 256),  # 'i'
    (0, 1032, 1032, 2043, 1019, 0, 0),  # 'j'
    (0, 511, 511, 32, 248, 392, 256),  # 'k'
    (1, 1, 255, 511, 256, 256, 0),  # 'l'
    (0, 504, 504, 8, 504, 8, 504),  # 'm'
    (0, 504, 504, 8, 8, 504, 496),  # 'n'
    (0, 240, 504, 264, 264, 504, 240),  # 'o'
    (0, 2040, 2040, 264, 264, 504, 240),  # 'p'
    (0, 240, 504, 264, 264, 2040, 2040),  # 'q'
    (0, 0, 504, 504, 8, 8, 8),  # 'r'
    (0, 176, 312, 360, 360, 456, 208),  # 's'
    (8, 8, 510, 510, 264, 264, 0),  # 't'
    (0, 248, 504, 256, 256, 504, 504),  # 'u'
    (0, 24, 248, 448, 448, 248, 24),  # 'v'
    (24, 504, 448, 32, 448, 504, 24),  # 'w'
    (0, 264, 408, 240, 240, 408, 264),  # 'x'
    (0, 1032, 1144, 1984, 480, 120, 8),  # 'y'
    (0, 392, 456, 328, 296, 312, 280),  # 'z'
    (0, 32, 32, 991, 991, 513, 513),  # '{'
    (0, 0, 0, 2047, 0, 0, 0),  # '|'
    (0, 513, 513, 991, 991, 32, 32),  # '}'
    (0, 16, 16, 16, 32, 32, 32),  # '~'
)

def fb_text(buf, x, y, text, max_chars=None, value=1):
    """Draw text into a 128x64 list of rows of 0/1 (buf[y][x]); value 0 = black text (on a white box)."""
    if max_chars is not None:
        text = text[:max_chars]
    for i, char in enumerate(text):
        code = ord(char)
        columns = FONT[code - 32] if 32 <= code < 127 else FONT[ord("?") - 32]
        for dx, bits in enumerate(columns):
            px = x + i * FONT_WIDTH + dx
            if not 0 <= px < FB_WIDTH:
                continue
            for dy in range(FONT_HEIGHT):
                if bits >> dy & 1 and 0 <= y + dy < FB_HEIGHT:
                    buf[y + dy][px] = value

def fb_hline(buf, x, y, width, thickness=1, dotted=False):
    for py in range(y, y + thickness):
        if 0 <= py < FB_HEIGHT:
            for px in range(x, x + width):
                if 0 <= px < FB_WIDTH and (not dotted or px % 2 == 0):
                    buf[py][px] = 1

def fb_blank():
    return [[0] * FB_WIDTH for _ in range(FB_HEIGHT)]

def fb_bytes(buf):
    """Rows of pixels -> 1024 bytes in SSD1306 page order."""
    data = []
    for page in range(FB_HEIGHT // 8):
        for x in range(FB_WIDTH):
            byte = 0
            for bit in range(8):
                if buf[page * 8 + bit][x]:
                    byte |= 1 << bit
            data.append(byte)
    return data

def make_framebuffer_sysex(buf, encoding=FB_ENCODING):
    data = fb_bytes(buf)
    if encoding == "nibbles":
        payload = []
        for byte in data:
            payload.extend((byte >> 4, byte & 0x0F))
        payload = tuple(payload)
    elif encoding == "low7":
        payload = tuple(b & 0x7F for b in data)  # loses the bottom pixel of each row: diagnostic only
    else:
        payload = sysex_pack7(data)
    return FRAMEBUFFER_CMD + payload + (0xF7,)

def make_partial_framebuffer_sysex(buf, size):
    return FRAMEBUFFER_CMD + sysex_pack7(fb_bytes(buf)[:size]) + (0xF7,)

def fb_test_pattern(encoding):
    """Border, a diagonal from the top left, and the encoding's name: shows
    whether the E16 accepts the encoding and which way round the screen is."""
    buf = fb_blank()
    fb_hline(buf, 0, 0, FB_WIDTH)
    fb_hline(buf, 0, FB_HEIGHT - 1, FB_WIDTH)
    for y in range(FB_HEIGHT):
        buf[y][0] = buf[y][FB_WIDTH - 1] = 1
        buf[y][y] = 1  # diagonal: starts top left
    fb_text(buf, 70, 4, "TOP")
    fb_text(buf, 4, 26, "FB " + encoding)
    fb_text(buf, 70, 50, "BOTTOM")
    return buf


class E16Driver(ControllerDriver):
    """The OXI E16 with the E16 Live firmware. `self.h` is the control surface (the core)."""

    key = "e16"
    name = "OXI E16"
    short_name = "E16"
    setup_name = "E16 setup"
    CAPS = frozenset(("rgb_rings", "labels", "screen"))
    # firmware-dependent capabilities: the E16 Live version they need (0 = any E16 Live)
    FW_CAPS = {"fast_firmware": 0, "detent_turns": 0, "grid_screen": 4, "clips_screen": 16, "sliding_screen": 16,
               "device_settings": 24, "beat_clock": 27, "ring_patterns": 30, "ring_overlays": 31, "ring_overlays_3": 33,
               "power_combos": 36}
    TEST_COMBOS = (COMBO_FB_ENCODING, COMBO_FB_TEST, COMBO_FB_TOGGLE, COMBO_FB_SPEED, COMBO_FB_PARTIAL, COMBO_FB_TRIM,
                   COMBO_FB_HYBRID)

    def __init__(self, host, folder=None, load_settings=True):
        ControllerDriver.__init__(self, host, folder, load_settings)
        self._fb_on = FRAMEBUFFER  # experiment: draw the clip pages with the framebuffer
        self._fb_speed = FB_SPEED
        self._fb_partial = -1  # index into FB_PARTIAL_SIZES of the last partial test
        self._fb_hold = 0  # ticks the partial test screen stays
        self._fb_trim = FB_TRIM
        self._fb_mode = FB_MODE
        self._fast_fw = False  # set when the E16 answers as the E16 Live firmware
        self._fw_waiting = 0.0  # E16 Live: when the last screen went out, until it reports 'drawn'
        self._fw_pending = False  # E16 Live v16+: a screen / rings waiting for the 'drawn' answer
        self._play_seen = {}  # what was seen playing when (see _steady)
        self._fw_beats = None  # beats per bar last sent to the E16
        self._fw_slide_mode = "on"  # "on" / "slow" (test) / "off"
        self._fw_slide = True  # E16 Live v16+: the screen slides when scrolling (push 16 + push 12 toggles)
        self._fw_screen = None  # E16 Live: the bytes on its display (None = unknown, send all)
        self._fw_last_styled = None  # E16 Live v4: the last styled labels sent
        self._fw_version = 0
        self._fw_last_view = None  # v16: (page, track offset, row offset) of the last screen sent
        self._fb_hybrid = 0  # hybrid test: strip size in bytes (0 = off)
        self._hy_fbmode = False  # a strip was sent since the last reset: the E16 ignores labels
        self._hy_strip_pending = False
        self._fb_busy_until = 0.0  # when the E16 will have shown everything sent so far (estimate)
        self._fb_sent_at = 0.0  # when the last screen went out (wall clock)
        self._fb_partial_size = None
        self._fb_probe = None  # time a screen went out, waiting for the E16's answer
        self._fb_log_lines = []
        self._fb_log_flushed = self._now()
        self._fb_notice = None  # short text shown on the E16 itself (e.g. the new speed)
        self._fb_notice_ticks = 0
        self._fb_encoding = FB_ENCODING
        self._fb_test = False
        self._fb_last = None
        self._fb_dirty = False  # the picture needs sending
        self._fb_since = 99  # ticks since the last screen was sent
        self._fb_quiet = 0  # after a view change: no line updates for this many ticks
        self._fb_content = None  # the last sent view, ignoring how far the lines have grown
        self._fb_scrolling = 0  # ticks left in 'scrolling': the fast label screen is shown
        # (8 Dec) the E16 turned 90 degrees left: each position listens to the E16 knob that now sits there
        self._turned = orient_load(folder) if load_settings else "0"
        self._beat_lead = beat_lead_load(folder) if load_settings else TURNED_BEAT_LEAD_MS
        self._e16_here = False  # True once the E16 replied to a hello
        self._hello_misses = 0  # hellos that went unanswered (or a replug): non-zero = greet and repaint at the reply

    def _now(self):
        return self.h._now()

    # ---------------------------------------------------------------- capabilities
    @property
    def firmware(self):
        return self._fw_version if self._fast_fw else 0

    def has(self, cap):
        need = self.FW_CAPS.get(cap)
        if need is not None:
            return bool(self._fast_fw and self._fw_version >= need)
        if cap == "beat_boxes":
            return bool(self._turned_fw_beats())
        if cap == "turned_screen":
            return self._turned != "0"
        return cap in self.CAPS

    # ---------------------------------------------------------------- set-up and the link
    def make_controls(self, encoder_cls, button_cls):
        """The inputs from the E16 in remote mode, per knob position: the turns (relative CC, channel 1) and the push
        (note); and the Shift button. With the E16 turned, a position takes the CC and note of the physical knob that
        now sits there (orient_phys)."""
        encoders, pushes = [], []
        for pos in range(NUM_KNOBS):
            wire = orient_phys(pos, self._turned)  # the E16's own knob, 0-15: CC wire + 1, note wire
            encoders.append(encoder_cls(MIDI_CC_TYPE, E16_CH, wire + 1, KNOB_MAP_MODE, name="Encoder_%d" % (pos + 1)))
            pushes.append(button_cls(True, MIDI_NOTE_TYPE, E16_CH, wire, name="Push_%d" % (pos + 1)))
        shift = button_cls(True, MIDI_NOTE_TYPE, E16_CH, SHIFT_NOTE, name="Shift")
        return encoders, pushes, shift

    def connect(self):
        self._hello()

    def ports_changed(self):
        """(8 Dec) Live calls this when its MIDI ports change: the E16 was plugged in again, or came back from its
        update mode with new firmware. It forgot everything (arc start, beat boxes, screen, rings): say hello again,
        and its answer redraws it all (and tells the firmware version). Before, the script went on as if nothing happened."""
        self.h.log_message(LOG_PREFIX + "MIDI ports changed: hello to the E16 again")
        self._e16_here = False
        self._hello_misses += 1  # a replug counts as a miss: its reply repaints everything (no 'no answer' message)
        self._fw_waiting = 0.0
        self._hello()

    def disconnect(self):
        # the E16 is left dark and back in its own mode
        self.h._send_midi(ring_arcs_message([(ring, (0, 0, 0), 0, False) for ring in range(NUM_KNOBS)]))
        self.h._send_midi(E16_GOODBYE)

    def drops(self, midi_bytes):
        """(8 Dec) The E16 turned: none of the knob screens go out (they'd be sideways); _turned_screen draws its own."""
        if self._turned != "0" and not self.__dict__.get("_info_out"):
            head = len(SYSEX_HEADER)
            mb = midi_bytes
            if len(mb) > head + 1 and tuple(mb[:head + 1]) == SYSEX_HEADER + (0x06,) and mb[head + 1] in TURNED_SCREEN_CMDS:
                return True
        return False

    def page_changed(self):
        self._fw_screen = None
        self._fw_last_styled = None
        self._fb_test = False
        self._fb_last = None
        self._fb_dirty = False  # the picture needs sending
        self._fb_since = 99  # ticks since the last screen was sent
        self._fb_quiet = 0  # after a view change: no line updates for this many ticks
        self._fb_content = None  # the last sent view, ignoring how far the lines have grown
        self._fb_scrolling = 0  # ticks left in 'scrolling': the fast label screen is shown

    def screen_stale(self, full=True):
        self._fw_screen = None
        self._fw_last_styled = None
        if full:
            self._fb_last = None
            self._fb_content = None

    # ---------------------------------------------------------------- rings
    def send_rings(self, states):
        """Amount rings (index, colour, amount, bipolar) and, from E16 Live v30,
        pattern rings (index, colour, 0, "box" / "cross")."""
        normal = [st for st in states if not isinstance(st[3], str)]
        patterns = [(st[0], st[1], st[3]) for st in states if isinstance(st[3], str)]
        if patterns and not (self._fast_fw and self._fw_version >= 30):
            normal += [(index, (0, 0, 0), 0, False) for index, color, name in patterns]  # older firmware: dark
            patterns = []
        turned = self._turned
        ph = lambda i: orient_phys(i, turned)
        rturn = (self.h._setup["ring_turn"] + orient_ring_leds(turned)) % 16
        if normal:
            self.h._send_midi(ring_arcs_message([(ph(st[0]),) + tuple(st[1:4]) for st in normal]))
        if patterns:
            self.h._send_midi(make_pattern_sysex([(ph(i), c, n) for i, c, n in patterns], rturn))
        overlays = [st for st in states if len(st) > 4 and st[4]]
        if overlays and self._fast_fw and self._fw_version >= 31:
            # after the rings: drawing a ring clears its overlay on the E16
            raw = []
            for st in overlays:
                marks = list(st[4])
                if self._fw_version < 34 and len(marks) > 2 and "soloed" in marks:
                    marks.remove("soloed")  # (3 Dec) older firmware: 2 layers - mute and playing win
                for layer, name in enumerate(marks[:3 if self._fw_version >= 34 else 2]):  # v33: ring + 16, v34: ring + 32
                    leds, (r, g, b) = RING_OVERLAYS[name] if isinstance(name, str) else name  # (10 Dec) or (leds, rgb)
                    mask = 0
                    for led in leds:
                        mask |= 1 << ((led + rturn) % 16)
                    raw.extend((ph(st[0]) + 16 * layer, mask & 0x7F, (mask >> 7) & 0x7F, mask >> 14, r, g, b))
            self.h._send_midi(SYSEX_HEADER + (0x06, 0x17) + sysex_pack7(raw) + (0xF7,))

    def hold_rings(self):
        if self._fw_paced():
            self._fw_pending = True  # rings follow with the next screen
            return True
        return False

    def note(self, text):
        if self._fb_active():
            self._fb_note(text)

    def flush_log(self, now=False):
        self._fb_flush_log(now)

    # ---------------------------------------------------------------- labels and the page screens
    def send_labels(self, title, labels):
        self._fw_screen = None
        self._fw_last_styled = None
        self.h._send_midi(label_screen_message(title, labels))

    def show_labels(self, title, labels, fill="_", grid=False):
        if self._fb_active() and self._fast_fw and self._fw_version >= 4 and not self._fb_test and not self._fb_hold:
            self._fw_styled_draw()  # E16 Live v4: send the change now, not at the next 0.1 s tick
            return
        if self._fb_active() and not self._fb_scrolling:
            # Framebuffer only: sending the labels first made the E16 flash its
            # own label screen before every update (seen on the device).
            self._fb_dirty = True  # sent on the next tick: many changes in a row = one screen
            return
        smart = self._fb_hybrid < 0 and grid
        reset = smart and self._hy_fbmode
        if reset:
            # Out of remote mode and straight back in: the E16 shows labels again
            self.h._send_midi(E16_GOODBYE)
            self.h._send_midi(E16_HELLO)
            self._hy_fbmode = False
            self._fb_note("hybrid reset")
        self._fw_screen = None  # the E16 now shows labels: next drawn screen goes whole
        self._fw_last_styled = None
        if self._fast_fw and title:
            # E16 Live firmware draws the title left aligned at full width: no workaround fill needed
            title = title.replace(fill, " ")
        self.h._send_midi(label_screen_message(title, labels))
        self.h._phone_set(title, labels)
        if smart and self._fb_scrolling:
            self._hy_strip_pending = True  # the strip comes back when scrolling stops
        elif self._fb_hybrid and grid:
            self.h._send_midi(make_partial_framebuffer_sysex(self._hybrid_strip(), abs(self._fb_hybrid)))
            self._hy_fbmode = True
            self._hy_strip_pending = False
            self._fb_note("hybrid labels + strip %d" % self._fb_hybrid)
        if reset:
            self.h._ctl_rings_lost()  # the reset may have cleared the rings: draw them again
        if grid:
            self._fb_note("labels page %d scrolling=%d" % (self.h._page + 1, self._fb_scrolling))

    def draw_grid(self):
        self._fw_styled_draw()

    def draw_clips(self):
        self._tc_fw_draw()

    def beat_redraw(self):
        if self.h._grid_page() and self._fast_fw and self._fw_version >= 4 \
                and self._fb_active() and not self._fb_test and not self._fb_hold:
            self._fw_styled_draw()  # flashes exactly on the beat (sends only when something flips)
            return True
        if self.h._clips_page() and self._fast_fw and self._fw_version >= 16:
            self._tc_fw_draw()  # resent every bar, so the E16's beat stays in step
            return True
        return False

    def scrolling(self):
        if self._fb_hybrid < 0 and self.h._grid_page():
            self._fb_scrolling = FB_SCROLL_SETTLE  # hybrid: no strip while scrolling

    def scroll_clicks(self, default):
        """Clicks per scroll step: the E16 Live firmware sends one message per detent."""
        return FAST_SCROLL_STEPS if self._fast_fw else default

    def info_changed(self):
        self._turned_sent = None

    # ---------------------------------------------------------------- per tick
    def tick(self):
        self._turned_screen()
        self._turned_beats()

    def send_metre(self):
        self._send_fw_beats()

    def tick_screen(self):
        if self._fb_hybrid < 0 and self._fb_scrolling and not self._fb_active():
            self._fb_scrolling -= 1
            if not self._fb_scrolling and self._hy_strip_pending and self.h._grid_page():
                self.h._send_midi(make_partial_framebuffer_sysex(self._hybrid_strip(), abs(self._fb_hybrid)))
                self._hy_fbmode = True
                self._hy_strip_pending = False
                self._fb_note("hybrid strip after scrolling")
        self._fb_draw()  # clip pages: the progress lines move on (sent only when changed)

    # ---------------------------------------------------------------- settings stored on the E16
    def settings_state(self):
        return {"slide": self._fw_slide_mode, "fw": self._fw_version, "turned": self._turned,
                "beat_lead": self._beat_lead}

    def set_setting(self, key, value):
        if key == "turned":
            self._turned_set(value)  # (8 Dec) E16 turned 90 degrees left
            return True
        if key == "beat_lead":
            self._beat_lead_set(value)  # (8 Dec) beat boxes earlier
            return True
        if key == "slide_mode":
            if value in ("on", "slow", "off"):
                self._fw_slide_mode = value
                self._fw_slide = value != "off"
            return True
        return False

    def setting_changed(self, key, values):
        if self._fw_version >= 24 or key in ("slide_x", "slide_y", "name_speed", "title_look"):  # v24+ keeps them all
            self._send_fw_settings()

    def send_settings(self, values):
        self._send_fw_settings()

    def save_settings(self, values):
        self._send_fw_settings()
        self.h._send_midi(SYSEX_HEADER + (0x06, 0x12, 0xF7))  # the E16 answers saved / not

    def forget_settings(self):
        self.h._send_midi(SYSEX_HEADER + (0x06, 0x14, 0xF7))

    def _setup_from_e16(self, data):
        """E16 Live v24: the settings saved on the E16 (sent after hello)."""
        if len(data) < 11 or data[0] != 1:
            return
        values = {"slide_x": data[1] | data[2] << 8, "slide_y": data[3] | data[4] << 8, "name_speed": data[5],
                  "track_clicks": data[6], "scene_clicks": data[7], "double": data[8] * 25,
                  "hold": data[9] * 100, "vol_step": data[10]}
        if len(data) >= 12:
            values["title_look"] = data[11]
        if len(data) >= 13:
            values["ring_turn"] = data[12]
        if len(data) >= 14:
            values["empty_light"] = data[13]
        self.h._ctl_settings_loaded(values)

    # ---------------------------------------------------------------- Shift overlay, screen tests
    def shift_marks(self):
        if self._fast_fw and self._fw_version >= 36:
            # (8 Dec) firmware v36: Shift + push 11 / 12, held 2 s: the E16's update mode / the E16 switches off
            return {E16_UPDATE_SHIFT_PUSH: "upd", E16_OFF_SHIFT_PUSH: "off"}
        return {}

    def test_combo(self, index):
        self._fb_combo(index)

    # ---------------------------------------------------------------- moved from the core unchanged (self.h = the core)
    def handle_sysex(self, midi_bytes):
        """Live passes every SysEx message from the E16 here; each kind of answer goes to its own handler."""
        for prefix, handler in ((FW_BEAT_REPORT, self._sysex_beat_report),
                                (FW_SETTINGS_REPLY, self._sysex_setup_reply),
                                (FW_SAVED_REPLY, self._sysex_setup_reply),
                                (FW_FORGOT_REPLY, self._sysex_setup_reply),
                                (FW_DRAWN, self._sysex_drawn),
                                (E16_HELLO_REPLY, self._sysex_hello_answer)):
            if tuple(midi_bytes[:len(prefix)]) == prefix:
                handler(midi_bytes)
                return

    def _sysex_beat_report(self, midi_bytes):
        try:
            with self.h.component_guard():
                self._bb_report(sysex_unpack7(midi_bytes[len(FW_BEAT_REPORT):-1]))
        except Exception as error:
            self.h.log_message(LOG_PREFIX + "beat report: %r" % (error,))

    def _sysex_setup_reply(self, midi_bytes):
        """E16 Live v24+: its saved settings, or the answer to 'save' / 'forget'."""
        head = tuple(midi_bytes[:len(FW_SETTINGS_REPLY)])
        data = sysex_unpack7(midi_bytes[len(FW_SETTINGS_REPLY):-1])
        with self.h.component_guard():
            if head == FW_SETTINGS_REPLY:
                self._setup_from_e16(data)
            elif head == FW_SAVED_REPLY:
                ok = bool(data and data[0])
                if ok:
                    self.h._setup_dirty = False
                self.h._setup_status("Saved on the E16" if ok else "SAVE FAILED")
            else:
                ok = bool(data and data[0])
                self.h._setup_dirty = True
                self.h._setup_status("E16 forgot them" if ok else "FORGET FAILED")

    def _sysex_drawn(self, midi_bytes):
        if self._fw_waiting:
            self._fb_note("drawn %.3f s after sending" % (self._now() - self._fw_waiting))
        self._fw_waiting = 0.0  # E16 Live drew the last screen: the next may go
        if self._fw_pending:
            # what changed while it was drawing goes out now, in one go (rings, then the screen)
            self._fw_pending = False
            if self.h._grid_page() or self.h._clips_page():
                with self.h.component_guard():
                    if self.h._clips_page():
                        self._tc_fw_draw()
                    else:
                        self._fw_styled_draw()  # the screen first, then the rings
                    self.h._draw_all()

    def _sysex_hello_answer(self, midi_bytes):
        """06 53: the answer to the hello. E16 Live adds 'L' (0x4C) and its version (proto.h)."""
        after = midi_bytes[len(E16_HELLO_REPLY):]
        fast = len(after) > 1 and after[0] == 0x4C
        version = after[1] if fast else None
        if fast and self._fast_fw and self._fw_version != version:
            self.h.log_message(LOG_PREFIX + "E16 Live firmware v%d (was v%d)" % (version, self._fw_version))
            self.h.show_message("E16 Live firmware v%d" % version)
        if fast:
            self._fw_version = version
        if fast and not self._fast_fw:
            self._fast_fw = True  # the E16 runs the E16 Live firmware: screens cost nothing
            self.h.log_message(LOG_PREFIX + "E16 Live firmware v%d" % version)
            self.h.show_message("E16 Live firmware detected")
            if self._fw_version < 24:
                self._send_fw_settings()  # v24+ keeps its own (saved) settings and sends them to us
            self._fw_beats = None  # sent with the next update
        self._turned_bb = None  # (v36) a hello clears the E16's beat boxes: send their timing again
        self._turned_sent = None  # ... and the turned screen
        if fast and self._fw_version >= 35 and orient_ring_leds(self._turned):
            # v35: arcs start a quarter turn on, so they start at the top of the turned E16
            # (the E16 goes back to 0 on every hello, so this is sent after each one)
            self.h._send_midi(SYSEX_HEADER + (0x06, 0x18, orient_ring_leds(self._turned), 0xF7))
            self.h._ctl_rings_lost(later=True)  # draw the arcs again from their new start
        if self._fb_probe is not None:
            took = self._now() - self._fb_probe
            self._fb_probe = None
            if self._fb_partial_size:
                self._fb_note("answer %.3f s after TEST %s" % (took, self._fb_partial_size))
                self._fb_partial_size = None
            else:
                self._fb_note("answer %.3f s after screen" % took)
        self._e16_replied()

    def _fb_note(self, text):
        if FB_TIMING_LOG:
            self._fb_log_lines.append("%.3f %s" % (self._now(), text))

    def _fb_flush_log(self, now=False):
        if not self._fb_log_lines or (not now and self._now() - self._fb_log_flushed < 2.0):
            return
        self._fb_log_flushed = self._now()
        lines, self._fb_log_lines = self._fb_log_lines, []
        # Into Live's own Log.txt (a file next to the script can't be written on this Mac).
        for line in lines:
            self.h.log_message("fbt " + line)

    def _hello(self, wait=HELLO_ANSWER_TICKS):
        """Send the hello (proto.h 55) and look again `wait` ticks later; the reply (06 53) lands in _e16_replied."""
        self.h._send_midi(E16_HELLO)
        self.h.schedule_message(wait, self._hello_check)

    def _hello_check(self):
        """A hello's waiting time is over. Replied: nothing to do. Still silent: count the miss (only a first miss, with
        no replug before it, reaches the status bar) and send the next hello."""
        if self._e16_here:
            return
        if not self._hello_misses:
            self.h.show_message(E16_SILENT_TEXT)
            self.h.log_message(LOG_PREFIX + "no reply to the hello yet, sending it again")
        self._hello_misses += 1
        self._hello(HELLO_AGAIN_TICKS)

    def _e16_replied(self):
        """First reply to the current hello round. Missed or replugged before: tell the user and repaint it all."""
        if not self._e16_here:
            self._e16_here = True
            if self._hello_misses:
                self.h.show_message(E16_READY_TEXT)
                self.h.log_message(LOG_PREFIX + "the E16 replied, drawing it again")
                self.h._ctl_answered(back=True)

    def _fw_paced(self):
        """E16 Live v16+: a screen is on its way (USB carries ~3 bytes/ms, so a
        screen + rings take ~0.1 s). Scrolling faster would queue them and the
        E16 would keep sliding after the knob stopped; instead what changes
        meanwhile goes out as one update when the E16 says 'drawn'."""
        return (FW_PACE_SCREENS and self._fast_fw and self._fw_version >= 16
                and (self.h._grid_page() or self.h._clips_page())
                and self.__dict__.get("_turned", "0") == "0"  # (9 Dec) turned: the screens never go out, so no 'drawn' comes back
                and self._fw_waiting and self._now() - self._fw_waiting < FW_DRAWN_TIMEOUT)

    def _hybrid_strip(self):
        """Hybrid test strip: text in both top corners, so you can see whether
        our strip sits on top of the E16's own label screen."""
        buf = fb_blank()
        fb_text(buf, 0, 0, "<LEFT")
        right = "RIGHT>"
        fb_text(buf, FB_WIDTH - len(right) * FONT_WIDTH, 0, right)
        return buf

    def _fb_active(self):
        return self._fb_on and self.h._grid_page() and self.h._sb is None  # (the scene settings: plain labels)

    def _fb_combo(self, index):
        """Push 16 held + push 9 / 10 / 11: try the next encoding / test pattern / on-off."""
        if index == COMBO_FB_SPEED and self._fast_fw and self._fw_version >= 16:
            # E16 Live: push 16 + push 12 switches the sliding on / off (to compare)
            modes = ["on", "slow", "off"]
            self._fw_slide_mode = modes[(modes.index(self._fw_slide_mode) + 1) % len(modes)]
            self._fw_slide = self._fw_slide_mode != "off"
            self.h.show_message("E16: sliding %s" % {"on": "ON", "slow": "SLOW (test: 1 px every 30 ms)",
                                                     "off": "OFF (jumps)"}[self._fw_slide_mode])
            return
        self._fw_screen = None  # tests draw on their own: the next screen goes whole
        self._fw_last_styled = None
        if index == COMBO_FB_TOGGLE:
            self._fb_on = not self._fb_on
            self._fb_test = False
            self.h.show_message("E16 framebuffer %s" % ("ON" if self._fb_on else "OFF (normal labels)"))
            self._fb_last = None
            self.h._draw_labels()
            return
        if index == COMBO_FB_HYBRID:
            sizes = FB_HYBRID_SIZES
            self._fb_hybrid = sizes[(sizes.index(self._fb_hybrid) + 1) % len(sizes)] if self._fb_hybrid in sizes else 0
            self._fb_on = not self._fb_hybrid  # hybrid: the normal label screen, plus our strip
            self._fb_test = False
            self._fb_last = None
            self.h.show_message("E16 hybrid test: %s" % (("strip %d bytes%s" % (abs(self._fb_hybrid), " + RESET" if self._fb_hybrid < 0 else "")) if self._fb_hybrid else "OFF"))
            self._fb_note("hybrid %d" % self._fb_hybrid)
            self.h._draw_labels()
            return
        if index == COMBO_FB_SPEED:
            self._fb_speed = (self._fb_speed + 1) % len(FB_SPEEDS)
            text = "Speed: every %.1fs" % (FB_SPEEDS[self._fb_speed] / 10.0)
            self.h.show_message("E16 framebuffer " + text)
            self._fb_notice, self._fb_notice_ticks = text, 25  # also on the E16 screen for 2.5 s
            self._fb_since = 99  # show the new speed at once
            self._fb_dirty = True
            return
        if not self.h._grid_page():
            self.h.show_message("E16 framebuffer: only on the clip pages (2 and 8)")
            return
        if index == COMBO_FB_TRIM:
            self._fb_mode = "off" if self._fb_mode == "title" else "title"
            text = "Flashing names %s" % ("ON" if self._fb_mode == "title" else "OFF")
            self.h.show_message("E16 framebuffer " + text)
            self._fb_notice, self._fb_notice_ticks = text, 25
            self._fb_probe = None
            self._fb_since = 99
            self._fb_dirty = True
            self._fb_note(text)
            return
        if index == COMBO_FB_PARTIAL:
            # Burst test: 10 screens of one size back to back, then one question.
            # The E16 handles messages in order, so its answer comes when it has
            # taken in all 10: total time / 10 = time per screen.
            self._fb_partial = (self._fb_partial + 1) % len(FB_BURST_SIZES)
            size = FB_BURST_SIZES[self._fb_partial]
            for number in range(1, FB_BURST_COUNT + 1):
                buf = fb_blank()
                fb_text(buf, 4, 8, "BURST %d bytes" % size)
                fb_text(buf, 4, 30, "screen %d of %d" % (number, FB_BURST_COUNT))
                fb_hline(buf, 4, 48, number * 12, 6)  # a bar that grows with each screen
                if size >= FB_WIDTH * FB_HEIGHT // 8:
                    self.h._send_midi(make_framebuffer_sysex(buf, self._fb_encoding))
                else:
                    self.h._send_midi(make_partial_framebuffer_sysex(buf, size))
            self._fb_partial_size = "BURST %d x%d" % (size, FB_BURST_COUNT)
            self._fb_hold = FB_PARTIAL_HOLD_TICKS + 30  # 8 s before the normal screen returns
            self._fb_probe = self._now()
            self.h._send_midi(E16_HELLO)
            self._fb_note("burst %d bytes x%d sent" % (size, FB_BURST_COUNT))
            self.h.show_message("E16 burst test: 10 screens of %d bytes" % size)
            return
        self._fb_on = True
        if index == COMBO_FB_ENCODING:
            names = FB_ENCODINGS
            position = names.index(self._fb_encoding) if self._fb_encoding in names else -1
            self._fb_encoding = names[(position + 1) % len(names)]
            self._fb_test = True  # show the test pattern in the new encoding
        else:
            self._fb_test = not self._fb_test
        self.h.show_message("E16 framebuffer: encoding %s%s" % (self._fb_encoding, ", TEST PATTERN" if self._fb_test else ""))
        self.h._draw_labels()  # labels first, then the framebuffer on top

    def _fb_progress(self, slot=None):
        """0.0-1.0: how far the line under a playing clip has grown."""
        song = self.h.song()
        if FB_PROGRESS == "clip" and slot is not None:
            try:
                clip = slot.clip
                length = clip.loop_end - clip.loop_start
                if length > 0:
                    return ((clip.playing_position - clip.loop_start) % length) / length
            except Exception:
                pass
        if not song.is_playing:
            return 0.0
        bar = self.h._bar_length()
        return self.h._bar_pos(song.current_song_time) / bar  # (10 Dec) Live's own bars

    def _fb_ops(self):
        """What the clip page shows, as a short list of drawing steps (cheap to
        build). Only when this list changes is the picture rendered and sent."""
        ops = []
        if self._fb_notice_ticks > 0 and self._fb_notice:
            # A message box over the top two rows (e.g. the new speed).
            ops.append(("text", 0, FB_TITLE_Y, self._fb_notice, None))
            ops.append(("line", 0, FB_ROW_Y[0] - 2, FB_WIDTH, 1, False))
            return ops + [op for op in self._fb_ops_page() if op[2] >= FB_ROW_Y[0]]
        return self._fb_ops_page()

    def _fb_ops_page(self):
        ops = []
        tracks = self.h._clip_tracks()
        scenes = self.h._clip_scenes()
        if not tracks or not scenes:
            return [("text", 0, FB_TITLE_Y, self.h._clips_position(), None)]
        for column, track in enumerate(tracks):
            try:
                name = track_label(track.name).replace(" ", "") or "?"
            except Exception:
                name = "?"
            if self._fb_mode == "title" and self._fb_title_on(track):
                ops.append(("box", FB_COLUMN_X[column], FB_TITLE_Y, 31, FONT_HEIGHT))  # inverted name
                ops.append(("itext", FB_COLUMN_X[column] + 1, FB_TITLE_Y, name, FB_CELL_CHARS))
            else:
                ops.append(("text", FB_COLUMN_X[column], FB_TITLE_Y, name, FB_CELL_CHARS))
        ops.append(("line", 0, FB_ROW_Y[0] - 2, FB_WIDTH, 1, True))
        width = None  # bar progress, worked out once
        for index in range(NUM_KNOBS):
            row, column = self.h._clip_cell(index)
            x, y = FB_COLUMN_X[column], FB_ROW_Y[row]
            try:
                kind, target = self.h._clip_target(index)
            except Exception:
                continue
            line_y = y + FB_LINE_OFFSET
            if kind == "scene":
                name = (target.name or "").strip() or str(self.h._scene_index(index) + 1)
                if self._fb_mode == "title" and self._fb_scene_on(target):
                    # A scene with clips playing flashes (part of the view: needs a full screen)
                    ops.append(("sbox", x, y - 1, 31, FONT_HEIGHT + 1))
                    ops.append(("sitext", x + 1, y, name.replace(" ", ""), FB_CELL_CHARS))
                else:
                    ops.append(("text", x, y, name.replace(" ", ""), FB_CELL_CHARS))
                if self.h._scene_playing(target):
                    if width is None:
                        width = self._fb_line_width(self._fb_progress())
                    ops.append(("line", x, line_y, width, FB_LINE_THICKNESS, False))
            elif kind == "group":  # (13 Dec) a group tile: the group's name
                ops.append(("text", x, y, (target[0].name or "").strip().replace(" ", ""), FB_CELL_CHARS))
            elif kind == "slot" and target.has_clip:
                ops.append(("text", x, y, (target.clip.name or "").strip(), FB_CELL_CHARS))
                if slot_triggered(target):
                    ops.append(("line", x, line_y, FB_LINE_WIDTH, 1, True))  # waiting for the bar
                elif slot_playing(target):
                    if FB_PROGRESS == "clip":
                        clip_width = self._fb_line_width(self._fb_progress(target))
                    else:
                        if width is None:
                            width = self._fb_line_width(self._fb_progress())
                        clip_width = width
                    ops.append(("line", x, line_y, clip_width, FB_LINE_THICKNESS, False))
        if not FB_GRID_LINES:
            ops = [op for op in ops if op[0] != "line" or op[2] == FB_ROW_Y[0] - 2]  # keep the separator only
        return ops

    @staticmethod
    def _fb_render(ops):
        buf = fb_blank()
        for op in ops:
            if op[0] == "text":
                fb_text(buf, op[1], op[2], op[3], op[4])
            elif op[0] in ("itext", "sitext"):
                fb_text(buf, op[1], op[2], op[3], op[4], 0)
            elif op[0] in ("box", "sbox"):
                for y in range(op[2], min(FB_HEIGHT, op[2] + op[4])):
                    for x in range(op[1], min(FB_WIDTH, op[1] + op[3])):
                        buf[y][x] = 1
            else:
                fb_hline(buf, op[1], op[2], op[3], op[4], dotted=op[5])
        return buf

    def _fb_gap_ticks(self):
        return FB_SPEEDS[self._fb_speed]

    def _fb_scene_on(self, scene):
        """Is this playing scene's name inverted right now? FB_SCENE_BLINK:
        "bar" = first half of each bar (2 full screens per bar), "beat" = beats 1 and 3."""
        song = self.h.song()
        if FB_SCENE_BLINK == "off":
            return False
        try:
            scene_key = ("scene", list(song.scenes).index(scene))
        except Exception:
            scene_key = ("scene", getattr(scene, "name", ""))
        if not self._steady(scene_key, self.h._scene_playing(scene)):
            return False
        if FB_SCENE_BLINK == "steady":
            return True
        if not song.is_playing:
            return False
        position = self.h._bar_pos(song.current_song_time)  # (10 Dec) Live's own bars
        if FB_SCENE_BLINK == "every beat" and self._fast_fw:
            return position % 1.0 < FB_FLASH_LENGTH
        if FB_SCENE_BLINK == "beat" or (self._fast_fw and FB_SCENE_BLINK != "off"):
            return int(position) % 2 == 0
        return position < self.h._bar_length() / 2.0

    def _steady(self, key, playing):
        """Live sometimes reports a playing clip as not playing for a moment
        (e.g. when it loops). Shown as 'stopped' only after PLAY_HOLD_S without
        playing, so a title or line doesn't flicker off and on."""
        now = self._now()
        if playing:
            self._play_seen[key] = now
            return True
        seen = self._play_seen.get(key)
        return seen is not None and now - seen < PLAY_HOLD_S

    def _fb_title_on(self, track):
        """Title mode: is this playing track's name inverted right now?"""
        song = self.h.song()
        if not self._steady(("track", self.h._track_number(track)), self.h._clip_playing(track)):
            return False
        if FB_TITLE_BLINK == "steady":
            return True
        if not song.is_playing:
            return False
        position = self.h._bar_pos(song.current_song_time)  # (10 Dec) Live's own bars
        if FB_TITLE_BLINK == "every beat":
            return position % 1.0 < FB_FLASH_LENGTH  # a short bright flash at the start of every beat
        beat = int(position)
        return beat == 0 if FB_TITLE_BLINK == "bar" else beat % 2 == 0

    def _fb_line_width(self, progress):
        if self._fb_mode == "title":
            return FB_LINE_WIDTH  # a fixed line under the playing clip
        """Bar progress -> line length. The line grows in steps (at most
        FB_LINE_STEPS per bar), never more steps than screens fit in a bar at
        the current tempo and speed, so it stays in time instead of lagging."""
        song = self.h.song()
        try:
            bar_seconds = self.h._bar_length() * 60.0 / song.tempo
        except Exception:
            bar_seconds = 2.0
        fit = int(bar_seconds / max(self._fb_gap_ticks() * 0.1, FB_MIN_INTERVAL))
        steps_per_bar = max(1, min(FB_LINE_STEPS, fit))
        steps = min(steps_per_bar, int(progress * steps_per_bar) + 1)
        return steps * FB_LINE_WIDTH // steps_per_bar

    @staticmethod
    def _fb_view(ops):
        """The drawing steps with every progress line's length set to 0: what
        changes when you scroll or a clip starts/stops, but not as the bar runs."""
        view = []
        for op in ops:
            if op[0] == "box":
                continue  # a flashing name: not a change of view
            if op[0] == "itext":
                op = ("text", op[1] - 1) + op[2:]
            elif op[0] == "line" and op[4] == FB_LINE_THICKNESS and not op[5]:
                op = op[:3] + (0,) + op[4:]
            view.append(op)
        return tuple(view)

    def _fw_styled_draw(self):
        """E16 Live v4: the clip page as labels with highlights (~100 bytes instead
        of ~1000): track names on top, playing tracks / scenes inverted while they
        flash. Sent only when something changed."""
        if self.h._sb is not None and self.h._grid_page():
            self.h._draw_labels()  # the scene launch settings: plain labels (sent only when they change)
            return
        title = [" "] * 16
        labels = [""] * NUM_KNOBS
        full_title = [""] * 4  # v7: full names, the E16 scrolls the long ones
        numbers = [0] * 4  # v13: track numbers, fixed left of the titles
        cell_numbers = [0] * NUM_KNOBS  # v14: scene numbers, fixed left of the scene names
        full = [""] * NUM_KNOBS
        centered = 0  # v12: cells shown centred and still (the row names)
        title_mask = cells_mask = lines_mask = 0
        tracks = self.h._clip_tracks()
        if not tracks or not self.h.song().scenes:  # (the view may show only mixer rows: still a full screen)
            text = self.h._clips_position()[:16]
            title = list(text.ljust(16))
        else:
            for column, track in enumerate(tracks[:4]):
                try:
                    name = track_label(track.name).replace(" ", "")[:4] or "?"
                except Exception:
                    name = "?"
                for i, char in enumerate(name):
                    title[column * 4 + i] = char
                try:
                    full_title[column] = track_label(track.name).strip()[:FW_NAME_MAX]
                except Exception:
                    full_title[column] = name
                numbers[column] = min(255, self.h._track_number(track))
                if self._fb_mode == "title" and self._fb_title_on(track):
                    title_mask |= 1 << column
            for index in range(NUM_KNOBS):
                try:
                    kind, target = self.h._clip_target(index)
                    if kind == "scene":
                        number = self.h._scene_index(index) + 1
                        name = (target.name or "").strip()
                        if self._fw_version >= 14:
                            cell_numbers[index] = min(255, number)  # small and fixed; the name rolls beside it
                            # (no name: just the small number, nothing rolls)
                        else:
                            name = name or str(number)  # no name: the number itself, full size
                        labels[index] = name.replace(" ", "")[:4]
                        full[index] = name[:FW_NAME_MAX]
                        if self._fb_mode == "title" and self._fb_scene_on(target):
                            cells_mask |= 1 << index
                    elif kind == "slot" and target.has_clip:
                        labels[index] = (target.clip.name or "").strip()[:4]
                        full[index] = (target.clip.name or "").strip()[:FW_NAME_MAX]
                        if self.h._vol_show and self.h._vol_show[0] == index and self._now() < self.h._vol_show[1]:
                            text = self.h._rounded(self.h._clip_volume_level(self.h._clip_volume(index))[1])
                            labels[index] = full[index] = text
                            centered |= 1 << index
                        row_kind, scene_at = self.h._row_entry(index // 4)
                        playing = slot_playing(target) and not slot_triggered(target)
                        if self._steady(("slot", self.h._clip_track_offset + index % 4, scene_at), playing):
                            lines_mask |= 1 << index  # v6: a line grows under it, once per bar
                    elif kind == "group":  # (13 Dec) a group tile: the group's name; waiting: flashes as a waiting clip
                        name = (target[0].name or "").strip()
                        labels[index] = name.replace(" ", "")[:4]
                        full[index] = name[:FW_NAME_MAX]
                        if self._fb_mode == "title" and self.h._grp_state(target[0], target[1])[2]:
                            cells_mask |= 1 << index
                    elif kind == "slot" and self._fw_version >= 5 and getattr(target, "has_stop_button", True):
                        labels[index] = FW_CHAR_STOP  # empty slot with a stop button, as in Live
                        full[index] = FW_CHAR_STOP
                except Exception:
                    labels[index] = ""
        song = self.h.song()
        bar_ms = into_ms = bar_index = 0
        if self._fw_version >= 6 and lines_mask and song.is_playing:
            try:
                beat_ms = 60000.0 / song.tempo
                bar = self.h._bar_length()
                bar_ms = int(round(bar * beat_ms))
                into_ms = int(self.h._bar_pos(song.current_song_time) * beat_ms)  # (10 Dec) Live's own bars
                bar_index = int(song.current_song_time // bar)  # resend every bar: the E16's clock stays in step
            except Exception:
                lines_mask = 0
        else:
            lines_mask = 0
        key = ("".join(title), tuple(labels), tuple(full_title), tuple(full), centered, tuple(numbers), tuple(cell_numbers),
               title_mask, cells_mask, lines_mask, bar_ms, bar_index)
        if key == self._fw_last_styled:
            return
        if self._fw_paced():
            self._fw_pending = True  # the E16 is still busy with the last screen: this one follows
            return
        self._fw_last_styled = key
        def chars(text, length):
            # printable ASCII, plus the firmware's icons (stop square, play triangle)
            return [ord(c) if 32 <= ord(c) < 127 or c in (FW_CHAR_STOP, FW_CHAR_PLAY) else ord("?")
                    for c in (text or "")[:length].ljust(length)]
        if self._fw_version >= 7:
            data = [title_mask, cells_mask & 0xFF, cells_mask >> 8, lines_mask & 0xFF, lines_mask >> 8,
                    bar_ms & 0xFF, (bar_ms >> 8) & 0xFF, into_ms & 0xFF, (into_ms >> 8) & 0xFF]
            command = FW_LONG_LABELS_CMD
            if self._fw_version >= 12:
                data += [centered & 0xFF, centered >> 8]
                command = SYSEX_HEADER + (0x06, 0x0D)
            if self._fw_version >= 16:
                # which way we scrolled since the last screen: the E16 slides to the new view
                view = (self.h._page, self.h._clip_track_offset, self.h._clip_scene_offset)
                dx = dy = 0
                last = self._fw_last_view
                if last and last[0] == view[0] and self._fw_slide:
                    dx, dy = view[1] - last[1], view[2] - last[2]
                    if self._fw_slide_mode == "slow" and self._fw_version >= 20:
                        dx, dy = max(-7, min(7, dx)) * 16, max(-7, min(7, dy)) * 16  # x16: the E16 slides slowly (test)
                self._fw_last_view = view
                tracks_now = len(self.h._clip_tracks())
                edge = 96
                data += [dx & 0xFF, dy & 0xFF, edge] + numbers + cell_numbers
                command = SYSEX_HEADER + (0x06, 0x10)
            elif self._fw_version >= 14:
                data += numbers + cell_numbers
                command = SYSEX_HEADER + (0x06, 0x0F)
            elif self._fw_version >= 13:
                data += numbers
                command = SYSEX_HEADER + (0x06, 0x0E)
            for name in full_title + full:
                name = (name or "")[:FW_NAME_MAX]
                data += [len(name)] + chars(name, len(name))
            message = command + sysex_pack7(data) + (0xF7,)
            self.h._send_midi(message)
            self.h._phone_set(" · ".join(t for t in full_title if t), full)
            self.h._phone_screen_set(full_title, full, numbers, cell_numbers,
                                   title_mask, cells_mask, lines_mask, centered)
            if self._fw_version >= 16 and FW_PACE_SCREENS:
                self._fw_waiting = self._now()  # the next screen waits for 'drawn'
            self._fb_note("full names title %x cells %x lines %x view %r" % (title_mask, cells_mask, lines_mask, self._fw_last_view))
            return
        data = chars(key[0], 16)
        for label in labels:
            data += chars(label, 4)
        data += [title_mask, cells_mask & 0xFF, cells_mask >> 8]
        if self._fw_version >= 6:
            data += [lines_mask & 0xFF, lines_mask >> 8, bar_ms & 0xFF, (bar_ms >> 8) & 0xFF,
                     into_ms & 0xFF, (into_ms >> 8) & 0xFF]
        self.h._send_midi(FW_STYLED_LABELS_CMD + sysex_pack7(data) + (0xF7,))
        self._fb_note("styled labels title %x cells %x" % (title_mask, cells_mask))

    def _fb_draw(self, force=False):
        """Called every tick (100 ms). Two priorities:
        - the view changed (scrolling, a clip starting or stopping): send at
          once (at most every FB_NAV_GAP ticks), then keep the line still for
          FB_NAV_QUIET ticks so the next scroll step isn't stuck behind it;
        - only the line grew (or a ring changed): send at the speed setting
          (push 16 + push 12), and not while you are scrolling."""
        if not self._fb_active():
            return
        if self._fast_fw and self._fw_version >= 4 and not self._fb_test and not self._fb_hold:
            self._fw_styled_draw()  # E16 Live v4: send text + highlights, the E16 draws them
            return
        self._fb_since += 1
        if self._fb_hold:
            self._fb_hold -= 1
            if self._fb_hold:
                return  # the partial test screen stays a few seconds
            self._fb_content = None  # then the normal screen comes back
        if self._fb_scrolling:
            self._fb_scrolling -= 1
            if self._fb_scrolling:
                return  # still scrolling: the label screen stays
            self._fb_content = None  # scrolling stopped: draw our screen again
            self._fb_since = max(self._fb_since, FB_NAV_GAP)
        if self._fb_notice_ticks > 0:
            self._fb_notice_ticks -= 1  # when it reaches 0 the picture changes back
        if self._fb_quiet > 0:
            self._fb_quiet -= 1
        try:
            key = (("test", self._fb_encoding),) if self._fb_test else tuple(self._fb_ops())
        except Exception:
            return
        view = key if self._fb_test else self._fb_view(key)
        if self._now() < self._fb_busy_until:
            return  # the E16 is still showing what we sent (it would queue this)
        if self._fast_fw and self._fw_waiting and self._now() - self._fw_waiting < FW_DRAWN_TIMEOUT \
                and self.__dict__.get("_turned", "0") == "0":  # (9 Dec) turned: no knob screens go out, nothing to wait for
            return  # E16 Live: wait until it reports the last screen drawn (nothing queues)
        size = FB_WIDTH * FB_HEIGHT // 8
        if force or view != self._fb_content:
            if self._fb_since < FB_NAV_GAP:
                return  # tried again next tick
            self._fb_quiet = FB_NAV_QUIET
        elif key == self._fb_last and not self._fb_dirty:
            return
        elif self._fb_mode == "title" and not self._fb_test:
            size = FB_TITLE_BYTES  # only the names flashed: send just the top strip
        elif self._fb_quiet > 0 or self._fb_since < self._fb_gap_ticks():
            return
        try:
            buf = fb_test_pattern(self._fb_encoding) if self._fb_test else self._fb_render(key)
            if self._fast_fw:
                # E16 Live: send only the pixel rows (pages) that changed
                data = fb_bytes(buf)
                old = self._fw_screen
                pages = [p for p in range(FB_HEIGHT // 8)
                         if old is None or data[p * FB_WIDTH:(p + 1) * FB_WIDTH] != old[p * FB_WIDTH:(p + 1) * FB_WIDTH]]
                if not pages:
                    self._fb_last, self._fb_content, self._fb_dirty = key, view, False
                    return
                first, last = pages[0], pages[-1]
                message = (SYSEX_HEADER + (0x06, 0x0A)
                           + sysex_pack7([first] + data[first * FB_WIDTH:(last + 1) * FB_WIDTH]) + (0xF7,))
                self._fw_screen = data
                self._fw_waiting = self._now()
            elif size < FB_WIDTH * FB_HEIGHT // 8:
                message = make_partial_framebuffer_sysex(buf, size)
            else:
                message = make_framebuffer_sysex(buf, self._fb_encoding)
        except Exception:
            return
        now = self._now()
        if self._fast_fw:
            self._fb_busy_until = 0.0  # E16 Live firmware: a screen takes ~0.5 ms, no pacing
        else:
            self._fb_busy_until = max(now, self._fb_busy_until) + FB_SHOW_SECONDS_PER_KB * size / 1024.0 + FB_SHOW_OVERHEAD
        changed = force or view != self._fb_content
        self._fb_last = key
        self._fb_content = view
        self._fb_dirty = False
        self._fb_since = 0
        self._fb_sent_at = self._now()
        started = self._now()
        self.h._send_midi(message)
        self._fb_note("screen %d bytes, send call %.3f s, view change %s" % (len(message), self._now() - started, changed))
        if not self._fast_fw:
            self._fb_probe = self._now()
            self.h._send_midi(E16_HELLO)  # the E16 answers once it has taken in the screen

    def _send_fw_settings(self):
        """E16 Live v23+: slide times and name speed live in the firmware; from
        v24 it keeps all the settings, to save them when you push Save."""
        if not (self._fast_fw and self._fw_version >= 23):
            return
        x, y = self.h._setup["slide_x"], self.h._setup["slide_y"]
        if self._fw_version >= 24:
            data = [1, x & 0xFF, x >> 8, y & 0xFF, y >> 8, self.h._setup["name_speed"], self.h._setup["track_clicks"],
                    self.h._setup["scene_clicks"], self.h._setup["double"] // 25, self.h._setup["hold"] // 100,
                    self.h._setup["vol_step"], self.h._setup["title_look"], self.h._setup["ring_turn"],
                    self.h._setup["empty_light"]]
        else:
            data = [x & 0xFF, x >> 8, y & 0xFF, y >> 8, self.h._setup["name_speed"] & 0x7F]
        self.h._send_midi(SYSEX_HEADER + (0x06, 0x11) + sysex_pack7(data) + (0xF7,))

    def _tc_fw_draw(self):
        """E16 Live v16+: page 8 like page 2: the track name (with its number) on
        top, the clip names rolling with their scene number left of them, a
        playing clip flashing with the beat. Sent only when something changed."""
        track = self.h._tc_track
        song = self.h.song()
        full_title = [""] * 4
        numbers = [0] * 4
        full = [""] * NUM_KNOBS
        cell_numbers = [0] * NUM_KNOBS
        centered = 0
        title_mask = cells_mask = lines_mask = 0
        show = self.h._tc_vol_show if self.h._tc_vol_show and self._now() < self.h._tc_vol_show[1] else None
        if track is not None:
            for column, t in enumerate(self.h._tc_shown_tracks()):  # the 4 tracks on top, one per column
                try:
                    full_title[column] = t.name or ""
                    numbers[column] = min(255, self.h._track_number(t))
                    if self.h._clip_playing(t):
                        title_mask |= 1 << column
                except Exception:
                    pass
            for index in range(self.h._tc_n()):
                slot = self.h._tc_slot(index)
                cell = self.h._tc_grp_cell(index)
                if cell is not None:  # (13 Dec) a group tile: the group's name, waiting / playing as a clip
                    try:
                        clips_, playing_, waiting_, n_ = self.h._grp_state(cell[0], cell[1])
                        full[index] = cell[0].name or ""
                        cell_numbers[index] = min(255, cell[1] + 1)
                        if waiting_:
                            cells_mask |= 1 << index
                        elif playing_:
                            lines_mask |= 1 << index
                    except Exception:
                        pass
                    continue
                if slot is None or not slot.has_clip:
                    continue
                if show and show[0] == index:
                    full[index] = self.h._tc_volume_text()
                    centered |= 1 << index
                    continue
                try:
                    full[index] = slot.clip.name or ""
                except Exception:
                    full[index] = ""
                cell_numbers[index] = min(255, self.h._tc_slot_index(index) + 1)  # the scene it is in
                if slot_triggered(slot):
                    cells_mask |= 1 << index
                elif slot_playing(slot):
                    lines_mask |= 1 << index  # flashes with the beat, the ring pulses
        bar_ms = into_ms = bar_index = 0
        if lines_mask and song.is_playing:
            try:
                beat_ms = 60000.0 / song.tempo
                bar = self.h._bar_length()
                bar_ms = int(round(bar * beat_ms))
                into_ms = int(self.h._bar_pos(song.current_song_time) * beat_ms)  # (10 Dec) Live's own bars
                bar_index = int(song.current_song_time // bar)
            except Exception:
                lines_mask = 0
        else:
            lines_mask = 0
        key = ("tc", tuple(full_title), tuple(full), centered, tuple(numbers), tuple(cell_numbers),
               title_mask, cells_mask, lines_mask, bar_ms, bar_index)
        if key == self._fw_last_styled:
            return
        if self._fw_paced():
            self._fw_pending = True
            return
        self._fw_last_styled = key
        self._fw_last_view = (self.h.CLIPS_PAGE, 0, 0)  # no slide from or to page 8
        def chars(text):
            return [ord(c) if 32 <= ord(c) < 127 or c in (FW_CHAR_STOP, FW_CHAR_PLAY) else ord("?") for c in text]
        data = [title_mask, cells_mask & 0xFF, cells_mask >> 8, lines_mask & 0xFF, lines_mask >> 8,
                bar_ms & 0xFF, (bar_ms >> 8) & 0xFF, into_ms & 0xFF, (into_ms >> 8) & 0xFF,
                centered & 0xFF, centered >> 8, 0, 0, 128] + numbers + cell_numbers
        for name in full_title + full:
            name = (name or "")[:FW_NAME_MAX]
            data += [len(name)] + chars(name)
        self.h._send_midi(SYSEX_HEADER + (0x06, 0x10) + sysex_pack7(data) + (0xF7,))
        self.h._phone_set(full_title[0], full)
        self.h._phone_screen_set(full_title, full, numbers, cell_numbers, title_mask, cells_mask, lines_mask, centered)
        if FW_PACE_SCREENS:
            self._fw_waiting = self._now()

    def _send_fw_beats(self):
        """E16 Live v27: beats per bar, so playing clips flip on every beat."""
        if not (self._fast_fw and self._fw_version >= 27):
            return
        try:
            beats = max(1, min(32, int(self.h.song().signature_numerator)))
        except Exception:
            beats = 4
        if beats != self._fw_beats:
            self._fw_beats = beats
            self.h._send_midi(SYSEX_HEADER + (0x06, 0x15, beats, 0xF7))

    def _turned_canvas(self, info):
        tempo, num, den, beat, playing, page, frz = info[:7]
        lid = len(info) > 7 and info[7]
        c = [[0] * 64 for _ in range(128)]  # (9 Dec, SeihQN) no page title at the top any more (the tablet shows the page)
        bpm = "%d" % int(round(tempo))  # (9 Dec, SeihQN) always rounded, always the big font
        pt_centre(c, 16, bpm, 2)
        # (9 Dec, SeihQN) no time signature line: the number of beat boxes says it
        for k, (u, v, w, h) in enumerate(turned_boxes(num)):  # the beats of the bar, filled up to the one playing
            pt_rect(c, u, v, w, h, fill=playing and beat > 0 and (k >= beat - 1 if TURNED_COUNTDOWN else k < beat))  # (8 Dec) the bar fills up; (10 Dec) or counts down
        if frz > 0:  # freeze: a bar across, with a mark where it catches (50 %)
            pt_rect(c, 0, 75, max(1, int(64 * min(100, frz) / 100.0)), 2)
            c[74][32] = c[77][32] = 1
        # (9 Dec, SeihQN) no LID on the screen any more: the tablet's E16 tab and the Shift overlay show the lid mode
        top = 84  # the SEIHQN orb with the name beneath it
        left = (64 - len(SEIHQN_ORB[0])) // 2
        for dv, row in enumerate(SEIHQN_ORB):
            for du, ch in enumerate(row):
                if ch == "#":
                    c[top + dv][left + du] = 1
        pt_centre(c, 114, "SEIHQN")
        return c

    def _turned_screen(self):
        """(8 Dec) The turned E16: its screen shows the general info, drawn upright for you (sent only when it changed)."""
        if self.__dict__.get("_turned", "0") == "0" or not self.__dict__.get("_e16_here", True):
            return
        try:
            info = self.h._turned_info()
        except Exception:
            return
        now = self._now()
        if info == self.__dict__.get("_turned_sent") and now - self.__dict__.get("_turned_at", 0.0) < 5.0:
            return
        if now - self.__dict__.get("_turned_at", 0.0) < TURNED_FRAME_GAP_S:  # (9 Dec) a frame takes ~0.3 s over USB: don't queue them
            return
        self._turned_sent, self._turned_at = info, now
        data = fb_bytes(pt_to_fb(self._turned_canvas(info)))
        self._info_out = True
        try:
            if self._fast_fw and self._fw_version >= 16:
                self.h._send_midi(SYSEX_HEADER + (0x06, 0x0A) + sysex_pack7([0] + data) + (0xF7,))
            else:
                self.h._send_midi(FRAMEBUFFER_CMD + sysex_pack7(data) + (0xF7,))
        finally:
            self._info_out = False
        if self._turned_fw_beats() and self.__dict__.get("_turned_bb") is None:
            self._turned_beats(force=True)

    def _turned_set(self, value):
        """(8 Dec) Tablet settings, E16 tab: normal / turned left. Kept in controller_local.json; the script reloads
        (the knobs are bound when it starts) and comes back on the same page."""
        value = str(value)
        if value not in ORIENT_CHOICES or value == self.__dict__.get("_turned", "0"):
            return
        if not self._orient_write(turned=value):
            return
        self.h.log_message(LOG_PREFIX + "E16 orientation -> %s: the script restarts" % value)
        self.h.show_message(MSG_PREFIX + "%s - restarting" % ("turned left" if value == "left" else "normal"))
        self.h._request_restart()  # the reloader sees a new seihqn4x4.py (the knobs are bound when it starts)

    def _orient_write(self, **changes):
        """(8 Dec) controller_local.json keeps "turned" and "beat_lead" (and the core's lid choice): change one, keep the
        others. The core writes the file (host._local_write)."""
        return self.h._local_write(**changes)

    def _beat_lead_set(self, value):
        """(8 Dec) Tablet settings, E16 tab: how many ms earlier the beat boxes run. No restart: sent right away."""
        try:
            value = int(float(value))
        except (TypeError, ValueError):
            return
        if value not in BEAT_LEAD_CHOICES:
            return
        self._beat_lead = value
        self._orient_write(beat_lead=value)
        self.h.log_message(LOG_PREFIX + "beat boxes %d ms earlier" % value)
        self._turned_beats(force=True)

    def _turned_fw_beats(self):
        """(8 Dec) Firmware v36 and the E16 turned: the E16 fills the beat boxes on its own clock."""
        return (self.__dict__.get("_turned", "0") != "0" and self.__dict__.get("_fast_fw")
                and self.__dict__.get("_fw_version", 0) >= 36)

    def _turned_beats(self, force=False):
        """(8 Dec) Tell the E16 where in the bar Live is (06 19), when it doesn't know yet or its clock is off by
        more than TURNED_BEAT_RESYNC_MS (a jump in the song, a tempo change); otherwise it runs on its own."""
        if not self._turned_fw_beats() or not self.__dict__.get("_e16_here", True):
            return
        song = self.h.song()
        tempo = max(20.0, float(song.tempo))
        playing = bool(song.is_playing)
        now = self._now()
        raw = float(song.current_song_time)
        # (11 Dec, the root cause of the late boxes) Live's song position only moves in steps (the audio buffer, ~23 ms,
        # plus the main thread's jitter) and a stale reading is always BEHIND: resending a single reading whenever it
        # differed from the guess by 25 ms dragged the E16 late about twice a second. Now a lock of song beats to the
        # wall clock, nudged 10 % towards each reading; readings > 60 ms off are ignored; a real jump (> 1/4 beat), a
        # tempo / bar / play change or a hello re-seeds it at once.
        jumped = False
        song_pos = raw
        if playing:
            lock = self.__dict__.get("_bb_lock")
            if lock is None or lock[2] != tempo or force:
                self._bb_lock = (now, raw, tempo)  # (a tempo change sends anyway: the bar's length changed)
            else:
                est = lock[1] + (now - lock[0]) * tempo / 60.0
                err = raw - est
                if abs(err) > 0.25:
                    self._bb_lock = (now, raw, tempo)
                    jumped = True
                    est = raw
                elif abs(err) * 60000.0 / tempo <= BB_LOCK_IGNORE_MS:
                    est += (BB_LOCK_STEP_AHEAD if err > 0 else BB_LOCK_STEP) * err  # a reading can be late, never early: follow the freshest
                    self._bb_lock = (now, est, tempo)
                else:
                    self._bb_lock = (now, est, tempo)
                song_pos = est
        else:
            self._bb_lock = None
        owd = min(BB_OWD_MAX_MS, float(self.__dict__.get("_bb_owd", 0.0) or 0.0)) if playing else 0.0
        num, den, phase_pos = self.h._bb_metre(song_pos)  # (11 Dec) the old metre until a new scene lands
        bar_ms = int(round(num * 4.0 / den * 60000.0 / tempo))
        into = (phase_pos % (num * 4.0 / den)) * 60000.0 / tempo + self.__dict__.get("_beat_lead", TURNED_BEAT_LEAD_MS) + owd
        into = int(round(into)) % max(1, bar_ms)
        last = self.__dict__.get("_turned_bb")  # (sent at, into, bar ms, playing, boxes)
        if playing:
            # (10 Dec, SeihQN's video: Live at 1667.1.3, the E16 already on box 2) the E16 is told where it is once every bar
            # anyway, a little after the bar line: its own clock (or a message that got lost) can't keep it a beat off
            bar_no = int(math.floor(phase_pos / (num * 4.0 / den)))
            if bar_no != self.__dict__.get("_turned_bb_bar"):
                self._turned_bb_bar = bar_no
                if self.__dict__.get("_fw_version", 0) >= 39:
                    # (10 Dec) ask the E16 where its boxes are BEFORE correcting them: the answer shows what it had drifted to
                    self._bb_q = (now, float(song.current_song_time), into, bar_ms, self.__dict__.get("_bb_sent", 0))
                    self.h._send_midi(SYSEX_HEADER + (0x06, 0x1A, 0xF7))
                force = True
                if self._now() - self.__dict__.get("_turned_bb_logt", 0.0) > 60.0:
                    self._turned_bb_logt = self._now()
                    try:
                        bt = song.get_current_beats_song_time()
                        live = "%d.%d.%d" % (int(bt.bars), int(bt.beats), int(bt.sub_division))
                    except Exception:
                        live = "?"
                    guess = None if last is None else int((last[1] + (now - last[0]) * 1000.0) % max(1, last[2]))
                    self.h.log_message(LOG_PREFIX + "beat boxes: Live %s, song %.2f, the E16 told %d ms into a %d ms bar (it was at about %s ms)"
                                     % (live, float(song.current_song_time), into, bar_ms, guess))
        try:  # (10 Dec) events that could put the boxes off: the bar's length, and jumps in the song position
            ev = self.__dict__.get("_bb_ev")
            st = float(song.current_song_time)
            if ev is not None:
                if ev[2] != bar_ms or ev[3] != num:
                    self.h.log_message(LOG_PREFIX + "beat boxes: bar now %d ms (%d/%d, %.2f BPM; was %d ms)" % (bar_ms, num, den, tempo, ev[2]))
                if playing and ev[4]:
                    jump = (st - ev[1]) - (now - ev[0]) * tempo / 60.0
                    if abs(jump) > 0.25 and now - ev[0] < 1.0:
                        self.h.log_message(LOG_PREFIX + "beat boxes: the song position jumped %+.2f beats (song %.2f)" % (jump, st))
            self._bb_ev = (now, st, bar_ms, num, playing)
        except Exception:
            pass
        if last is not None and not force and not jumped:
            at, into0, bar0, play0, num0 = last
            if bar0 == bar_ms and play0 == playing and num0 == num:
                return  # (11 Dec) playing: once a bar (above), on a jump or a change - never from one reading
        self._turned_bb = (now, into, bar_ms, playing, num)
        boxes = turned_boxes_fb(num)
        fw = self.__dict__.get("_fw_version", 0)
        flags = (1 if playing else 0) | (2 if fw >= 37 else 0) | (4 if fw >= 38 else 0)  # v37: fill the bar up, box by box; v38: empty on the off-beat
        if fw >= 39 and TURNED_COUNTDOWN:
            flags |= 8  # (10 Dec, SeihQN) v39: count down - beat 1 = all boxes, then one fewer from the left each beat
        body = [len(boxes), flags, bar_ms & 255, bar_ms >> 8 & 255, bar_ms >> 16 & 255,
                into & 255, into >> 8 & 255, into >> 16 & 255]
        for box in boxes:
            body += list(box)
        self.h._send_midi(SYSEX_HEADER + (0x06, 0x19) + tuple(sysex_pack7(body)) + (0xF7,))
        self._bb_sent = self.__dict__.get("_bb_sent", 0) + 1  # (10 Dec) to compare with what the E16 says it got
        self._bb_last_send = (now, into, bar_ms, "jump" if jumped else ("bar" if force else "change"), bool(self.__dict__.get("_fw_waiting")))

    def _bb_report(self, d):
        """(10 Dec, SeihQN: the boxes a beat ahead of Live's 1667.1.3) the E16's own answer, compared with where Live was when
        it was asked. Off by more than BB_REPORT_WARN_MS: a line now; every minute a summary (largest difference, messages
        sent and received - lost ones show there, a slow drift as a growing difference, a jump right after its event)."""
        if len(d) < 11:
            return
        q = self.__dict__.get("_bb_q")
        if q is None:
            return
        self._bb_q = None
        now = self._now()
        sent_at, song_at, want, bar_ms, sent_n = q
        boxes, flags = d[0], d[1]
        e_bar = d[2] | d[3] << 8 | d[4] << 16
        e_into = d[5] | d[6] << 8 | d[7] << 16
        e_msgs = d[8] | d[9] << 8
        rtt = (now - sent_at) * 1000.0
        if rtt <= 500.0:  # (11 Dec) the travel time to the E16, smoothed: added to what it is told
            self._bb_owd = 0.8 * float(self.__dict__.get("_bb_owd", 0.0) or 0.0) + 0.2 * (rtt / 2.0)
        err = ((e_into - want + bar_ms / 2.0) % max(1, bar_ms)) - bar_ms / 2.0 if e_bar == bar_ms else None
        st = self.__dict__.setdefault("_bb_stats", {"t": now, "n": 0, "max": 0.0, "sum": 0.0, "rtt": 0.0, "sent0": sent_n, "got0": e_msgs})
        st["n"] += 1
        if err is not None:
            st["max"] = max(st["max"], abs(err))
            st["sum"] += err
        st["rtt"] = max(st["rtt"], rtt)
        if err is None:  # (11 Dec) a metre switch on its way (the question went out just before the new bar): counted, not a warning
            st["sw"] = st.get("sw", 0) + 1
        elif abs(err) > BB_REPORT_WARN_MS:
            if now - self.__dict__.get("_bb_warn_t", 0.0) > 5.0:
                self._bb_warn_t = now
                ls = self.__dict__.get("_bb_last_send")
                self.h.log_message(LOG_PREFIX + "beat boxes OFF: the E16 at %d ms of a %d ms bar, Live at %d ms of %d (%s ms) - %d boxes, flags %d, "
                                 "asked %.0f ms ago, song %.2f; last message to it %.1f s before the question (%s%s)"
                                 % (e_into, e_bar, want, bar_ms, ("%+.0f" % err) if err is not None else "bar differs", boxes, flags,
                                    rtt, song_at, (sent_at - ls[0]) if ls else -1, ls[3] if ls else "-", ", a screen was on its way" if ls and ls[4] else ""))
        if now - st["t"] >= 60.0:
            sent = sent_n - st["sent0"]
            got = (e_msgs - st["got0"]) % 65536
            self.h.log_message(LOG_PREFIX + "beat boxes, last %.0f s: %d checks, largest difference %.0f ms, average %+.0f ms, slowest answer %.0f ms; "
                             "messages sent %d, received %d%s; one-way delay ~%.0f ms%s" % (now - st["t"], st["n"], st["max"], st["sum"] / max(1, st["n"]), st["rtt"],
                                                                 sent, got, "" if sent == got else " - %d LOST" % (sent - got),
                                                                 float(self.__dict__.get("_bb_owd", 0.0) or 0.0),
                                                                 "; metre switches %d" % st["sw"] if st.get("sw") else ""))
            self._bb_stats = {"t": now, "n": 0, "max": 0.0, "sum": 0.0, "rtt": 0.0, "sent0": sent_n, "got0": e_msgs}
