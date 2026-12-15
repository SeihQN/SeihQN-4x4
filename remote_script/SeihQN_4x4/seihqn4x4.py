"""SeihQN 4x4 - a remote script for playing Ableton Live 12 live with a 4x4 MIDI controller (16 push encoders) and a tablet.

The tablet is the NAVIGATOR: it shows the set and decides what the knobs reach; a tap on it never changes the music.
The controller is the MANIPULATOR: its knobs and pushes change Live. The script is a generic core (this file: pages,
tiles, clocks, songs and sections, the launch settings, the mixer, the tablet server, the move log) plus one driver per
controller (drivers/: the core knows only an abstract 4x4 controller, drivers/base.py; see drivers/README.md).

This version is implemented and tested for the OXI E16 only (its driver: drivers/e16.py). Other 4x4 controllers have
not been tested and would need their own driver.

The pages as the knobs see them (knob 1 = top left, knob 16 = bottom right; "screen" = the controller's own display,
on the E16 its OLED; details marked E16 are that controller's only):

NAVIGATION RULE (every page): knob 15 = left / right (tracks, devices),
knob 16 = up / down (scenes, slots, banks, views). These two knobs never
change sound; on a page without that direction they stay dark.

PAGE 1 - MIXER (14 tracks at a time)
  - knobs 1-14       -> track volume; tap push -> mute / unmute;
                        long push -> the volume becomes its default (sends: Strips / Track FX)
  - turn knob 15     -> the next / previous 14 tracks (15-28, ...)
  - bar blink        -> a track playing a clip goes dark for the first 1/4 beat
                        of every bar (also when muted). CLIP_BLINK_STYLE = "green"
                        turns the lit LEDs green instead
  - rings            -> while Live plays: the track's output LEVEL (4x per beat);
                        turning a knob shows its volume for 1.5 s. Stopped:
                        volume. Track colour; red = muted
  - screen (E16)     -> track names

PAGE 2 - CLIPS (4 scenes x 3 tracks, like a small Session View)
  - columns 1-3      -> clips of 3 tracks: push = launch, push a playing clip = stop
  - column 4         -> the 4 scenes: push = launch, push a playing scene = stop it
  - turn knob 15     -> tracks left / right
  - turn knob 16     -> scenes up / down, one at a time
  - rings            -> scene / clip colour (dim), green = playing, yellow = about
                        to start, dark = empty slot. Live shows the red box.
  - screen (E16)     -> title = the 3 track names (3 letters, one block of 4
                        per column); clip names in the grid,
                        scene names in column 4 (position in Live's status bar)

PAGE 3 - TRACK FX (the first rack on the track; one rack per track)
  - knobs 1-12       -> the rack's macros 1-12 (only mapped macros light up)
  - push 1-12        -> recall variation 1-12; glides there over 1 beat while
                        Live plays. HOLD any push 1 s = back to variation 1.
                        Variation 1 also brings volume / sends back to the
                        track's snapshot (stored in the set)
  - knob 13          -> track volume; push = mute / unmute (ring red while muted)
  - knob 14          -> Send A
  - push 14          -> tap = arm the FULL RESET (blinks red); on the next bar
                        every rack's macros and every volume / send (tracks +
                        master) glide back to the snapshot. Tap again to cancel.
                        HOLD 2 s = save a snapshot of EVERYTHING in the set
                        (save the Live set to keep it). A project without a
                        snapshot gets one automatically when it opens
  - knob 15          -> turn = previous / next track (selects it in Live);
                        push = back to the track the page opened on;
                        HOLD 2 s = save a snapshot of this track in the set
  - knob 16          -> free (no up / down here). Send B: strips page, view 3
  - screen (E16)     -> title = track name + variation (e.g. "Bass V3")
  - opens on the track you last worked on from any page (mixer knob or mute,
    clip launched, device tweaked); else the selected clip's / selected track

PAGE 4 - MASTER FX (the first rack on the master track)
  - same as track FX: macros 1-12, variations on pushes 1-12, hold = variation 1
  - knob 13          -> master volume
  - push 14          -> tap = arm / cancel the full reset, hold 2 s = save a
                        snapshot of everything (as on track FX)
  - push 15          -> hold 2 s = save a new master snapshot

PAGE 5 - SCENES (15 scenes at a time)
  - push 1-15        -> launch that scene (follows Live's launch quantization)
  - push 16 (tap)    -> stop all clips
  - turn knob 16     -> scroll to the next / previous 15 scenes
  - rings            -> scene colour (dim; bright = selected), green = all of
                        the scene's clips playing, yellow = about to start
  - screen (E16)     -> scene names

PAGE 6 - DEVICE (blue hand)
  - knobs 1-14       -> 14 parameters of the selected device (on a rack: macros)
  - push 7 / 8       -> stop all clips / launch the selected scene
  - push 9 / 10      -> previous / next track
  - push 11 / 12     -> previous / next scene
  - turn knob 15     -> previous / next device on the selected track
  - turn knob 16     -> previous / next 14 parameters (bank)
  - rings            -> the parameter's real value, one colour per knob;
                        knobs 15 / 16: where the device / bank sits
  - screen (E16)     -> title = device name + bank, labels = parameter names

PAGE 7 - STRIPS (4 tracks side by side, one per column)
  - rows 1-3         -> 3 controls of each track. View 1 = macros 1-3 of its
                        first rack, view 2 = macros 4-6, view 3 = Sends A-C
  - push rows 1-3    -> that control back to its snapshot value (glides)
  - turn knob 15     -> tracks left / right in groups of 4 (1-4, 5-8, ...)
  - turn knob 16     -> next / previous view
  - screen (E16)     -> title = the 4 track names over their columns

PAGE 8 - TRACK CLIPS (all the clips of one track, 15 at a time)
  - push 1-15        -> clip slots 1-15 of the track (left to right, top to
                        bottom): push = launch, push a playing clip = stop.
                        An empty slot on an ARMED track records into it; an
                        empty slot with a stop button stops the track
  - push 16 (tap)    -> stop the track
  - turn knob 15     -> previous / next track (also selected in Live), as the
                        track knob on page 2
  - turn knob 16     -> next / previous 15 clips
  - rings            -> clip colour (dim), green = playing, yellow = launched,
                        bright red = recording; empty slots: the square / cross
                        in the track colour (E16 Live v30), RED on an armed
                        track (push records). Muted / soloed marks as on page 2
  - screen (E16)     -> title = track name (+ the slots shown when the track
                        has more than 15, e.g. "Kick 16-30"), labels = clip names
                        (normal label screen, not the framebuffer)
  - opens on the track you last worked on (as track FX does), on the window
    with its playing clip; follows the track selected in Live. Live's red box
    shows the 15 slots

SWITCH PAGES: hold Shift and tap push N for page N in the tablet's order (or tap the page on the tablet).

The link with the controller is its driver's business. The E16: at start-up the script sends one SysEx hello and
the E16 hands over its knobs. From then on its own scenes are out of play: each knob reports a turn as a relative
controller (knob N = CC N) and a push as a note (knob N = note N-1), Shift as note 16, all on the first MIDI channel,
and everything the E16 shows (rings, names, screen) comes from here. That is also why every page of this controller
is defined in this script, not on the E16.

Protocol: OXI's "OXI REMOTE.xlsx" and the receiving side of the E16 Live firmware
(firmware/e16_live_fw/proto.h). Thanks to billwolfhub/OXIe16, the first E16 remote
script, which showed that an E16 in remote mode could drive Live.
"""
import errno
import hashlib
import json
import math
import random
import os
import re
import socket
import time
import zlib
import base64
import struct
import sys
import threading

import Live
# Live's own control-surface framework (ships with Live): the surface, its knob / button elements and two components.
from _Framework.ButtonElement import ButtonElement
from _Framework.ControlSurface import OptimizedControlSurface
from _Framework.DeviceComponent import DeviceComponent
from _Framework.EncoderElement import EncoderElement
from _Framework.InputControlElement import MIDI_CC_TYPE, MIDI_NOTE_TYPE
from _Framework.MixerComponent import MixerComponent

# (15 Dec, generic step 2) The controller is a driver (drivers/): this core knows only an abstract 4x4 controller
# (drivers/base.py: 16 relative knobs, 16 pushes, Shift; ring states in the ring language, labels, capabilities).
# CONTROLLER picks the driver. A reload of this file (a deploy) reloads the driver modules as well.
import importlib
try:  # Live loads this file as part of the script's package ...
    from .drivers import base as _drv_base, e16 as _drv_e16
except ImportError:  # ... the tests load it as a plain module next to the drivers folder
    from drivers import base as _drv_base, e16 as _drv_e16
_drv_base = importlib.reload(_drv_base)
_drv_e16 = importlib.reload(_drv_e16)
CONTROLLER = "e16"  # the controller this script drives: "e16" = OXI E16 (drivers/e16.py); other 4x4 controllers get their own driver
DRIVERS = {"e16": _drv_e16.E16Driver}
DRIVER_FILES = ("base.py", "e16.py")  # watched: a changed driver file restarts the script (see _driver_watch)
ControllerDriver = _drv_base.ControllerDriver
RING_SWAP_MARK, RING_PATTERNS, RING_OVERLAYS = _drv_base.RING_SWAP_MARK, _drv_base.RING_PATTERNS, _drv_base.RING_OVERLAYS
MSG_PREFIX, LOG_PREFIX = _drv_base.MSG_PREFIX, _drv_base.LOG_PREFIX
track_label, slot_playing, slot_triggered = _drv_base.track_label, _drv_base.slot_playing, _drv_base.slot_triggered

# (13 Dec, SeihQN: "clocks") ROLLBACK SWITCH for the clock model.
#   "multi"  = every section and every scene has its own clock (several can run at once). The scene setting "Start" (stored as
#              "legato" 0 / 1 / 2 = Free / Scene clock / Section clock - the old Clock Local / Scene / Section, never rewritten)
#              only says how a launch relates to a clock; it never clears one.
#   "single" = the one-clock model as live before (E16.py 6c32eeba76a8): Clock Local / Scene / Section starts and clears THE clock.
# Change the word and save: Live reloads the script in ~2 s. Nothing stored in the set changes either way.
CLOCK_MODEL = "multi"
CLOCK_READ_PLAYING = False  # (15 Dec, SeihQN: "I don't think we need that line up") a new clock starts at its own first landing; True = read its phrase from the clips already playing (logged)
# (15 Dec, SeihQN: "Countdown means when it starts playing and the clock setting is from where it starts playing")
# ROLLBACK SWITCH for the clock selector. True = one global selector Off / Scene / Section (tablet page bar, GET /clocksel,
#   deck state "clocksel") says FROM WHERE a launch by hand on the Scenes page starts: Off = from the clip's start (never lined
#   up, never moved by the clock check), Scene / Section = in position on its scene's / section's clock. The Sections page,
#   shuffles and pool picks always use the section clock. The per-scene Start tile is gone (stored "legato" values stay in
#   the set, unused) and the Clips page leaves the page order. False = exactly the behaviour before (Start tile, Clips page).
CLOCK_SELECTOR = True
CLOCKSEL_VALUES = ("off", "scene", "section")
CLOCKSEL_DEFAULT = "section"  # = today's scene and section default (Start = Section clock): nothing changes until SeihQN picks
CLOCKSEL_START = {"off": 0, "scene": 1, "section": 2}  # as the old Start values: 0 Free, 1 Scene clock, 2 Section clock
CLOCKSEL_NAMES = {"off": "Off", "scene": "Scene", "section": "Section"}
CLOCKSEL_FILE = "clock_selector.json"  # next to tablet_settings.json; global (not per set), survives reloads and Live restarts
# (15 Dec, next build 2c) ROLLBACK SWITCH for the A / B swap. True = on the Scenes page, hold scene A's knob and push scene B's
#   knob (same section, same song): the two scenes take turns by themselves, each playing for its own Countdown; every turn
#   relaunches the scene (never its Push action); where it comes in follows the clock selector. A push on either scene (any
#   scene push by hand), Stop all and Reset all end it. Tablet: "swap": 1 on both scene tiles; controller: both rings marked.
#   False = exactly the behaviour before (holding a scene knob and pushing another launches the other on its release).
SCENE_SWAP = True
# (15 Dec, SeihQN: "everything goes into Push") ROLLBACK SWITCH for the Push / Clip start merge. True = the Clip start tile is
#   gone; Push (knob 15) has two more options at its end: "One per push" (first push clip 1, each next push the next clip until
#   all play, then a push does nothing) and "Adds, swaps, removes" (as Clip start Random was). Stored "layer" values stay in the
#   set, unused, except: a scene / section whose stored Push is its default (never chosen) and whose stored Clip start is
#   Serial / Random reads as Push One per push / Adds, swaps, removes (read time only; see push_migrate).
#   False = exactly the behaviour before (Clip start tile, Push 7 options).
PUSH_MERGE = True
SWAP_FALLBACK_QUANT = 4  # a Countdown of "0" (or Global while Live's Quantization is None) can't time a turn: 1 bar instead
SWAP_LAND_CHECK = 0.25  # beats after a turn's landing: it must play by then (else the swap ends: something else took over)
# (15 Dec, next build 2b) ROLLBACK SWITCH for the clock marks: clip tiles get "ck" (follows a clock) and "fw" (waiting: where in
#   its loop it comes in), the map's tracks "ck"; a playing clip's "f" is its place in the loop also before the loop region
#   (a start marker before the loop start). False = exactly the tiles before.
CLOCK_MARKS = True
# (15 Dec, next build 1) ROLLBACK SWITCH for the controller ring language on Scenes, Sections and Clips (the Mixer page is untouched):
#   dark = empty slot without stop button, 2 + 2 faint LEDs left / right in the track colour = empty slot with a stop button,
#   trim ring dimmed = clip stopped, blinking = waiting, trim ring alternating with full green (green on the beat) = playing,
#   full red = muted, full blue = soloed (a turn shows the trim ring for a moment). False = exactly the rings before.
RING_LANGUAGE = True


NUM_KNOBS = 16

PAGE_MIXER = 0
PAGE_CLIPS = 1
PAGE_FX = 2  # track FX: the selected track's rack
PAGE_MASTER = 3  # master FX: the master track's rack
PAGE_SCENES = 4
PAGE_DEVICE = 5  # the blue-hand device page
PAGE_STRIPS = 6  # 4 tracks side by side: macros 1-6 and Sends A-C, 3 at a time
PAGE_TRACK_CLIPS = 7  # all the clips of one track, 15 at a time
PAGE_SECTIONS = 8  # (2 Dec) the Grid collapsed: one row per section (adjacent scenes of one colour), one tile per clip pool
PAGE_FILM = 9  # (7 Dec) the city film (off in the release): knob 1 turn = pick a section, push = play / pause, double push = stop (8 Dec); speed, look
FILM_PAGE = False  # (15 Dec, SeihQN) the Film page + the city link on / off (read when the script loads). False: Film leaves the
                  # page order (Shift + push 1-7; push 8 does nothing), a reload on Film lands on Scenes, /page, /film and
                  # /filmpv refuse it, the city WebSocket (/<code>/city) is refused and nothing is sent to or bound for it;
                  # the tablet state carries "filmpage": 0 (the page bar drops Film). True: as before, no "filmpage" key.
PAGE_NAMES = ("MIXER", "SCENES", "TRACK FX", "MASTER FX", "OVERVIEW", "DEVICE", "STRIPS", "CLIPS", "SECTIONS", "FILM")  # (12 Dec, SeihQN) the
# Grid is called Scenes (the scenes with their clips); the old Scenes page is the Scene overview, reached by a pinch (not in the page bar)
FILM_KNOB_FILM, FILM_KNOB_PAUSE, FILM_KNOB_STOP, FILM_KNOB_SPEED, FILM_KNOB_FOLLOW, FILM_KNOB_LOOK = 0, 1, 2, 3, 4, 5
FILM_CAM = {8: "pan", 9: "tilt", 10: "dolly", 11: "truck", 12: "crane", 13: "zoom", 14: "orbit"}  # (8 Dec) knobs 9-15: the city camera, on top of the film's (drifts back when the hands rest)
FILM_KNOB_FLY = 15  # (8 Dec) knob 16: how fast the camera flies (film paused / stopped: the camera knobs fly it like a drone)
FILM_FLY_SPEEDS = (0.25, 0.5, 1.0, 2.0, 4.0)
FILM_CAM_LABELS = {"pan": "Pan", "tilt": "Tilt", "dolly": "Dolly", "truck": "Truck", "crane": "Crane", "zoom": "Zoom", "orbit": "Orbit"}
FILM_LOOKS = ("Normal", "Warm", "Cool", "B&W", "Sepia", "Invert", "Punch", "Neon")  # (7 Dec) knob 6: the picture's colour look
FILM_SPEEDS = (0.25, 0.5, 1.0, 2.0, 4.0)  # (the old steps: the range ends and the named points)
# (14 Dec, SeihQN) Speed: continuous (a smooth ring) on a log scale, 0.1x..4x (0.1x = the lowest the city view takes as
# it is: music.ts clamps the film speed at 0.1). One click = 1/16 octave (about 4.4 %, 1/64 of the old 1/4..4x range),
# counted from 1x, so 1/4, 1/2, 1, 2, 4x stay exact; push = back to 1x
FILM_SPEED_MIN, FILM_SPEED_MAX = 0.1, 4.0
FILM_SPEED_PER_OCT = 16  # clicks per octave
FILM_SPEED_LO = int(math.ceil(math.log(FILM_SPEED_MIN, 2) * FILM_SPEED_PER_OCT - 1e-9))  # -53: 0.101x (shown 0.1x)
FILM_SPEED_HI = int(round(math.log(FILM_SPEED_MAX, 2) * FILM_SPEED_PER_OCT))  # +32: 4x
FILM_PARTS = ("part 1", "part 2", "part 3", "part 4", "part 5", "part 6", "part 7", "part 8", "part 9", "part 10")
FILM_FILE = "film_settings.json"  # the saved speed (long push on Speed)
RING_FILM = (100, 100, 100)  # the film's rings: neutral (colours are for tracks and scenes)
FILM_PV_S = 2.0  # the city sends its picture only while the tablet asked for it this recently
# Setup page: one knob per setting (knobs 1-8). key, label prefix, title name, min, max, step, default, unit
SETUP_ITEMS = (
    ("track_clicks", "Tr", "Track knob clicks", 1, 8, 1, 3, ""),
    ("scene_clicks", "Sc", "Scene knob clicks", 1, 8, 1, 3, ""),
    ("slide_x", "T", "Track slide", 0, 500, 10, 170, " ms"),
    ("slide_y", "S", "Scene slide", 0, 500, 10, 100, " ms"),
    ("name_speed", "N", "Name speed", 4, 80, 2, 24, " px/s"),
    ("double", "D", "Double push", 200, 800, 25, 400, " ms"),
    ("hold", "H", "Long push", 300, 2000, 100, 800, " ms"),
    ("vol_step", "V", "Volume step", 1, 20, 1, 6, "/1000"),
    ("title_look", "", "Titles", 0, 2, 1, 1, ""),  # E16 Live v26: 0 flat, 1 round disc, 2 round on the left
    ("ring_turn", "R", "Ring turn", 0, 15, 1, 0, ""),  # E16 Live v30: turns the square / cross on the rings
    ("empty_light", "L", "Empty slot light", 5, 100, 5, 30, "%"),  # brightness of the square / cross
)
TITLE_LOOKS = ("Flat", "Disc", "Left")
# Analog page: 4 views (knob 16), knobs 1-14. Each entry: (label, parameter, on/off parameter the push toggles).
# A push on a knob without an on/off parameter puts the parameter back to its default.
# "LFO1 Rate" / "LFO2 Rate" = Speed, or SncRate while that LFO is synced.
# Phone page: a small web server in this script, polled every tick (never blocks Live).
# Open http://<this Mac>:PHONE_PORT/<code> in Safari on a phone on the same Wi-Fi; the code
# (shown in Live's status bar and Log.txt) keeps others on the network out.
PHONE_ENABLED = True
PHONE_PORT = 8016
PHONE_SALT = "e16-phone-7f3a91"
WS_STATE_S = 0.04  # WebSocket: Live's state is checked this often and pushed to the tablet when it changed
WS_STATE_SLOW_MS = 15.0  # (8 Dec) a build that took longer: the next one waits 1.5x that long (max WS_STATE_MAX_S), so a heavy page
WS_STATE_MAX_S = 0.2     # never builds back to back and eats Live's main thread
PROFILE_DECK_S = 20.0    # (8 Dec) measuring: every 20 s one tablet build is profiled; if it took 20 ms or more, its top costs go to the log
WS_BEAT_S = 0.1  # ... and the beat position while Live plays
WS_MAX_CLIENTS = 3
# (5 Dec) City view (an external visual page, off in the release): its own light WebSocket at /<code>/city,
# apart from the tablet's. Sent: song position, tempo, metre, playing, master level, Freeze amount, and
# counters for scene launches and full resets (the view times its moves on them).
CITY_ENABLED = False  # (release) the city link is off
MO_STEP_S = 0.03  # (6 Dec) motion loops: how often a loop sets its knob (and a take checks its end)
MO_BARS = (1, 2, 4, 8)  # a take's length, rounded up to one of these
MO_IDLE_BEATS = 1.0  # a take ends on the bar line after the knobs have rested this long
CITY_SEND_S = 0.1  # how often the city view gets the position (it runs the beat on between messages) - (8 Dec) was 0.03;
# knob turns, pushes, scene launches and resets still go out on the next tick
CITY_MAX_CLIENTS = 2
SYNC_CLOCK_SHARE = 0.6  # (9 Dec) this share (or more) of a clock's clips the same whole beats off: the clock moves, not the clips
CITY_QUIET_S = 5.0
PHONE_IDLE_S = 2.0  # (8 Dec) a connection that sent nothing (a browser's spare one) is closed after this  # (8 Dec) a city tab that sent nothing this long may be replaced by a new one
CITY_JUMP = 0.1  # a mapped parameter moving more than this (share of its range) at once is a jump, not a turn
                   # (26 Nov: off while testing an audio stutter on clip start / stop)
PHONE_MAX_CLIENTS = 16  # (8 Dec) was 8: idle browser connections could fill it, the tablet's taps then waited seconds
PHONE_LINK_S = 30  # how long the link stays in the status bar (setup page: push 14 shows it again)
POS_PAGES = (PAGE_SECTIONS, PAGE_CLIPS, PAGE_TRACK_CLIPS)  # (13 Dec, SeihQN) the pages sharing the square's place (Sections, Scenes, Clips)
CLIP_PAGES = (PAGE_CLIPS, PAGE_SECTIONS)  # the grid clips page (framebuffer, mixer rows); (2 Dec) Sections = the same page, collapsed
SECDATA_KEY = "e16dj-sections"  # (2 Dec) the sections' launch settings, in the set (per section: its first scene's name and colour)

NAV_LR_KNOB = 14  # knob 15: left / right on every page (tracks, devices)
NAV_UD_KNOB = 15  # knob 16: up / down on every page (scenes, slots, banks, views)
MIXER_FOLLOWS_FRAME = True  # the mixer's 16 tracks start at the first track of the clip frame (tablet map)

# Strips page
STRIP_TRACKS = 4  # one track per column
STRIP_ROWS = 4  # all 4 rows scroll through the list below (tablet: two fingers up / down)
STRIP_MACROS = 6  # macros 1-6 of the track's first rack...
# ...followed by one row per send (as many as the set has return tracks), then Vol, Mute, Solo, Play
SEND_LETTERS = "ABCDEFGHIJKL"
STRIP_HEAD = ("sync", "solo", "mute", "play")  # (3 Dec) Sync (Phrase / Free) before Solo  # (3 Dec) the Reset row is gone (the corner + group row do it, one shared timing)
STRIP_HEAD_WAS = ("rs", "solo", "mute", "play")  # (1 Dec) "rs" = the Reset row (one red reset tile per track), then  # the last scrolling rows: Solo, Mute, Play (27 Nov); before them the sends, then macros 1-6
STRIP_SCROLL = 3  # knob rows 1-3 scroll; row 4 (knobs 13-16) is always Volume (27 Nov)
GRAVITY_STEP = 0.02  # Strips group row: one click of GRAVITY (50 clicks from the middle to either end)


class _StripGroup(object):
    """Strips: the group column left of track 1 (scroll left to reach it): its tiles act on every track."""
    name = ""
    color = None
    mute = False
    solo = False


STRIP_GROUP = _StripGroup()
STRIP_START_VIEW = 0  # opens on Play / Volume / Mute / Solo
STRIP_TRACK_KNOB = NAV_LR_KNOB  # knob 15: turn = tracks left / right, a group of 4 at a time
STRIP_VIEW_KNOB = 15  # knob 16: turn = next / previous view
STRIP_TITLE_COLUMNS = (0, 4, 8, 12)  # where each track name starts in the title
STRIP_SEND_COLORS = ((0, 0, 127), (80, 0, 127), (127, 60, 0))  # Send A blue, B purple, C orange

# FX pages (track FX and master FX)
FX_MACROS = 12  # macros 1-12 on knobs 1-12; pushes 1-12 recall variations 1-12
FX_TRACK_KNOB = NAV_LR_KNOB  # knob 15: turn = previous / next track, push = back to where you started
FX_VOLUME_KNOB = 12  # knob 13: track (or master) volume; push = mute
FX_SEND_A_KNOB = 13  # knob 14: Send A
FX_SEND_B_KNOB = 14  # knob 15: Send B (Shift + knob 15 = tracks)
FX_SEND_C_KNOB = 15  # knob 16: Send C
RESTORE_MIX_ON_VARIATION_1 = True  # variation 1 also restores volume / sends to their baseline
# Grid / Clips: Shift + turn knob 1 = what every clip knob controls on its clip's track (the Strips functions)
KNOB_MODES = (("Trim", None), ("Play", ("p", 0)),  # (11 Dec, SeihQN) the clip's own play mode, right after Trim: when it is heard (always on the clock)
              ("Filter", ("m", 1)), ("Drive", ("m", 2)), ("Roll", ("m", 3)), ("Crush", ("m", 4)),
              ("Pump", ("m", 5)), ("Wash", ("m", 6)), ("Send A", ("s", 0)), ("Volume", ("v", 0)))
# (11 Dec, SeihQN) clip play modes: the clip stays on the clock; only WHEN it is heard changes. Kept per clip by the script
# (track data, by slot + clip name) - the clip itself is never edited.
PLAY_KEY = "e16dj-play"
PLAY_MODES = ("Loop", "Once", "Passes", "Part")
PLAY_CHANCE_DEFAULT = 50  # Passes: how likely a pass plays; Part: how much of a pass is heard
PLAY_BEAT_QUANT = 7  # Live's 1-beat launch quantization: Part's in / out points, passes' starts and stops land on a beat
KNOB_MODE_KNOB = 0  # knob 1
CORNER_MODES = (("row", "g_row", "Gravity"), ("col", "g_col", "All FX"), ("all", "g_all", "Reset all"))  # (3 Dec) the Strips corner: double tap on the tablet = next mode
CORNER_TOKENS = ("g_row", "g_col", "g_all")
SCENECFG_KEY = "e16dj-scenecfg"  # saved scene launch settings (a long push), in the set
# (29 Nov) Scene launch settings. Grid: push + turn right on a scene knob, then let go = its settings on all 16 knobs
# (the "balloon"; push + turn on knob 16 closes it). The scene tile itself: push = fire, double push = stop, turn = Timing.
SCENE_CFG_KEYS = ("quant", "legato", "again", "others", "fx", "fxt", "layer", "fxl", "shuf", "chance", "evolve", "drift",
                  "tchance", "dchance", "depth", "unsync", "uchance")  # (5 Dec) Unsync  # (4 Dec) chances per timing tile + FX depth (continuous)  # (3 Dec) row 3: while it plays
SCENE_CFG_NAMES = {"quant": "Countdown", "legato": "Clock", "again": "Push", "others": "Empty slot",  # (4 Dec) was "Empty"  # (30 Nov) Countdown = when every launch lands; Next = what a push does while it plays
                   "fx": "FX", "fxt": "FX timing", "layer": "Clip start", "fxl": "FX glide",
                   "shuf": "Clip shuffle", "chance": "Clip chance", "evolve": "Track shuffle", "drift": "FX drift",  # (4 Dec) renamed
                   "tchance": "Track chance", "dchance": "FX chance", "depth": "FX depth", "unsync": "Unsync", "uchance": "Unsync chance"}  # (3 Dec) variations while a section / scene plays  # (30 Nov) parallel = all clips at once, serial = each push the next clip
AUTO_TIMES = ("Off", "8 bars", "4 bars", "2 bars", "1 bar", "1/2 bar", "1 beat", "Random")  # (5 Dec) large -> small: turn right = more movement, the dice at the far end  # (4 Dec) how often (16 removed for now)
CONT_MAX = {"chance": 100, "tchance": 100, "dchance": 100, "depth": 40, "unsync": 250, "uchance": 100}  # (5 Dec) Unsync in ms  # (4 Dec) continuous settings (0..max)
RSCOPE_KEY = "e16dj-rscope"  # (4 Dec) Reset all's scope, kept in the set: 0 = Start, 1 = While playing (default), 2 = Both (everything)
RSCOPE_NAMES = ("Start", "While playing", "While playing + Main FX", "Both", "All", "While playing + Main FX + Mute/Solo")  # (8 Dec) 5: + every mute and solo back to the set's start  # (5 Dec) All = every setting + Main FX  # (5 Dec) + Main FX: also Main FX's reset (as on that page)
RSCOPE_KEY2 = "e16dj-rscope2"  # (5 Dec) 4 scopes (the old key had 3: its 2 = Both is now 3)
RSCOPE_KEYS = (("quant", "legato", "others", "layer", "fx", "fxt", "fxl"),
               ("shuf", "chance", "evolve", "tchance", "drift", "dchance", "depth", "unsync", "uchance"),
               ("shuf", "chance", "evolve", "tchance", "drift", "dchance", "depth", "unsync", "uchance"), None, None,
               ("shuf", "chance", "evolve", "tchance", "drift", "dchance", "depth", "unsync", "uchance"))  # None = every setting (Next too)
RSCOPE_MAIN = (2, 4, 5)  # the scopes that also run Main FX's reset
RSCOPE_MUTES = (5,)  # (8 Dec, SeihQN) the scopes that also put every mute and solo back to the set's start
RSCOPE_ORDER = (0, 1, 2, 5, 3, 4)  # (8 Dec) the double push steps through the scopes in this order
MUTE0_KEY = "e16dj-mute0"  # (8 Dec) per track, kept in the set: [muted, soloed] the first time the script saw it
RSCOPE_DEFAULT = 2  # (6 Dec, SeihQN) the script default: While playing + Main FX (was 1 = While playing)
RSCOPE_MOVE_KEY = "e16dj-rscope-mfx"  # (6 Dec) once per set: a stored While playing (the old default) -> While playing + Main FX
CHANCE_OF = {"shuf": "chance", "evolve": "tchance", "drift": "dchance", "unsync": "uchance"}  # (5 Dec) Unsync: push + turn = the share of tracks
UNSYNC_BARS = 8  # (5 Dec) Unsync grows to its amount over this many bars  # (4 Dec) a timing tile's push + turn = its chance
# Timing: (label, Live's clip_trigger_quantization; None = the set's own; negative = bars the script waits, Live stops at 8)
# (2 Dec) "Now" -> "0": the countdown speaks in amounts
SCENE_QUANTS = (("Global", None), ("0", 0), ("1 beat", 7), ("1/2 bar", 5), ("1 bar", 4), ("2 bars", 3),
                ("4 bars", 2), ("8 bars", 1), ("16 bars", -16), ("32 bars", -32))
SCENE_CFG_OPTIONS = {"quant": tuple(q[0] for q in SCENE_QUANTS), "legato": ("Local", "Scene", "Section"),  # (6 Dec, SeihQN) Clock: which clock a new clip lines up to (was Legato Local / On / Phrase)  # (3 Dec) Phrase: the clips join the playing phrase (tracks with Sync = Phrase)  # (30 Nov) Local = each clip's own Legato in Live; On = all the scene's clips
                     "again": ("Restart", "Restart in place", "Next", "Nothing", "Next in section", "Previous", "Random in section"),  # (6 Dec, SeihQN) the two restarts side by side  # a push on a scene that already plays (stop = the double push); section = adjacent scenes of one colour
                     "others": ("Local", "Stop", "Keep"),  # "Empty": tracks without a clip in the scene: their own stop buttons in Live (local) / stop / keep playing
                     "fx": ("Keep", "Saved", "Start"),  # the scene's tracks' effects at a launch: as they are / saved values / starting point
                     "fxt": ("Immediate", "Glide in", "Jump", "Glide out"),  # (1 Dec) Immediate = at the push  # (30 Nov) all tied to the scene's start: glide ending at it / jump at it / glide starting at it
                     "layer": ("Parallel", "Serial", "Random"),  # (2 Dec) Random: each push adds / toggles / removes one clip
                     "fxl": ("1 beat", "1/2 bar", "1 bar", "2 bars", "4 bars"),
                     # (3 Dec) row 3, while it plays: Shuffle = pools swap clips (sections), Chance = per pool, Evolve = one add / swap / remove, FX drift = effects wander, back at each phrase end
                     # (4 Dec) the three timing tiles share one ring; Random picks from the ring's own timings
                     "shuf": AUTO_TIMES, "evolve": AUTO_TIMES, "drift": AUTO_TIMES}  # (30 Nov) how long the effects glide (FX timing Push / Glide)
AGAIN_ONE, AGAIN_MIX = 7, 8  # (15 Dec, PUSH_MERGE) the two Push options that were Clip start Serial / Random (appended: stored indices stay)
if PUSH_MERGE:
    SCENE_CFG_OPTIONS["again"] = SCENE_CFG_OPTIONS["again"] + ("One per push", "Adds, swaps, removes")
if CLOCK_MODEL == "multi":  # (13 Dec) Start = how a launch relates to a clock (stored values unchanged: 0 / 1 / 2)
    SCENE_CFG_NAMES["legato"] = "Start"
    SCENE_CFG_OPTIONS["legato"] = ("Free", "Scene clock", "Section clock")
GLIDE_BEATS = (1.0, 0.5, 1.0, 2.0, 4.0)  # per option: beats, or bars (x the time signature) from 1/2 bar on
GLIDE_IN_BARS = (False, True, True, True, True)  # serial: each push starts the scene's next clip (left to right)
SCENE_CFG_SHORT = {"Off": "Off", "25 %": "25%", "50 %": "50%", "75 %": "75%", "100 %": "100%", "Light": "Lght", "Medium": "Med", "Strong": "Strg", "Phrase": "Phrs", "Global": "Glob", "1 beat": "1bt", "1/2 bar": "1/2", "1 bar": "1bar", "2 bars": "2bar", "4 bars": "4bar",
                   "8 bars": "8bar", "16 bars": "16br", "32 bars": "32br", "Restart": "Rstr", "Saved": "Svd", "Start": "Strt",
                   "Glide": "Gld", "Empty": "Emty", "Local": "Locl", "Nothing": "None",
                   "Next in section": "NxSc", "Immediate": "Imed", "Glide in": "GlIn", "Jump": "Jump", "Glide out": "GlOt", "Parallel": "Para", "Serial": "Ser", "Random": "Rndm", "Previous": "Prev", "Random in section": "Rand", "Restart in place": "RsIn",
                   "One per push": "1Psh", "Adds, swaps, removes": "Mix"}  # 4-letter E16 labels
AGAIN_KEYS = ("restart", "inplace", "next", "nothing", "nextsec", "prev", "random")  # the tablet's symbols
if PUSH_MERGE:
    AGAIN_KEYS = AGAIN_KEYS + ("serial", "mix")  # (15 Dec) the same symbols as Clip start Serial / Random had (rule 5)
RANDOM_MOVES = (("add", 45), ("toggle", 30), ("remove", 25))  # (2 Dec) Clip start Random: what each push does, in % (never the last clip)
SCENE_CLOCK_DEFAULT = 2  # (13 Dec, SeihQN: "make those the script defaults") scenes: Start = Section clock (was 0 = Local / Free since 9 Dec)
SCENE_AGAIN_DEFAULT = 1  # (13 Dec, SeihQN) scenes: Push = Restart in position ("Back on the clock"); sections keep SCENE_CFG_DEFAULT (Restart)
SCENE_ONLY_DEFAULTS = {"legato": SCENE_CLOCK_DEFAULT, "again": SCENE_AGAIN_DEFAULT}  # a scene (Scenes page), not a section
SCENES_LOCAL_KEY = "e16dj-scenes-local"  # (9 Dec) once per set: every scene to Clock Local (old values kept here)
SCENE_CFG_DEFAULT = {"quant": 0, "legato": 2, "again": 0, "others": 0, "fx": 2, "fxt": 0, "layer": 0, "fxl": 2,  # (4 Dec, SeihQN) the tablet's own defaults: Legato Phrase, FX Start, FX timing Immediate, FX glide 1 bar
                     "shuf": 0, "chance": 50, "evolve": 0, "drift": 0, "tchance": 100, "dchance": 100, "depth": 14, "unsync": 0, "uchance": 100}  # (4 Dec) chances in %, depth in % of the range  # fxt 1 = Glide in; (3 Dec) row 3 off, Chance 50 %
AUTO_QUANT = 7  # (3 Dec) automatic changes start with a 1-beat launch ...
AUTO_LEAD = 0.75  # ... fired this many beats before their point, so they land on it (run on the next tick: Live refuses changes inside its song-time callback)
DRIFT_AMOUNT = (0.0, 0.06, 0.14, 0.28)  # FX drift: how far (of the range) from the starting point, per option
SCENE_DATA_V = 7  # (6 Dec) v7: Next got Restart in place second (after Restart); # (5 Dec) v6: timing rings large -> small; (4 Dec) v5: the while-playing settings (auto_upgrade); (1 Dec) v4: FX timing got "Immediate" in front (older values move up one)


def fxt_upgrade(data):
    """Stored scene settings (saved, current, a preset): FX timing to today's options."""
    if not isinstance(data, dict) or "fxt" not in data:
        return data
    data = dict(data)
    v = int(data.get("v", 0) or 0)
    f = int(data["fxt"])
    if v < 3:
        f = FXT_OLD.get(f, 0)
    if v < 4:
        f += 1
    data["fxt"] = f
    return data


def auto_upgrade(data):
    """(4 Dec) Stored settings from before v5: Chance 25-100 % index -> %, Shuffle 16 bars -> 8, Evolve 4-32 bars -> the
    shared ring (16 / 32 -> 8), FX drift Light / Medium / Strong -> every bar + depth 6 / 14 / 28."""
    v = int(data.get("v", 0) or 0) if isinstance(data, dict) else 9
    if not isinstance(data, dict) or v >= 7:
        return data
    data = dict(data)
    if v >= 6:
        return again_reorder(data)
    if v >= 5:
        return again_reorder(auto_reorder(data))
    try:
        if "chance" in data:
            data["chance"] = (25, 50, 75, 100)[max(0, min(3, int(data["chance"])))]
        if "shuf" in data:
            data["shuf"] = {7: 6, 8: 7}.get(int(data["shuf"]), int(data["shuf"]))
        if "evolve" in data:
            data["evolve"] = {0: 0, 1: 5, 2: 6, 3: 6, 4: 6, 5: 7}.get(int(data["evolve"]), 0)
        if "drift" in data:
            d = max(0, min(3, int(data["drift"])))
            data["drift"] = 3 if d else 0
            data["depth"] = (14, 6, 14, 28)[d]
    except Exception:
        pass
    return again_reorder(auto_reorder(data))


def again_reorder(data):
    """(6 Dec) v7: Next = Restart, Restart in place, Next, Nothing, Next in section, Previous, Random in section."""
    if "again" in data:
        try:
            data["again"] = {0: 0, 1: 2, 2: 3, 3: 4, 4: 5, 5: 6, 6: 1}.get(int(data["again"]), 0)
        except Exception:
            pass
    return data


def auto_reorder(data):
    """(5 Dec) v6: the timing rings run large -> small (Off, 8, 4, 2, 1, 1/2, beat, Random): the old places by meaning."""
    for key in ("shuf", "evolve", "drift"):
        if key in data:
            try:
                data[key] = {0: 0, 1: 6, 2: 5, 3: 4, 4: 3, 5: 2, 6: 1, 7: 7}.get(int(data[key]), 0)
            except Exception:
                pass
    return data


FXT_OLD = {0: 2, 1: 0, 2: 1}  # FX timing stored before 30 Nov (Push, Glide, Start) -> (Glide in, Jump, Glide out)
LIVE_DEFAULTS = ("Global", "Local")  # (4 Dec) a default that reads Live's own setting: filled white dot; any other default (the script's choice, Off included): open white ring
SCENE_TRK_OPTIONS = ("Empty", "Stop", "Keep")  # row 3: one track (a group: its tracks) - as the Empty knob / stop / keep
SB_LAYOUT = {0: "quant", 1: "legato", 2: "others", 3: "layer",  # (4 Dec) rows = moments: Start (clips) ...
             4: "fx", 5: "fxt", 6: "fxl", 7: "unsync",  # ... Start (effects); (5 Dec) Unsync joins While playing (its outline grows up into this place)
             8: "shuf", 9: "evolve", 10: "drift", 11: "depth",  # While playing
             12: "preset", 13: "reset", 14: "again", 15: "fire"}  # Settings | Push
if PUSH_MERGE:  # (15 Dec, SeihQN) the settings re-laid (index = knob - 1): row 1 While playing (Clip shuffle, Track shuffle, Unsync),
    # row 2 FX drift + FX depth, then Empty slot; row 3 FX, FX timing, FX glide, Countdown; row 4 unchanged (Preset, Reset all, Push, the scene).
    # Start and Clip start are gone (knob 4 and 7 empty; Start comes back on knob 7 only with CLOCK_SELECTOR = False); a scene
    # has no Clip shuffle (knob 1 empty)
    SB_LAYOUT = {0: "shuf", 1: "evolve", 2: "unsync", 4: "drift", 5: "depth", 6: "legato", 7: "others",  # legato: only with CLOCK_SELECTOR = False (else empty)
                 8: "fx", 9: "fxt", 10: "fxl", 11: "quant",
                 12: "preset", 13: "reset", 14: "again", 15: "fire"}
SB_LAYOUT_OLD = {0: "again", 1: "quant", 2: "fx", 3: "fxt", 4: "others", 5: "legato", 6: "layer",  # (30 Nov) row 1: Push, Timing, Effects, FX timing
             7: "fxl", 8: "shuf", 9: "chance", 10: "evolve", 11: "drift", 12: "preset", 14: "reset", 15: "fire"}  # (3 Dec) row 3: while it plays  # (30 Nov) row 3 (one track per knob) removed for now
SCENECUR_KEY = "e16dj-scenecur"  # (30 Nov) a scene's current settings (they stay until changed or reset, like any knob)
CLOCK_KEY = "e16dj-clock"  # (6 Dec, SeihQN) every scene moved to Clock = Section once (old values kept here)
LEGATO_LOCAL_KEY = "e16dj-legatolocal"  # (5 Dec, SeihQN) every scene set to Legato Local once; Local is the default since
PRESET_KEY = "e16dj-scenepresets"  # 8 launch presets, shared by the set's scenes
SB_PRESET = 12  # knob 13: the presets (list, like the variation selector)
PRESET_SLOTS = 8
PRESET_START = [dict(SCENE_CFG_DEFAULT), {"layer": 1, "quant": 2}, {"quant": 1, "others": 1}, {"legato": 2, "others": 2},
                {"layer": 1, "quant": 4}, None, None, None]  # Default, Serial beat, Drop now, Smooth switch, Build, 3 free
START_KEYS = ("quant", "legato", "others", "layer", "fx", "fxt", "fxl")  # (10 Dec) the Start group: they act at a launch
IN_EFFECT_MARK = ((127, 127, 127), (0, 0, 0))  # (10 Dec) controller: the waiting choice's LED, on / off half of the beat
SB_ROW3 = False  # per-track choices: kept in the set, not used while row 3 is gone (rule 3: nothing hidden)
SB_TRK0, SB_RESET, SB_FIRE = 8, 13, 15  # (4 Dec) Reset all moved to knob 14
SB_PAGES = (PAGE_SCENES,) + CLIP_PAGES  # (30 Nov) the launch settings open from the Grid and the Scenes page
SNAPSHOT_KEY = "e16dj-snapshot"  # the saved defaults (a long push / save), per track in the Live set
START_KEY = "e16dj-start"  # the set's starting point (white tick): noted once, never moved by a save
MASTER_RESET_PUSH = 15  # push 16 on the master FX page (knob 16 has nothing else there)
MFX_KEY = "e16dj-mainspeedpitch"  # (1 Dec) Main FX Speed / Pitch: start and saved values, in the set
FREEZE_KNOB = 0  # (5 Dec) knob 1 of the Freeze view (Main FX swiped up); was knob 9 of the Main FX view. # (5 Dec) Main FX knob 9: Freeze - the playing tracks send into the Pro-R 2 return, at 100 % Freeze on and the tracks muted
FREEZE_KEY = "e16dj-freeze"  # its saved target (double push), in the set
FREEZE_CD = "frz"  # its Countdown (push + turn), kept with the reset countdowns
FREEZE_DEVICES = ("pro-r", "pror")  # looked for on the return tracks
FREEZE_TARGET_DEFAULT = 1.0  # double push goes to 100 % until a long push saves another target
FREEZE_DRY_GONE = 0.9  # (5 Dec) the old Freeze return: the dry is gone here
FREEZE_WET_FULL = 0.6  # (5 Dec) the old Freeze return: the sends are full by here
FREEZE_CATCH = 0.5  # (6 Dec, SeihQN) Freeze rack: the reverb is full here and Pro-R's Freeze catches it (on the next beat);
FREEZE_SEND_TOP = 1.0  # (6 Dec, SeihQN) 0-50 %: the playing tracks' send to the Pro-R return rises to here (1.0 = 0 dB) - the wash
FREEZE_RELEASE = 0.45  # above, the mix fades out under the frozen sound; back below 45 % the Freeze lets go (no re-catch on a wobble)
FREEZE_PEAK = 0.99  # the build-up mixes the reverb in to here; the last step (100 %) is the Freeze itself
FREEZE_WET_LEVEL = 0.85  # (5 Dec) the Wet chain at full = 0 dB
FREEZE_STEP = 0.02  # (5 Dec) 2 % per click: about 50 clicks to 100 %  # 1 % per knob step
MFX_MACRO_PAGE = 11  # (5 Dec) rows 1-3: macros 1-11 (knob 12 = Variation). # (5 Dec) Main FX: the rack macros 8 at a time on rows 1-2; a sideways swipe on the tablet pages
MFX_SPEED, MFX_PITCH = 13, 14  # Main FX knob 14 = Speed (Live's tempo), knob 15 = Pitch (a pitch device on the Main track)
# (11 Dec, SeihQN) the Main row: on the launch pages the bottom row (knobs 13-16) is the Main track's controls, the same tiles
# and the same handlers as on Main FX (not copies). Knob 13 = Main Volume, always; knobs 14-16 = a set, chosen with a sideways
# swipe on the tablet's bottom row: Time = Speed, Pitch, Reset (as Main FX row 4); Shape = Filter, Space (Wash), Freeze.
MAIN_ROW = True
MROW_FIRST = 12  # knob 13
MROW_SETS = (("Shape", ("filter", "space", "roll", "freeze")), ("Time", ("vol", "speed", "pitch", "reset")))  # (12 Dec, SeihQN) all four knobs
# belong to a set (Main Volume is rarely ridden, and a wrong touch on it is heard most); Shape first: what the drawer opens on
MROW_MACROS = ("filter", "space", "roll")  # Shape: Main FX rack macros, found by name
MROW_IDENT = ("vol", "speed", "pitch", "reset")  # the same knob as on Main FX: handled there, with the page set to Main FX
MROW_MACRO_NAMES = {"filter": ("filter",), "space": ("wash", "space"), "roll": ("roll",)}  # Shape: the Main FX rack's macros, by name
MROW_KEY = "e16dj-mrow"  # the chosen set, kept in the set
MROW_BIND_S = 1.0
MAIN_VOL_MAX = 0.85  # (11 Dec, SeihQN) Main Volume from the controller (Main FX knob 13 and the Main row): never above 0 dB by a turn
MAIN_VOL_STEP = 0.004  # per click (Live's relative steps: faster turns send bigger ones)  # the Main rack read again at most once a second (rings and tiles ask often)
PITCH_DEVICES = ("soundshifter", "aunewpitch", "newtimepitch", "aupitch", "shifter")  # looked for on the Main track, in this order
PITCH_RANGE = 12  # semitones each way
PITCH_MAP_SAMPLES = 240  # (1 Dec) points read from the pitch device's display text
SPEED_STEP = 0.1  # BPM per knob step (faster turns send bigger steps)
RESET_CD_KEY = "e16dj-resetcd"  # (1 Dec) FX pages push 16: when the reset lands (turn knob 16), per page, in the set
RESET_CD = (("Global", 0, False), ("0", 0, False), ("1 beat", 1.0, False), ("1/2 bar", 0.5, True), ("1 bar", 1.0, True),
            ("2 bars", 2.0, True), ("4 bars", 4.0, True), ("8 bars", 8.0, True))  # Global = Live's global Quantization (1 Dec)
RESET_FXT = ("Immediate", "Glide in", "Jump")  # (1 Dec) push + turn on a reset tile: how it lands; (3 Dec) Glide out removed, Glide in = default (as scenes)
RESET_FXT_DEFAULT = 1
RESET_FXT_PATH = 3  # (1 Dec) FX timing on push + turn: x the scroll steps per option (3 options: a longer path)
SYNC_KEY = "e16dj-sync"  # (3 Dec) per track, in the set: 1 = Free (its clips start from the top), else Phrase
FIRED_MARK_S = 40.0  # (6 Dec) a clip the script launched counts as the script's for this long (a launch can wait for its bar)
PHRASE_ALIGN_AFTER_S = 0.06  # Phrase Legato: how long after the start the clips are moved into the phrase
SYNC_NET_MIN = 0.5  # (8 Dec) the sync check's safety net only moves a clip that is at least this far off (beats): real
# offsets (a launch, a swap, a missed jump) are whole beats; fractions are Live reading positions late when it is busy
PHRASE_TOLERANCE = 0.06  # beats: closer than this to the phrase = left alone
SCENE_FX_MAIN = True  # (2 Dec) FX on a scene / section launch also covers the Main track's effects (its rack and Pitch; not Speed)
SCENE_DEBUG = True  # (1 Dec, temporary) log what a scene launch's FX reset moves
PITCH_STEP = 0.1  # (1 Dec) semitones per knob step: continuous (10 cents), faster turns send bigger steps
MASTER_VAR_PUSH = 14  # push 15 on master FX: each push picks the next variation, it starts after the last release
FX_VARIATION_NAMES = ("Clean", "Warm", "Breakdown", "Build", "Roll", "Lo-fi", "Pump", "Exit")  # a "DJ FX" rack's variations (Live gives scripts no names)
FX_VARIATION_VALUES = ((64, 0, 0, 0, 0, 0), (58, 35, 0, 0, 0, 0), (30, 0, 0, 0, 0, 45), (85, 25, 0, 0, 60, 0),
                       (80, 0, 90, 0, 0, 0), (50, 25, 0, 70, 0, 0), (64, 0, 0, 0, 80, 0), (100, 0, 0, 0, 0, 75))  # what was stored in a "DJ FX" rack (macros 1-6, 0-127)
FX_VAR_PREVIEW_S = 3.0  # after picking a variation: the macro tiles show where each macro will go, this long
FX_VAR_KNOB = 11  # Track FX knob 12: the variation selector (when the rack has variations): turn = pick, push = activate
MASTER_VAR_WAIT_MS = 700  # no new push for this long after a release: the picked variation is recalled
RESET_QUANTIZE = "bar"  # the full reset fires on the next "bar", next "beat", or "now"
RING_RESET = (127, 0, 0)  # push 15 blinks red while the reset is armed
VARIATION_GLIDE_BEATS = 1  # variations glide over this many beats while Live plays (0 = jump)

# Clips page: a 4 x 4 grid. Columns 1-3 = 3 tracks, column 4 = scenes (as in Live).
CLIP_SCENE_COLUMN = 3
CLIP_TRACK_STEP = 1  # page 2: knob 13 moves one track at a time (3 = jump 1-3, 4-6, ...)
CLIPS_TITLE_LETTERS = 3  # letters per track name in the clips title (3 = with a gap; 4 = no gap)
# The E16 font's zero-width blank (char 146). Used as an invisible end mark in titles.
INVISIBLE = "\x92"
TITLE_CHARS = 15  # the E16 shows 15 title characters in remote mode (measured)
CLIPS_TITLE_COLUMNS = (0, 4, 8)  # where each track name starts in the title (0-based), over columns 1-3
                                 # (measured from photos: the label grid is wider than the title)
CLIPS_TITLE_FILL = "_"  # fills the gaps: as wide as a letter (a space is narrower, which made
                        # the centred line shorter and pushed the names right); blends into
                        # the line under the title. " " = spaces + the end mark below
CLIPS_TITLE_END = "_"  # character 15: keeps the line full width (the E16 trims blanks)
CLIP_ROWS = 4  # knob rows on the clip pages
GLIDE_STEP_MS = 20  # a glide (reset, variation) moves this often with Live's timer (the tick: ~100 ms)
LV_LEAD_MS = 400  # a queued clip's volume: prepared at least this long before it starts (with Live's timer)
LV_DIAG_LINES = 80  # launch-volume timing notes written to Live's log (to tune the look-ahead)
FX_RACK_NAME = "SeihQN FX Rack"  # the shared effect rack on every track (Strips: macros 1-6); new racks get this name
FX_RACK_OLD_NAMES = ("DJ FX",)  # only for the rename job (these get FX_RACK_NAME); not recognised otherwise
FX_RACK_OLD_PREFIX = None  # only for the rename job: racks whose name starts with this get the SeihQN FX name (none in this version)
# DJ FX helper: which devices in the rack belong to which macro (device name contains one of
# these, case ignored). A device is switched on while its macro is above 0 (Filter: away from
# the middle) and off at 0, so an unused effect costs no CPU.
FX_HELPER_DEVICES = {1: ("filterfreak", "auto filter"), 2: ("decapitator", "saturator"), 3: ("beat repeat",),
                     4: ("trash", "redux"), 5: ("tremolator", "auto pan"), 6: ("crystallizer", "echo")}
FX_LP_MACRO, FX_HP_MACRO = 7, 8  # Filter split: macro 1 left of the middle drives macro 7 (low-pass), right drives macro 8 (high-pass)
FX_HELPER_SCAN_S = 2.0
DEVDEF_KEY = "e16dj-devdef"  # per track: saved defaults of Device page parameters [device key, parameter number, value]
TRIM_NAME = "E16 Trim"  # the Utility at the end of each track that carries the clip trims
TRIM_RANGE_DB = 12.0  # a clip trim goes from -12 to +12 dB
TRIM_STEP_DB = 0.1  # the finest step per knob click (the volume step setting decides, see _lv_turn)
LV_EARLY_MS = 35  # ... and set this many ms before the start (Live's timer can fire a little late)
STOP_SHOW_S = 8.0  # a Stop (all) push: the tablet tile blinks at most this long while clips still play
CLIP_SEND_NAMES = "ABCDEFGHIJKL"  # send names in messages (A = the first return)
CLIP_TRACKS = 3  # tracks shown
CLIP_SCENE_KNOB = 15  # knob 16 (bottom right, in the scene column): turn = scenes up / down
CLIP_TRACK_KNOB = 14  # knob 15 (bottom row, third): turn = tracks left / right (was knob 13)

# Track clips page (page 8): one track's clip slots on pushes 1-15
TC_COLS = 4  # Clips page (page 8): 4 tracks side by side, as the E16's columns
TC_SLOTS = 16  # every knob is a clip: column = track, row = its 1st / 2nd / 3rd / 4th clip (only slots with a clip, from the top)
TC_TRACK_KNOB = NAV_LR_KNOB  # knob 15: turn = previous / next track (same knob as on page 2)
TC_SCROLL_KNOB = NAV_UD_KNOB  # knob 16: turn = next / previous 15 clips
RING_RECORDING = (127, 0, 0)  # a clip being recorded

# Scenes page
SCENES_PER_PAGE = 15  # pushes 1-15; push 16 is stop all / page key
SCROLL_KNOB = 15  # knob 16 scrolls the scene window
SCROLL_STEPS = 3  # encoder clicks per scroll, so one small turn = one window

MIXOV_PAGES = (PAGE_MIXER, PAGE_MASTER)  # (4 Dec) the panel beside the section settings: Mixer or Main FX (a swipe)
PAGE_KEY = 15  # push 16 (bottom right): hold it and tap push N to jump to page N

# Device page push functions (0-based push index).
DEVICE_PARAMS = 16  # device page: parameters per bank
DEVICE_KNOB = NAV_LR_KNOB  # knob 15: previous / next device
BANK_KNOB = NAV_UD_KNOB  # knob 16: previous / next bank of 14
MIXER_TRACKS = 16  # mixer page: tracks per page

LABEL_CHARS = 4  # characters per knob name on the label screen

# Colours below are (red, green, blue) triples on the E16's 7-bit scale (0 = dark, 127 = full).
# Device page: one colour per knob, in four rows of four (change to taste).
DEVICE_COLORS = (
    (127, 20, 20), (127, 70, 0), (127, 120, 0), (60, 127, 0),       # knobs 1-4
    (0, 127, 40), (0, 127, 110), (0, 90, 127), (0, 30, 127),        # knobs 5-8
    (60, 0, 127), (110, 0, 127), (127, 0, 90), (127, 0, 40),        # knobs 9-12
    (127, 60, 60), (127, 110, 60), (60, 127, 110), (90, 90, 127),   # knobs 13-16
)
MIXER_TRACK_COLORS = True  # mixer rings use each track's Ableton colour (False = plain green)
MIXER_METERS = True  # while Live plays, mixer rings show the track's output level (False = volume)
MIXER_SLIP_CLICKS = 2  # (13 Dec, SeihQN) Mixer: a knob turned this many clicks or fewer while pushed still mutes (a slip, not push + turn)
MIXER_SLIP_PRE_S = 0.15  # ... and a turn of that size just before the push registered (the finger rolling the knob as it pushes) is undone
METER_UPDATES_PER_BEAT = 8  # level updates per beat (8 = every 1/32 note, 4 = every 1/16)
METER_STEPS = 32  # level is rounded to this many ring steps (fewer messages to the E16)
METER_PEAK_HALF_LIFE_BEATS = 16  # how fast a track's remembered peak falls back
METER_PEAK_FLOOR = 0.1  # don't blow quiet noise up to full scale
CLIP_BLINK = True  # mixer: a track playing a clip blinks at the start of each bar
CLIP_BLINK_STYLE = "off"  # "off" = the ring goes dark briefly; "green" = the lit LEDs turn green
CLIP_BLINK_LENGTH = 0.25  # how long the green tick lasts, in beats
ONE_LED = 16383 // 14  # minimum lit during the tick (one LED), for silent moments
VOLUME_SHOW_TICKS = 15  # after you turn a knob, show its volume this long (1 tick = 100 ms)
RGB_DARK = (0, 0, 0)  # a ring with nothing lit
MIX_RGB_PLAYING, MIX_RGB_MUTE = (0, 127, 0), (127, 0, 0)  # Mixer: the track plays / is muted
MIX_RGB_SEND_A = (0, 0, 127)  # Mixer: the push is held and the knob works on Send A
RING_SOLO = (0, 60, 127)  # clip pages: track soloed (blue, as in Live)
RING_SEND_B = (80, 0, 127)  # FX pages: Send B
RING_SEND_C = (127, 60, 0)  # FX pages: Send C
RING_MASTER = (110, 110, 110)  # master FX: macro rings
RING_NAV = (90, 90, 90)  # navigation knobs: where you are (track in the set, device, bank)
RING_PLAYING = (0, 127, 0)  # scenes: a clip in this scene is playing
RING_TRIGGERED = (127, 100, 0)  # scenes: launched, waiting for the next bar
RING_STOP = (127, 0, 0)  # scenes: push 16 = stop all clips
SCENE_DIM = 0.3  # brightness of a scene that is not selected or playing

# The link to the E16, in Live ticks (1 tick = 100 ms).
FIRST_DRAW_TICKS = 5    # the first full drawing comes this long after the start (or after the E16 is back)








RING_PATTERN_COLOR = (70, 70, 70)
RING_OWNER_COLOURS = True  # (3 Dec) a ring takes its tablet tile's colour (the owner); states are marks on top, waiting = the ring blinks










CLIP_SAVE_HOLD_TICKS = 8  # Vol / send cell: hold the push this long (0.8 s) = save as the new original; a short push = back to the original
CLIP_EMPTY_PATTERNS = True  # E16 Live v30: rings of empty slots show a square (stop button) or a cross hair
CLIP_SHOW_MUTE = True  # clips of a muted track show red; pushing one unmutes the track
CLIP_VOLUME_SHOW = 1.5
FB_TEST_COMBOS = False  # True: push 16 held + push 9-15 = the E16 screen tests (kept, 28 Nov; off: push 16 is a normal knob)
RING_BATCH = True  # redraw all 16 rings in one message instead of 16 (half the data)


ORIENT_RELOAD = True  # the script may restart itself (a controller orientation change); tests switch this off
LOCAL_FILE = _drv_base.LOCAL_FILE  # (8 Dec) the script's small local settings file: the controller's orientation and beat
                                   # lead (its driver reads them) and the lid's last "on". (15 Dec, generic step 3) now
                                   # controller_local.json, copied once from the old e16_orientation.json (drivers/base.py)
local_read = _drv_base.local_read  # everything in LOCAL_FILE (a dict; empty when it is missing or broken)
STOP_ALL_SHIFT_PUSH = 12  # (8 Dec, SeihQN) Shift + push 13: stop all clips, on every page












# (8 Dec, SeihQN) "Lid closed: keep playing": macOS's `pmset -a disablesleep 1` keeps the Mac awake with the lid shut.
# It needs root: a one-time sudoers rule from SeihQN lets exactly these two commands run without a password (sudo -n).
# A watchdog outside Live switches lid-sleep back on when the script says bye (Live quits; a reload says hello again
# within a second) or stops beating for LID_HANG_S (Live crashed or hangs).
# (9 Dec, SeihQN: "a loud crack") the sound watch: the main output's peaks and Live's CPU load go into the log, so a crack
# can be lined up with what the script did just before it (launches, shuffles, clips put back on the clock)
SOUND_WATCH = True
SOUND_PEAK = 0.92       # main meter (0..1, Live's own scale) at or above this: logged
SOUND_JUMP = 0.35       # or this much louder than the tick before (a sudden burst)
SOUND_CPU = 0.80        # Live's peak CPU load at or above this (80 %): logged (dropouts crack)
SOUND_GAP_S = 1.0       # at most one line a second

LID_CHOICES = ("off", "open", "play")  # off; while Live is open; while Live plays (+ LID_PLAY_GRACE_S after a stop)
LID_DEFAULT = "off"  # (8 Dec, SeihQN) off each time Live starts; only on when he asks (tablet / Shift + push 14); a reload keeps it
LID_SHIFT_PUSH = 13  # Shift + push 14: lid mode off <-> on, on every page
# (11 Dec, SeihQN) the move log: what was played, with Live's bar.beat, into movelog/moves-<date>.txt next to this script; a mark = "I liked that"
MOVELOG = True
MOVELOG_FLUSH_S = 3.0  # written to the file every few seconds (and at once on a mark)
MOVELOG_REST_S = 0.6  # a knob turn becomes one line when the knob rests this long
MARK_SHIFT_PUSH = 14  # Shift + push 15: mark this moment (free on every page; Shift + turn 15 still moves the tracks)
MARK_BUTTON = False  # (15 Dec, SeihQN) Mark on / off. False: Shift + push 15 does nothing, no Mark cell in the Shift overlay,
                    # the tablet's /mark is ignored, no MARK lines; the tablet state then carries "mark": 0 (hides the button
                    # and its setting). True: as before, and the state has no "mark" key (an older tablet page sees no change).
LID_PLAY_GRACE_S = 60.0
LID_HANG_S = 90
LID_HB = "/tmp/seihqn_lid_heartbeat"
LID_ACTIVE = sys.platform == "darwin"  # tests (Linux) never touch pmset
LID_PMSET = "/usr/bin/pmset"
LID_WATCH = """T="$1"; HB="$2"; HANG="$3"
while sleep 3; do
  [ -f "$HB" ] || exit 0
  read -r what tok < "$HB"
  [ "$tok" = "$T" ] || exit 0
  age=$(( $(date +%s) - $(stat -f %m "$HB") ))
  if [ "$what" = bye ]; then [ "$age" -ge 5 ] && break
  elif [ "$age" -ge "$HANG" ]; then break; fi
done
sudo -n /usr/bin/pmset -a disablesleep 0
rm -f "$HB"
"""

TURNED_LOOKAHEAD_MAX = 0.06  # (8 Dec) s: the turned screen's beat is drawn up to this much ahead (half a tick)


































FX_RACK_PREFIXES = ("SeihQN FX",)  # any rack whose name starts with this is the shared effect rack ("SeihQN FX Rack", "SeihQN FX Drums"...)


def is_freeze_rack(device):
    """(6 Dec) The Freeze rack on Main: named "Freeze", or - when the name got lost (re-made, "Audio Effect Rack") -
    a rack with a Dry chain and a chain holding Pro-R (FREEZE_DEVICES) with a Freeze parameter."""
    try:
        if not getattr(device, "can_have_chains", False):
            return False
        if "freeze" in (getattr(device, "name", "") or "").lower():
            return True
        chains = list(device.chains)
        if not any("dry" in (c.name or "").lower() for c in chains):
            return False
        for c in chains:
            for d in c.devices:
                kind = ((d.name or "") + "|" + (getattr(d, "class_display_name", "") or "")).lower().replace(" ", "")
                if any(k in kind for k in FREEZE_DEVICES) and any("freeze" in (q.name or "").lower() for q in d.parameters):
                    return True
    except Exception:
        pass
    return False


def is_fx_rack_name(name):
    """The shared effect rack: a name starting with "SeihQN FX"."""
    return (name or "").strip().startswith(FX_RACK_PREFIXES)


def param_label(name):
    """Squeeze a parameter name into 4 readable characters.

    Short names stay as they are ('Gain'). Longer ones drop spaces and
    lowercase vowels after the first letter, keeping digits, so
    'Frequency' -> 'Frqn', 'Drive' -> 'Drv', 'Macro 3' -> 'Mcr3', 'Dry/Wet' -> 'DryW'.
    """
    name = (name or "").strip()
    if len(name) <= LABEL_CHARS:
        return name
    squeezed = name[0] + "".join(c for c in name[1:] if c not in " aeiou/-_.")
    if len(squeezed) <= LABEL_CHARS:
        return squeezed
    digits = "".join(c for c in name if c.isdigit())
    if digits and len(digits) < LABEL_CHARS:
        # Keep a trailing number visible: 'Filter Freq 2' -> 'Flt2'.
        letters = "".join(c for c in squeezed if not c.isdigit())
        return letters[: LABEL_CHARS - len(digits)] + digits[-(LABEL_CHARS - 1):]
    return squeezed[:LABEL_CHARS]


def device_parameters(device):
    """The device's controllable parameters, skipping 'Device On'.

    On a rack the first ones are the macros, limited to the visible macro count
    when Live reports it (Live 11+ racks can show 1-16 macros).
    """
    if device is None:
        return []
    params = list(device.parameters)[1:]
    if getattr(device, "can_have_chains", False):
        count = getattr(device, "visible_macro_count", None)
        if isinstance(count, int) and count > 0:
            params = params[:count]
    return params


class Notify(object):
    """What Live calls when a property it reports changes: fn(*args), with the arguments fixed here.
    Every registration gets an object of its own, so exactly that one can be handed back to Live to remove it."""

    def __init__(self, fn, *args):
        self.fn = fn
        self.args = args

    def __call__(self):
        if PROFILE_MS:
            started = time.time()
            self.fn(*self.args)
            PROFILE_SLOW.append((time.time() - started, getattr(self.fn, "__name__", "?")))
        else:
            self.fn(*self.args)


class MixSlot(object):
    """What one Mixer knob holds: a track, the fader it turns (the track's volume) and the listeners hung on both."""
    __slots__ = ("track", "gain", "watches")

    def __init__(self, track):
        self.track = track
        self.gain = track.mixer_device.volume
        self.watches = []


PROFILE_MS = 30  # >0: log anything the script does that takes longer than this (ms) - finding an audio stutter (26 Nov; 8 -> 30 on 27 Nov: at 8 nearly every tick was logged)
PUSH_FLASH_S = 0.6  # tablet: after a push the symbol of what it did blinks this long (middle = push, right = double push)
TICK_MEMO = [None]  # (28 Nov) while one tablet state is built: Live reads that can't change meanwhile, read once


def live_key(obj):
    """A key for a Live object that stays the same while it exists: the address of Live's own object
    (what Live's == compares). Python ids don't work: Live hands out a new Python object on every access."""
    return getattr(obj, "_live_ptr", None)  # (None: not cached - an id could be reused by another object)


PROFILE_SLOW = []  # (seconds, what) of listener calls since the last display tick


class PushInput(object):
    """The push of knob position `pos`: Live passes the note's velocity (non-zero = down, 0 = up)."""

    def __init__(self, surface, pos):
        self.surface = surface
        self.pos = pos

    def __call__(self, value):
        started = time.time()
        if value:
            self.surface._city_note_push(self.pos)  # (5 Dec) the city view moves on pushes too
        self.surface._push_event(self.pos, value)
        if PROFILE_MS:
            PROFILE_SLOW.append((time.time() - started, "push %d %s" % (self.pos + 1, "down" if value else "up")))


def live_color_to_ring(color, brightness=1.0):
    """Live colour (0xRRGGBB) -> E16 ring RGB (0-127 each), scaled by brightness."""
    color = color or 0x7F7F7F  # no colour: grey
    channels = ((color >> 16) & 0xFF, (color >> 8) & 0xFF, color & 0xFF)
    return tuple(max(0, min(127, int((c >> 1) * brightness))) for c in channels)






class TurnInput(object):
    """The turns of knob position `pos`, as relative CC values (1-63 = clockwise, 65-127 = counter-clockwise)."""

    def __init__(self, surface, pos):
        self.surface = surface
        self.pos = pos

    def __call__(self, value):
        self.surface._on_encoder_value(self.pos, value)


SONG_PREFIX = "song:"  # (12 Dec, SeihQN) a top-level group or a plain track named "SONG: <title>" (any case) starts a song
SONGS_MEMO_S = 1.0  # songs are looked up at most once a second (and again at once when tracks / scenes change)
# (13 Dec, SeihQN: "when launching a scene while a clip from another song is still playing - stop them by default for now")
# A full scene / section launch from the user (controller push, tablet; Push = Next / Restart too, not Restart in position) stops
# every clip playing or waiting on the OTHER songs' tracks, landing with the launch (the same timing as Empty slot = Stop).
# Not: single clips, the Clips page, group launches, Shuffle / Evolve / Unsync / pool picks. No songs in the set: nothing.
# "stop" / "keep" - a later per-scene "Other songs: Keep / Stop / Fade" setting hooks in at _other_songs_mode.
OTHER_SONGS_DEFAULT = "stop"


class Section(object):
    """(2 Dec) Sections page: a run of adjacent scenes of one colour, seen as one row. Per track its clips are a pool
    of interchangeable clips. clip_slots (aligned with song.tracks, like a scene's) gives per track the pool's clip that
    plays or is about to, else the picked one - so the scene launch settings and firing work on a section unchanged."""

    def __init__(self, owner, first, last, ident=""):
        self.owner = owner
        self.first = first
        self.last = last
        self.ident = ident  # its first scene's name and colour: a renamed / moved section is a new one
        self.number = 0
        self.picks = {}  # track index -> the slot a launch starts
        self.fresh = set()  # track indexes whose new pick waits for its launch (shown even while another pool clip plays)

    def __eq__(self, other):
        return isinstance(other, Section) and (self.first, self.last, self.ident) == (other.first, other.last, other.ident)

    def __ne__(self, other):
        return not self.__eq__(other)

    def __hash__(self):
        return hash(("section", self.first, self.last, self.ident))

    def scenes(self):
        return list(self.owner.song().scenes)[self.first:self.last + 1]

    @property
    def name(self):
        scenes = self.scenes()
        text = (scenes[0].name or "").strip() if scenes else ""
        text = re.sub(r"[\s._#-]*\d+$", "", text).strip()  # "Intro 1" -> "Intro"
        return text or "Section %d" % self.number

    @property
    def color(self):
        scenes = self.scenes()
        return scenes[0].color if scenes else 0

    @property
    def color_index(self):
        scenes = self.scenes()
        return getattr(scenes[0], "color_index", None) if scenes else None

    @property
    def is_triggered(self):
        return any(getattr(scene, "is_triggered", False) for scene in self.scenes())

    def pool(self, i, scenes=None):
        out = []
        for scene in (scenes if scenes is not None else self.scenes()):
            slots = scene.clip_slots
            if i < len(slots) and slots[i].has_clip:
                out.append(slots[i])
        return out

    def slot(self, i, scenes=None):
        scenes = scenes if scenes is not None else self.scenes()
        if not scenes:
            return None
        pool = self.pool(i, scenes)
        if not pool:
            return scenes[0].clip_slots[i]
        pick = self.picks.get(i)
        if pick is None or pick not in pool:
            pick = pool[0]
        if i in self.fresh:
            if slot_playing(pick) or slot_triggered(pick):
                self.fresh.discard(i)
            return pick
        for test in (slot_triggered, slot_playing):
            for s in pool:
                if test(s):
                    self.picks[i] = s  # the clip that plays stays picked after it stops
                    return s
        return pick

    @property
    def clip_slots(self):
        scenes = self.scenes()
        count = len(scenes[0].clip_slots) if scenes else 0
        return [self.slot(i, scenes) for i in range(count)]

    def step(self, i, d):
        """Push + turn on a pool tile: the pool's next / previous clip is picked (it starts with the next push)."""
        pool = self.pool(i)
        if len(pool) < 2:
            return None
        cur = self.slot(i)
        k = pool.index(cur) if cur in pool else 0
        self.picks[i] = pool[(k + d) % len(pool)]
        self.fresh.add(i)
        return self.picks[i]

    def repick(self, how):
        """A repush with Next "in section": every pool with more than one clip picks its next (or a random other) clip."""
        for i in range(len(self.clip_slots)):
            pool = self.pool(i)
            if len(pool) < 2:
                continue
            cur = self.slot(i)
            if how == "random":
                self.picks[i] = random.choice([s for s in pool if s != cur] or pool)
            else:
                self.picks[i] = pool[((pool.index(cur) if cur in pool else -1) + 1) % len(pool)]
            self.fresh.add(i)

    def fire(self, force_legato=False):
        """Like Live's scene launch: the picked clips start, tracks without a clip stop (their stop buttons)."""
        tracks = self.owner._scene_all_tracks()
        scope = self.owner._scene_scope(self)  # (12 Dec) songs: only its own song's tracks
        for i, slot in enumerate(self.clip_slots):
            if i >= len(tracks) or getattr(tracks[i], "is_foldable", False) or slot is None:
                continue
            if scope is not None and i not in scope:
                continue
            if slot.has_clip:
                self.owner._slot_fire(slot, force_legato)
            elif getattr(slot, "has_stop_button", True):
                slot.fire()

    def _key(self):
        return self.ident or "?"

    def get_data(self, key, default=None):
        data = self.owner.song().get_data(SECDATA_KEY, None)
        if not isinstance(data, dict):
            return default
        return dict(data.get(self._key()) or {}).get(key, default)

    def set_data(self, key, value):
        song = self.owner.song()
        data = song.get_data(SECDATA_KEY, None)
        data = dict(data) if isinstance(data, dict) else {}
        entry = dict(data.get(self._key()) or {})
        entry[key] = value
        data[self._key()] = entry
        song.set_data(SECDATA_KEY, data)


def scene_default(scene, key):
    """(9 Dec) A setting's default: a scene (Scenes page) has its own for Start and Push (SCENE_ONLY_DEFAULTS, 13 Dec:
    Section clock + Restart in position); a section and every other setting: SCENE_CFG_DEFAULT."""
    if key in SCENE_ONLY_DEFAULTS and not isinstance(scene, Section):
        return SCENE_ONLY_DEFAULTS[key]
    return SCENE_CFG_DEFAULT[key]


def push_migrate(cfg, scene):
    """(15 Dec, PUSH_MERGE) Read time only, nothing written: settings whose Push ("again") is its kind's default and whose
    old Clip start ("layer") is Serial / Random act as Push One per push / Adds, swaps, removes. Without PUSH_MERGE: a
    Push stored as one of those two (saved under the merge) reads as the old pair (Push default + Clip start Serial / Random).
    Changes cfg in place and returns it."""
    try:
        again, layer = int(cfg.get("again", 0)), int(cfg.get("layer", 0))
    except Exception:
        return cfg
    if PUSH_MERGE:
        if layer in (1, 2) and again == scene_default(scene, "again"):
            cfg["again"] = AGAIN_ONE if layer == 1 else AGAIN_MIX
    elif again in (AGAIN_ONE, AGAIN_MIX):
        cfg["again"] = scene_default(scene, "again")
        cfg["layer"] = 1 if again == AGAIN_ONE else 2
    return cfg


def push_store_form(cfg, scene):
    """(15 Dec, PUSH_MERGE) Settings as they are written: so that push_migrate reads back exactly the same Push, and an
    old pair (Push default + Clip start Serial / Random) stays as it was in the set. Returns a copy."""
    cfg = dict(cfg)
    if not PUSH_MERGE:
        return cfg
    try:
        again, layer = int(cfg.get("again", 0)), int(cfg.get("layer", 0))
    except Exception:
        return cfg
    default = scene_default(scene, "again")
    if (again, layer) in ((AGAIN_ONE, 1), (AGAIN_MIX, 2)):
        cfg["again"] = default  # the old form, untouched
    elif again == default and layer in (1, 2):
        cfg["layer"] = 0  # Push chosen as its default: the old Clip start must not turn it back into One per push / Adds
    return cfg


def push_layer(cfg):
    """(15 Dec) How the clips start on a push: 0 all together, 1 one per push, 2 adds / swaps / removes.
    PUSH_MERGE: from Push; else the old Clip start setting."""
    if PUSH_MERGE:
        again = int(cfg.get("again", 0))
        return 1 if again == AGAIN_ONE else 2 if again == AGAIN_MIX else 0
    return int(cfg.get("layer", 0))


def kind_defaults(scene):
    """(13 Dec, SeihQN) All the defaults of what is being edited: a scene its own (Section clock + Restart in position),
    a section SCENE_CFG_DEFAULT."""
    cfg = dict(SCENE_CFG_DEFAULT)
    for key in SCENE_ONLY_DEFAULTS:
        cfg[key] = scene_default(scene, key)
    return cfg


def preset_is_default(p):
    """(13 Dec) The "Default" preset (named so: nothing differs from SCENE_CFG_DEFAULT) = the defaults of what you edit."""
    return isinstance(p, dict) and all(int(p.get(k, SCENE_CFG_DEFAULT[k])) == SCENE_CFG_DEFAULT[k] for k in SCENE_CFG_KEYS
                                       if not (PUSH_MERGE and k == "layer"))  # (15 Dec) a preset's Clip start is ignored


def preset_builtin(p):
    """(13 Dec, SeihQN) A built-in preset (Serial beat, Drop now, Smooth switch, Build - as PRESET_START has them, whichever
    slot): the settings it sets itself, else None (a user-saved preset, or a free slot)."""
    if not isinstance(p, dict):
        return None
    for b in PRESET_START[1:]:
        if isinstance(b, dict) and all(int(p.get(k, SCENE_CFG_DEFAULT[k])) == int(b.get(k, SCENE_CFG_DEFAULT[k])) for k in SCENE_CFG_KEYS
                                       if not (PUSH_MERGE and k == "layer")):  # (15 Dec) a preset's Clip start is ignored
            return dict(b)
    return None


def preset_for_kind(p, scene):
    """(13 Dec, SeihQN) A preset as it acts on this scene / section: Default = its kind's defaults; a built-in = its kind's
    defaults (Push: a scene Restart in position, a section Restart) + what the built-in sets itself; a user preset as stored."""
    if preset_is_default(p):
        return kind_defaults(scene)
    own = preset_builtin(p)
    if own is not None:
        cfg = kind_defaults(scene)
        cfg.update((k, int(v)) for k, v in own.items() if k in SCENE_CFG_KEYS)
        return cfg
    return p

class SeihQN4x4(OptimizedControlSurface):  # (15 Dec, generic step 3) the control surface (was class E16 in E16.py)
    def __init__(self, c_instance):
        super().__init__(c_instance)
        self._page = PAGE_MIXER  # page 1
        self._scene_offset = 0  # first scene shown on the scenes page
        self._scene_regs = []  # listeners on the shown scenes and their clip slots
        self._scene_redraw_pending = False
        # Each clips page keeps its own window: first scene / first track.
        self._clip_windows = {PAGE_CLIPS: [0, 0], PAGE_SECTIONS: [0, 0]}  # (Sections: its own first row; the tracks are shared)
        self._pos = None  # (13 Dec, SeihQN) the square's one place on Clips / Scenes / Sections: [first track, first scene], see _pos_leave
        self._pos_in = None  # (page, its window as it was entered): a page left unmoved keeps _pos as it was
        self._tc_track = None  # Clips page: the track in its first column
        self._tc_t0 = 0  # Clips page: first track shown (index in the visible tracks)
        self._tc_offset = 0  # Clips page: first clip row shown (0 = each track's first clip)
        self._tc_regs = []
        self._tc_redraw_pending = False
        self._phone_server = None  # listening socket of the phone page
        self._phone_clients = []  # [socket, bytes received, since]
        self._ws_clients = []  # WebSocket tablets: Live pushes changes to them (no polling)
        self._ws_state_at = 0.0
        self._city_clients = []  # (5 Dec) city views (visual background): their own WebSocket, see _city_service
        self._city_at = 0.0
        self._city_ev = {"scene": 0, "sn": -1, "reset": 0}  # counters the city view times its moves on
        self._film = {"n": 0, "a": "", "v": 0, "follow": False}  # (7 Dec) the tablet's Film tab: the last command (n counts them)
        self._film_status = None  # ... and what the city view says it plays (sent back over its WebSocket)
        self._film_status_at = 0.0
        self._city_turns = {}  # knob -> how far it was turned since the last message (share of a full sweep, signed)
        self._city_pushes = {}  # knob -> pushes since the last message
        self._city_bound = {}  # knob -> [parameter, listener, last value]
        self._phone_code = ""
        self._phone_url = ""
        self._phone_link_until = 0.0
        self._phone_link_shown = 0.0
        self._phone_out = b""
        self._phone_screen = None  # pages 2 / 8: the E16 screen's content (see _phone_screen_set)
        self._phone_state = {"title": "", "labels": [""] * NUM_KNOBS, "rings": [None] * NUM_KNOBS}
        self._phone_version = 0  # goes up whenever something shown changes
        self._tc_vol_show = None  # (knob, until): page 8 shows the track volume there
        self._tc_scroll_acc = {TC_TRACK_KNOB: 0, TC_SCROLL_KNOB: 0}
        self._clip_regs = []  # listeners for the clips window
        self._clip_redraw_pending = False
        self._last_scene = None  # the scene launched last: green while any of its clips plays
        self._knob_mode = 0  # Grid / Clips: index in KNOB_MODES (0 = Trim); back to Trim on leaving the page
        self._sb = None  # (29 Nov) the open scene launch settings: {"scene", "t0" (first track of row 3)}, else None
        self._sb_arm = {}  # knob -> push + turn: right = open (or close on knob 16) when let go
        self._sb_last = {}  # knob -> time of its last push (a double push)
        self._sb_rs = None  # the balloon's reset waiting for its grid point
        self._sb_labels_sent = None
        self._scene_waits = {}  # scene -> the beat it starts on (16 / 32 bars: the script waits)
        self._scene_pending = {}  # scene -> current choices that differ from the saved ones {key: value}; kept (in the set) until changed
        self._scene_cfg_acc = {}  # knob -> clicks toward the next step
        self._clip_scroll_acc = {CLIP_SCENE_KNOB: 0, CLIP_TRACK_KNOB: 0}
        self._fx_track = None  # track shown on the track FX page
        self._fx_entry_track = None  # the track the FX page opened on (push 13 goes back)
        self._fx_rack = None
        self._fx_macros = [None] * FX_MACROS
        self._fx_extra = {}
        self._fx_regs = []
        self._fx_scroll_acc = 0
        self._hold_tokens = {}  # push -> token of its running hold timer
        self._save_armed = {}  # push -> True while a long push on it would save (early release then does nothing)
        self._baseline = {}  # track -> [(volume / send param, value)]: "the very first settings"
        self._reset_armed = False
        self._reset_due = None  # song time (beats) the armed reset fires at
        self._reset_scope = None  # the armed reset: one track (track FX) or None (everything)
        self._stop_pending = 0.0  # until: a Stop (all) push waits for Live to stop (the tablet tile blinks)
        self._reset_fired_boundary = None
        self._blink = False
        # (15 Dec, generic step 2) the controller: its driver keeps everything of its own (firmware, screens, orientation)
        self._ctl = DRIVERS[CONTROLLER](self, self._script_folder(), load_settings=type(self).__name__ == "SeihQN4x4")
        self._setup = dict((item[0], item[6]) for item in SETUP_ITEMS)  # setup page values
        self._setup_dirty = False  # changed since the last save on the E16
        self._vol_show = None  # (cell, until): the cell shows the clip volume after turning
        self._last_stop = None  # (push, time) of the last stop: a quick second push restarts
        self._mute_baseline = {}  # track -> muted when the script started (Mute row reset)
        self._solo_baseline = {}  # track -> soloed when the script started (Solo row reset)
        self._last_played = {}  # track number -> the clip slot it played last (Play row)
        self._title_flash = None  # short message in the FX page title
        self._glide = None  # variation glide in progress
        self._extra_glides = []  # single-control glides (strips page pushes)
        self._strip_offset = 0  # first track on the strips page
        self._strip_view = STRIP_START_VIEW
        self._gravity = {}  # Strips group row: GRAVITY per track (session only)
        self._pressed_at = [0.0] * NUM_KNOBS  # when each push went down (Strips: long push)
        self._default_saved = None  # (push, page, until): a default just stored, for the tablet
        self._lv_seen = {}  # track -> playing slot last tick (launch volume). Keyed by the track itself: Live hands out
                            # a new Python wrapper on every access, so id() is not stable (that was the flicker bug)
        self._lv_temp = {}  # track -> [[slot, clip name, value or None]] changed during this session (not saved)
        self._lv_vols = {}  # track -> its volume last tick (clip volume follows the fader while it plays)
        self._lv_pre = {}  # track -> (queued slot, volume): set just before it starts
        self._lv_timers = []  # Live timers in flight (kept alive until they fire)
        self._lv_script_vol = {}  # track -> the volume the script itself set last (not a turn by hand)
        self._lv_fire_regs = []  # launch listeners (one per track)
        self._glide_timer = None  # Live timer stepping a glide
        self._reset_timed = False  # the armed reset: Live's timer fires it on the downbeat
        self._var_pick = None  # master FX push 15: the variation picked, not yet recalled
        self._var_cand = None  # Track FX knob 12: the variation turned to, not yet activated (blinks)
        self._var_ref = None  # [(macro, value)] right after a variation was activated: a hand-made change makes it blink
        self._var_dirty = False
        self._var_vblink = True
        self._var_learned = {}  # (track name, variation) -> macro values seen right after it was activated (this session)
        self._var_goal = None  # an activated variation the macros are still on their way to (their marks stay)
        self._var_preview_until = 0.0
        self._var_token = 0
        self._listing_view = None  # Strips list for the tablet: the real view while other views are built
        self._strip_regs = []
        self._strip_scroll_acc = {}
        self._last_touched = None  # track last worked on from any page (the FX page opens on it)
        self._scroll_acc = 0
        self._beat = -1  # last whole beat seen while Live plays
        self._blink_on = False  # mixer: inside the green tick at the start of a beat
        self._meter_peaks = {}  # knob -> the track's recent peak level (for normalising)
        self._meter_step = -1  # last 1/16 (METER_UPDATES_PER_BEAT) seen while playing
        self._volume_shown = {}  # knob -> token while its ring shows volume after a turn
        self._volume_token = 0
        self._ring_cache = {}  # knob -> last ring state sent (skip identical messages)
        self._mix_slots = {}  # Mixer: knob -> MixSlot (knobs without a track have none)
        self._mixer_offset = 0  # first track on the mixer page (0, 14, 28, ...)
        self._mix_kp = None  # (13 Dec, SeihQN) Mixer per song: (song, part) shown - part > 0 for a song with more than 15 tracks
        self._nav_acc = {}  # mixer / device pages: knob -> clicks counted towards one step
        self._setup_saved = None  # the settings saved on the E16 (tablet Undo)
        self._setup_answer = ("", 0.0)
        self._shift_held = False  # Shift down: knobs 15 / 16 navigate, push N = page N
        self._shift_used = False  # Shift was used with a knob / push: its release doesn't cycle pages
        self._mixer_regs = []  # song-level listeners for the mixer page
        self._device = None  # the device under the blue hand
        self._device_regs = []  # listeners on the device and its parameters
        self._track_regs = []  # selected-device listener on the selected track
        self._bank = 0
        self._bank_params = [None] * NUM_KNOBS
        self._held = [False] * NUM_KNOBS
        self._turned_held = [False] * NUM_KNOBS
        self._combo_used = [False] * NUM_KNOBS
        here = os.path.dirname(os.path.abspath(__file__))
        with self.component_guard():
            self._mixer = MixerComponent(NUM_KNOBS, 0)  # Live 12.4: the surface is set up with a mixer component (the pages don't use it)
            # Live shows its blue hand only for a surface that has a DeviceComponent.
            self._dev_comp = DeviceComponent()
            self.set_device_component(self._dev_comp)
            # (8 Dec) the E16 turned 90 degrees left: each position listens to the E16 knob that now sits there
            self._lid_load(here)  # (8 Dec) lid closed: keep playing
            self._build_controls()
        self._rebuild_queued = False  # a rebuild after a track change is waiting for the next tick
        self._rebuilding = False
        self._watch_song(True)
        self._lv_listen_fired()
        self._ctl.connect()  # the controller is greeted; its reply lands in the driver
        self.schedule_message(FIRST_DRAW_TICKS, self._startup)

    def _build_controls(self):
        """The controller's inputs, per knob position (as the player sees it): the turns and the push, each passed to
        this surface; and the Shift button. The driver makes the Live elements (MIDI channel, numbers, map mode)."""
        self._encoders, self._buttons, self._shift = self._ctl.make_controls(EncoderElement, ButtonElement)
        self._encoders, self._buttons = list(self._encoders), list(self._buttons)
        self._push_inputs, self._turn_inputs = [], {}
        for pos, push in enumerate(self._buttons):
            pushed = PushInput(self, pos)
            push.add_value_listener(pushed)
            self._push_inputs.append(pushed)
        # Every knob's raw turns come here too: unmapped knobs (scroll, settings, the clip pages) are turned by the script.
        for pos, knob in enumerate(self._encoders):
            self._turn_inputs[pos] = TurnInput(self, pos)
            knob.add_value_listener(self._turn_inputs[pos])
        self._shift.add_value_listener(self._on_shift)

    def _drop_controls(self):
        """Undo _build_controls: no more input reaches this surface, and no knob stays mapped to a parameter."""
        inputs = [(self._encoders[pos], fn) for pos, fn in self._turn_inputs.items()]
        inputs += list(zip(self._buttons, self._push_inputs)) + [(self._shift, self._on_shift)]
        for element, fn in inputs:
            try:
                element.remove_value_listener(fn)
            except Exception:
                pass
        for knob in self._encoders:
            knob.release_parameter()

    def _song_watches(self):
        """The song and view properties the surface follows, with their handlers."""
        song = self.song()
        return ((song, "visible_tracks", self._track_list_changed),
                (song, "tracks", self._track_list_changed),
                (song.view, "selected_track", self._live_selected_track_changed),
                (song, "scenes", self._live_scenes_changed),
                (song, "current_song_time", self._live_song_time_changed),
                (song, "is_playing", self._live_playing_changed),
                (song.view, "selected_scene", self._live_selected_scene_changed))

    def _watch_song(self, on):
        for owner, prop, handler in self._song_watches():
            if on:
                getattr(owner, "add_%s_listener" % prop)(handler)
            elif getattr(owner, "%s_has_listener" % prop)(handler):
                getattr(owner, "remove_%s_listener" % prop)(handler)

    # ------------------------------------------------------------------ device link








    def port_settings_changed(self):
        """(8 Dec) Live calls this when its MIDI ports change: the controller was plugged in again (or came back with new
        firmware) and forgot everything; its driver greets it again, and its answer redraws it all (_ctl_answered)."""
        try:
            OptimizedControlSurface.port_settings_changed(self)
        except Exception:
            pass
        self._ctl.ports_changed()

    def handle_sysex(self, midi_bytes):
        """Live passes every SysEx message here: the controller's driver reads its own answers."""
        self._ctl.handle_sysex(midi_bytes)

    # ---------- (15 Dec, generic step 2) what the driver may ask of the core (see drivers/base.py)
    CLIPS_PAGE = PAGE_TRACK_CLIPS  # the Clips page's id (a driver keeps it with its last screen)

    def _now(self):
        return time.time()  # (the tests replace this module's time)

    def _script_folder(self):
        return os.path.dirname(os.path.abspath(__file__))

    def _request_restart(self):
        """The script reloads itself (__init__.py sees a new seihqn4x4.py): e.g. the controller's orientation changed."""
        if ORIENT_RELOAD:
            try:
                os.utime(os.path.abspath(__file__).replace(".pyc", ".py"), None)  # the reloader sees a new seihqn4x4.py
            except Exception as error:
                self.log_message(LOG_PREFIX + "orientation reload: %r" % (error,))

    def _driver_stamps(self):
        folder = os.path.join(self._script_folder(), "drivers")
        out = []
        for name in DRIVER_FILES:
            try:
                st = os.stat(os.path.join(folder, name))
                out.append((name, st.st_mtime, st.st_size))
            except OSError:
                out.append((name, None, None))
        return tuple(out)

    def _driver_watch(self):
        """(15 Dec, generic step 2) __init__.py watches only seihqn4x4.py. A deploy that changes only a driver file (drivers/)
        would not be loaded: when one changed (and stayed the same for a moment) and compiles, seihqn4x4.py's time is touched,
        so the loader reloads the script - and this file reloads the drivers. A driver file with an error is refused
        (logged once), the running script stays."""
        now = time.time()
        w = self.__dict__.get("_drv_watch")
        if w is None:
            self._drv_watch = {"at": now, "stamps": self._driver_stamps(), "seen": None, "bad": None}
            return
        if now - w["at"] < 1.0:
            return
        w["at"] = now
        stamps = self._driver_stamps()
        if stamps == w["stamps"]:
            w["seen"] = None
            return
        if w["seen"] is None or w["seen"][0] != stamps:
            w["seen"] = (stamps, now)  # changed: wait until it stays the same (still being copied otherwise)
            return
        if now - w["seen"][1] < 0.5 or w["bad"] == stamps:
            return
        folder = os.path.join(self._script_folder(), "drivers")
        try:
            for name in DRIVER_FILES:
                with open(os.path.join(folder, name), "rb") as handle:
                    compile(handle.read(), name, "exec")
        except Exception as error:
            w["bad"] = stamps
            self.log_message(LOG_PREFIX + "new driver file not loaded, it has an error (the running script stays): %r" % (error,))
            self.show_message(MSG_PREFIX + "driver NOT reloaded: error in drivers/ (see Log.txt)")
            return
        w["stamps"] = stamps
        self.log_message(LOG_PREFIX + "a driver file changed: the script restarts")
        self._request_restart()

    def _ctl_answered(self, back=False):
        """The controller answered its hello; back (after a miss or a replug): it forgot everything, draw it all again."""
        if back:
            self.schedule_message(FIRST_DRAW_TICKS, self._redraw)

    def _ctl_rings_lost(self, later=False):
        """The controller's rings were cleared: draw them all again (now, or on the next tick)."""
        self._ring_cache = {}
        if later:
            self.schedule_message(1, self._draw_all)
        else:
            self._draw_all()

    def _ctl_settings_loaded(self, values):
        """The settings stored on the controller arrived (after its hello)."""
        for item in SETUP_ITEMS:
            if item[0] in values:
                self._setup[item[0]] = max(item[3], min(item[4], int(values[item[0]])))
        self._setup_dirty = False
        self._setup_saved = dict(self._setup)  # tablet Undo goes back to these
        self.log_message(LOG_PREFIX + "settings saved on the %s %r" % (self._ctl.short_name, sorted(self._setup.items()),))

    def _local_write(self, **changes):
        """(8 Dec) The script's small local settings file (LOCAL_FILE: the controller's orientation, beat lead, the lid's
        last "on"): change some keys, keep the others."""
        folder = self._script_folder()
        data = local_read(folder)
        data.update(changes)
        try:
            with open(_drv_base.local_path(folder), "w") as handle:
                json.dump(data, handle)
            return True
        except Exception as error:
            self.log_message(LOG_PREFIX + "%s not saved: %r" % (LOCAL_FILE, error))
            return False

    def _grid_page(self):
        """A clip-grid page (Scenes / Sections) is showing."""
        return self._page in CLIP_PAGES

    def _clips_page(self):
        """The Clips page (one track's clips) is showing."""
        return self._page == PAGE_TRACK_CLIPS




    def _startup(self):
        self._phone_start()
        self._ctl.note("script loaded")
        self._ctl.flush_log(now=True)  # creates fb_timing.txt at once: shows the log can be written
        self._capture_baselines()
        self._watch_selected_track()
        self._refresh_mixer()
        self._refresh_scenes()
        self._refresh_clips()
        self._follow_selected_device()
        self._keep_restore()

    # (6 Dec) A script reload (a new seihqn4x4.py) used to start on the Mixer page - "the view jumps to the mixer for no reason".
    # The page and the windows are handed over to the new script (kept in Python's builtins: only for this Live run).
    KEEP_NAME = "_e16dj_keep"
    KEEP_MAX_S = 600.0

    def _keep_store(self):
        try:
            import builtins
            builtins.__dict__[self.KEEP_NAME] = {
                "page": self._page, "t": time.time(), "scene_offset": self._scene_offset,
                "windows": dict((k, list(v)) for k, v in self._clip_windows.items()),
                "pos": list(self._pos) if self._pos is not None else None}
        except Exception:
            pass

    def _keep_restore(self):
        try:
            import builtins
            keep = builtins.__dict__.pop(self.KEEP_NAME, None)
        except Exception:
            keep = None
        if not keep or time.time() - keep.get("t", 0.0) > self.KEEP_MAX_S:
            return
        try:
            for k, v in (keep.get("windows") or {}).items():
                if k in self._clip_windows:
                    self._clip_windows[k] = list(v)
            self._scene_offset = int(keep.get("scene_offset", self._scene_offset))
            if keep.get("pos") is not None:
                self._pos = [int(v) for v in keep["pos"]][:2]
            page = keep.get("page")
            if CLOCK_SELECTOR and page == PAGE_TRACK_CLIPS:
                page = PAGE_CLIPS  # (15 Dec, clock selector) the Clips page is out of the order: back on Scenes
            if not FILM_PAGE and page == PAGE_FILM:
                page = PAGE_CLIPS  # (15 Dec) Film off: back on Scenes
            if isinstance(page, int) and 0 <= page < len(PAGE_NAMES) and page != self._page:
                self._switch_page(page)
            else:
                self._refresh_scenes()
                self._refresh_clips()
            self.log_message(LOG_PREFIX + "reload: back on the %s page" % (PAGE_NAMES[self._page],))
        except Exception as error:
            self.log_message(LOG_PREFIX + "reload: page not kept: %r" % (error,))

    # ------------------------------------------------------------------ helpers

    @staticmethod
    def _observe(regs, owner, prop, fn):
        """Have Live call fn when owner's property `prop` changes, and note it in regs (for _forget)."""
        getattr(owner, "add_%s_listener" % prop)(fn)
        regs.append((owner, prop, fn))

    @staticmethod
    def _forget(regs):
        """Remove the listeners noted in regs, oldest first, and empty it. An owner that is gone already is skipped."""
        while regs:
            owner, prop, fn = regs.pop(0)
            try:
                getattr(owner, "remove_%s_listener" % prop)(fn)
            except Exception:
                pass

    def _redraw(self):
        """Rebind the knobs for the current page and redraw rings and labels."""
        if self.__dict__.get("_mrow_real") is not None:
            self._mrow_due = True  # (11 Dec) inside a Main row call: after it, on the real page
            return
        with self.component_guard():
            for index in range(NUM_KNOBS):
                self._bind_knob(index)
            self._ring_cache = {}  # page change: the rings show something else now
            if self._ctl.has("sliding_screen") and self._page in CLIP_PAGES:
                self._draw_labels()  # a sliding screen (E16 Live): the screen first (it slides), the rings after it
                self._draw_all()
            else:
                self._draw_all()
                self._draw_labels()

    def _zoom(self, d, index=-1):
        """(12 Dec, SeihQN) Fingers together on Scenes: the Scene overview, from the first scene shown; fingers apart on a scene in the
        overview: back to Scenes with that scene at the top. The only zoom between pages (1 Dec: no other)."""
        count = len(self.song().scenes)
        if d < 0 and self._page == PAGE_CLIPS:
            self._scene_offset = max(0, min(max(0, self._clip_scene_offset), max(0, count - self._spp())))
            self._switch_page(PAGE_SCENES)
            self._refresh_scenes()
        elif d > 0 and self._page == PAGE_SCENES:
            scene = self._scene_at(index) if index >= 0 else None
            position = list(self.song().scenes).index(scene) if scene is not None else self._scene_offset
            self._clip_scene_offset = position
            self._song_enter_scene(position)  # (12 Dec) songs: that scene's song
            self._pos = [self._clip_windows[PAGE_CLIPS][1], position]  # (13 Dec) the square's place from now on
            self._switch_page(PAGE_CLIPS)
            self._clamp_clip_offsets()
            self._redraw()
        else:
            return
        self.log_message(LOG_PREFIX + "pinch: %s" % ("the Scene overview" if d < 0 else "Scenes"))

    def _switch_page(self, page=None):
        """Go to `page` (0-based), or to the next page when None."""
        if page is None:
            cycle = self.PAGE_CYCLE  # Shift tapped alone: the next page in the tablet's order
            page = cycle[(cycle.index(self._page) + 1) % len(cycle)] if self._page in cycle else cycle[0]
        if page == self._page:
            return
        if page == PAGE_FILM and not FILM_PAGE:
            return  # (15 Dec) Film off: never reached
        self._pos_leave(self._page)  # (13 Dec, SeihQN) the square keeps its place between Clips / Scenes / Sections
        try:
            self._prev_shown = self._shown_tracks(self._page)  # (12 Dec) Trk FX opens on a track of the screen you came from
        except Exception:
            self._prev_shown = []
        self._sb_nav = None  # (5 Dec) and the settings kept aside
        self._mixov_from = None  # (4 Dec) any page change ends the Mixer over the navigator (it is set again right after, when that is what asked)
        self._mixov_on = False
        self._sb_keep = None
        self._knob_mode = 0  # the clip knobs start as Trim on every page visit
        self._sb = None  # the scene launch settings close
        self._sb_arm = {}
        self._page = page
        self._ctl.page_changed()  # the controller's screen is stale
        self._film_lab_sent = None  # (7 Dec) the FILM page draws its labels again
        for index in range(NUM_KNOBS):
            if index != PAGE_KEY:
                self._held[index] = False
            self._turned_held[index] = False
        self.show_message(MSG_PREFIX + "%s page" % PAGE_NAMES[self._page])
        placed = self._pos_enter(page)  # this page's window from the square's place (False: no place yet)
        self._update_session_box()
        if page == PAGE_FX:
            self._fx_track = self._fx_track_from_screen()
            self._fx_entry_track = self._fx_track
            if self._fx_track is not None and self.song().view.selected_track != self._fx_track:
                self.song().view.selected_track = self._fx_track  # Live shows the same track
        if page == PAGE_TRACK_CLIPS and not placed:
            self._tc_show_track(self._fx_track_from_live())  # no place yet: the track you last worked on, in view; from the top
            self._tc_offset = 0
        if page != PAGE_TRACK_CLIPS:
            self._forget(self._tc_regs)
        if page == PAGE_TRACK_CLIPS:
            self._forget(self._fx_regs)
            self._forget(self._strip_regs)
            self._tc_rebuild()  # binds the track's slots and the red box; redraws
        elif page in CLIP_PAGES:
            self._forget(self._fx_regs)
            self._forget(self._strip_regs)
            self._refresh_clips()  # this page's own window, listeners, red box; redraws
        elif page == PAGE_STRIPS:
            self._forget(self._fx_regs)
            self._strip_rebuild()  # binds the 4 tracks and redraws
        elif page in (PAGE_FX, PAGE_MASTER):
            self._forget(self._strip_regs)
            self._fx_rebuild()  # binds the rack and redraws
        elif page == PAGE_MIXER and MIXER_FOLLOWS_FRAME:
            self._forget(self._fx_regs)
            self._forget(self._strip_regs)
            self._refresh_mixer()  # the 16 tracks from the frame's first track; redraws
        else:
            self._forget(self._fx_regs)
            self._forget(self._strip_regs)
            self._redraw()
        self._pos_in = (page, self._pos_window(page)) if page in POS_PAGES else None

    # ------------------------------------------------------------------ pushes

    def _on_shift(self, value):
        with self.component_guard():
            if value:
                self._shift_held = True
                self._shift_used = False
                self._shift_at = time.time()  # the tablet's Shift overlay: shown a moment after this
                self._shift_turn_at = None
                for index in (NAV_LR_KNOB, NAV_UD_KNOB):
                    try:
                        self._encoders[index].release_parameter()  # while Shift is down they navigate
                    except Exception:
                        pass
                return
            self._shift_held = False
            for index in (NAV_LR_KNOB, NAV_UD_KNOB):
                self._bind_knob(index)
            # (Shift tapped on its own does nothing: pages are Shift + push 1-8 or the tablet)
            if not self._shift_used and time.time() - self.__dict__.get("_shift_at", 0) < 0.4:
                self._mo_shift_tap()  # (6 Dec) a double tap on Shift: a motion take

    SHIFT_NAV_LABELS = {  # Shift + knob 15 / 16 on each page (the tablet's Shift overlay)
        PAGE_CLIPS: ("Tracks \u25c0 \u25b6", "Scenes \u25b2 \u25bc"), PAGE_SECTIONS: ("Tracks \u25c0 \u25b6", "Sections \u25b2 \u25bc"), PAGE_TRACK_CLIPS: ("Tracks \u25c0 \u25b6", "Clips \u25b2 \u25bc"),
        PAGE_MIXER: ("Tracks \u25c0 \u25b6", None), PAGE_DEVICE: ("Devices \u25c0 \u25b6", "Banks \u25b2 \u25bc"),
        PAGE_FX: ("Tracks \u25c0 \u25b6", None), PAGE_STRIPS: ("Tracks \u25c0 \u25b6", "Rows \u25b2 \u25bc"),
        PAGE_SCENES: (None, "Scenes \u25b2 \u25bc"), PAGE_MASTER: (None, None)}

    def _shift_info(self):
        """While Shift is held: what Shift + push / Shift + turn does on each knob of this page."""
        page = self._page
        cells = []
        nav = self.SHIFT_NAV_LABELS.get(page, (None, None))
        own = self._ctl.shift_marks()  # the controller's own Shift + push functions (E16 v36: update mode, off)
        for index in range(NUM_KNOBS):
            push = self.SHIFT_PAGE_PUSHES.get(index)
            cell = {}
            if index == STOP_ALL_SHIFT_PUSH:
                cell["pu"], cell["stop"] = "Stop all", 1  # (8 Dec) Shift + push 13
            elif index == LID_SHIFT_PUSH:
                cell["lid"] = self._lid_cell()  # (8 Dec) Shift + push 14: lid closed, keep playing
            elif index == MARK_SHIFT_PUSH:
                if MARK_BUTTON:  # (15 Dec) Mark off: an empty cell (Shift + push 15 does nothing)
                    cell["mark"] = self.__dict__.get("_mv_marks", 0)  # (11 Dec) Shift + push 15: mark (the count so far)
            elif push is not None:
                cell["pg"] = push
            elif page == PAGE_STRIPS and index >= STRIP_ROWS * 4:
                cell["pu"] = "Solo"
            if index == NAV_LR_KNOB and nav[0]:
                cell["tu"] = nav[0]
            elif index == NAV_UD_KNOB and nav[1]:
                cell["tu"] = nav[1]
            mode = self._knob_mode_cell(index)
            if mode:
                cell.update(mode)
            if index in own:
                cell[own[index]] = 1  # (8 Dec) e.g. the E16 (v36): Shift + push 11 / 12, held 2 s: update mode / off
            cells.append(cell)
        now = time.time()
        return {"held": round(now - getattr(self, "_shift_at", now), 2),
                "turn": round(now - self._shift_turn_at, 2) if getattr(self, "_shift_turn_at", None) else -1,
                "page": page, "cells": cells}

    def _knob_mode_cell(self, index):
        """Knob 1 on Grid / Clips in the Shift overlay: the clip knobs' function, with the one before and after."""
        if index != KNOB_MODE_KNOB or not (self._page in CLIP_PAGES or self._page == PAGE_TRACK_CLIPS):
            return None
        m = self._knob_mode
        return {"mode": KNOB_MODES[m][0], "prev": KNOB_MODES[m - 1][0] if m > 0 else "",
                "next": KNOB_MODES[m + 1][0] if m + 1 < len(KNOB_MODES) else ""}

    def _knob_mode_turn(self, value):
        d = 1 if value < 64 else -1
        acc = self._scene_cfg_acc.get("mode", 0)
        acc = (acc if acc * d > 0 else 0) + d
        if abs(acc) < self._scroll_steps():
            self._scene_cfg_acc["mode"] = acc
            return
        self._scene_cfg_acc["mode"] = 0
        self._knob_mode = max(0, min(len(KNOB_MODES) - 1, self._knob_mode + d))
        self.show_message(MSG_PREFIX + "clip knobs = %s" % KNOB_MODES[self._knob_mode][0])
        self._draw_labels()
        self._redraw()

    def _mode_param(self, track):
        """The parameter the clip knobs control on this track in the current knob mode (None: Trim / missing)."""
        what = KNOB_MODES[self._knob_mode][1]
        if what is None or track is None:
            return None
        kind, n = what
        if kind == "p":
            return None  # (11 Dec) Play is the clip's own setting, not a parameter
        try:
            if kind == "v":
                return track.mixer_device.volume
            if kind == "s":
                sends = list(track.mixer_device.sends)
                return sends[n] if n < len(sends) else None
            rack = self._find_rack(track)
            if rack is None or not is_fx_rack_name(getattr(rack, "name", "")):
                return None
            params = list(rack.parameters)
            return params[n] if n < len(params) else None
        except Exception:
            return None

    def _mode_turn(self, track, value):
        """A clip knob in a knob mode: that function on the clip's track, 1/100 of its range per click."""
        param = self._mode_param(track)
        if param is None:
            return True  # a mode is on but this track lacks it: the knob does nothing
        d = 1 if value < 64 else -1
        try:
            span = param.max - param.min
            param.value = max(param.min, min(param.max, param.value + d * span / 100.0))
            self._touch(track)
        except Exception as error:
            self.log_message(LOG_PREFIX + "knob mode turn: %r" % (error,))
        return True

    PAGE_CYCLE = (PAGE_SECTIONS, PAGE_CLIPS) + (() if CLOCK_SELECTOR else (PAGE_TRACK_CLIPS,)) + (PAGE_MIXER, PAGE_MASTER, PAGE_STRIPS, PAGE_FX,
                  PAGE_DEVICE) + ((PAGE_FILM,) if FILM_PAGE else ())  # (15 Dec, clock selector) the Clips page leaves the order (its code stays): Shift + push 3 = Mixer  # the tablet's page order (13 Dec, SeihQN: "sections, scenes, clips"): Sections, Scenes, Clips, Mixer, Main FX,
    # Strips, Trk FX, Device, Film - the Scene overview (PAGE_SCENES) only through a pinch on Scenes; page ids unchanged
    SHIFT_PAGE_PUSHES = dict(enumerate(PAGE_CYCLE))  # Shift + push N = page N in that order

    def _nav_shifted(self, index, value):
        """Shift + knob 15 / 16: the old navigation of each page."""
        page = self._page
        if page == PAGE_TRACK_CLIPS:
            self._tc_scroll(index, value)
        elif page in (PAGE_MIXER, PAGE_DEVICE):
            self._nav_turn(index, value)
        elif page in CLIP_PAGES:
            self._clip_scroll(index, value)
        elif page == PAGE_FX:
            self._fx_scroll(index, value)
        elif page == PAGE_STRIPS:
            self._strip_scroll(index, value)
        elif page == PAGE_SCENES and index == SCROLL_KNOB:
            self._scene_scroll(value)

    def _push_event(self, index, value):
        """A push went down (value > 0) or up (0) on knob position `index`."""
        with self.component_guard():
            main_row = not (value and self._shift_held) and self._mrow_role(index) in MROW_IDENT
            if not main_row:
                self._push_action(index, value)
                return
            keep = self._mrow_enter()  # (11 Dec) the Main row: Volume / Speed / Pitch / Reset are Main FX's own knobs
            try:
                self._push_action(index, value)
            finally:
                self._mrow_exit(keep)

    def _push_action(self, index, value):
            if value:
                if self._shift_held:
                    # Shift + push N: page N. The push does nothing else.
                    self._shift_used = True
                    self._combo_used[index] = True
                    self._held[index] = True
                    page = self.SHIFT_PAGE_PUSHES.get(index)
                    if index == STOP_ALL_SHIFT_PUSH:
                        self._stop_all_clips()  # (8 Dec) Shift + push 13: stop all, on every page
                    elif index == LID_SHIFT_PUSH:
                        self._lid_toggle()  # (8 Dec) Shift + push 14: lid closed, keep playing - on / off
                    elif index == MARK_SHIFT_PUSH:
                        if MARK_BUTTON:  # (15 Dec) Mark off: Shift + push 15 does nothing
                            self._mv_mark(self._ctl.short_name)  # (11 Dec) Shift + push 15: mark this moment in the move log
                    elif page is not None:
                        self._switch_page(page)
                    elif self._page == PAGE_STRIPS and index >= STRIP_ROWS * 4:
                        self._strip_solo(index)  # Shift + push on row 4: solo the track
                    return
                if FB_TEST_COMBOS and index != PAGE_KEY and self._held[PAGE_KEY] and index in self._ctl.TEST_COMBOS:
                    # Push 16 held + push 9-15: the controller's screen tests. Neither push does its normal job when released.
                    self._combo_used[PAGE_KEY] = True
                    self._combo_used[index] = True
                    self._held[index] = True
                    self._ctl.test_combo(index)
                    return
                if SCENE_SWAP and self._swap_press(index):
                    return  # (15 Dec, 2c) scene A held + push on scene B: the A / B swap (neither push does anything else)
                self._held[index] = True
                self._turned_held[index] = False
                self._pressed_at[index] = time.time()
                if self._sb is None and self._mo_touch(index):
                    # (6 Dec) a push that ends this knob's motion loop does only that: the knob stays where the loop left
                    # it - no reset (white), no double push (amber), no long-push save on this push
                    self._combo_used[index] = True
                    return
                role = self._mrow_role(index)
                if role == "freeze":
                    self._mfx_pressed(index)  # (11 Dec) the Main row, Shape: Freeze (long push = save its target)
                    return
                if role in MROW_MACROS:
                    self._arm_default_hold(index)  # (11 Dec) the Main row, Shape: Filter / Space (long push = save)
                    return
                if self._page == PAGE_FILM:
                    self._film_pressed(index)  # (7 Dec) the film page
                    return
                if self._sb is not None and self._page in SB_PAGES:
                    self._sb_pressed(index)  # the scene launch settings
                    return
                if self._page == PAGE_MASTER and (index in (MFX_SPEED, MFX_PITCH) or self._is_frz(index) or self._is_frzp(index)):
                    self._mfx_pressed(index)  # Speed / Pitch / Freeze / the Pro-R controls (long push = save)
                    return
                if self._page in (PAGE_FX, PAGE_MASTER):
                    self._fx_push_pressed(index)
                elif self._page in CLIP_PAGES or self._page == PAGE_TRACK_CLIPS:
                    self._clip_push_pressed(index)
                if self._page in (PAGE_SCENES,) + CLIP_PAGES and self._scene_knob(index) is not None:
                    self._save_armed[index] = True
                    token = self._hold_tokens.get(index, 0) + 1
                    self._hold_tokens[index] = token
                    ticks = max(1, int(round(self._setup["hold"] / 100.0)))
                    self.schedule_message(ticks, Notify(self._scene_hold_check, index, token))
                if self._page == PAGE_MIXER and self._mix_slots.get(index) is not None:
                    self._mixer_solo_done = getattr(self, "_mixer_solo_done", {})
                    self._mixer_solo_done[index] = False
                    self._mx_hold_start(index)  # (13 Dec) the volume as it was before the push, for a slip
                    try:
                        self._encoders[index].release_parameter()  # held: a turn is solo, not volume
                    except Exception:
                        pass
                if self._page in (PAGE_FX, PAGE_MASTER, PAGE_STRIPS, PAGE_MIXER, PAGE_DEVICE):
                    self._arm_default_hold(index)  # a reset push (Mixer: any track) held: store the value as the new default
                return

            # Release.
            turned_held = self._turned_held[index]
            self._held[index] = False
            self._turned_held[index] = False
            early = False
            if not self._combo_used[index] and self._early_release(index, turned_held):
                self._combo_used[index] = True  # held past 1/4 but not saved: nothing at all
                early = True
            self._save_armed.pop(index, None)
            if self._combo_used[index]:
                self._combo_used[index] = False
                if self._page == PAGE_MIXER:
                    self._mx_release_note(index, early)  # (13 Dec) a mixer push that did nothing: why, in the logs
                    self._bind_knob(index)
                    self._draw_ring(index)
                return
            role = self._mrow_role(index)
            if role == "freeze":
                if not turned_held:
                    self._frz_queue()  # (11 Dec) the Main row: as on Main FX - push = to 0, quick second push = to the target
                return
            if role in MROW_MACROS:
                if not turned_held:
                    self._reset_queue(index)  # (11 Dec) the Main row: push = its start (white), quick second push = saved (amber)
                return
            if self._page == PAGE_FILM:
                if not turned_held:
                    self._film_push(index)  # (7 Dec) push + turn on the film only picked a section: no play on release
                self._film_redraw()
                return
            if self._sb is not None and self._page in SB_PAGES:
                self._sb_release(index, turned_held)
                return
            if self._page == PAGE_MASTER and self._is_frz(index):
                if not turned_held:
                    self._frz_queue()  # (5 Dec) push = to 0, quick second push = to the saved target
                return
            if self._page == PAGE_MASTER and self._is_frzp(index):
                if not turned_held:
                    self._frzp_queue(index)  # (5 Dec) as the macros: push = its start, quick second push = saved
                return
            if self._page == PAGE_MASTER and index in (MFX_SPEED, MFX_PITCH):
                if not turned_held:
                    self._mfx_reset_queue(index)
                return
            if self._page in (PAGE_FX, PAGE_MASTER, PAGE_STRIPS, PAGE_DEVICE) and not turned_held and self._is_reset_knob(index):
                self._reset_queue(index)  # (29 Nov) push = back to the start (white), quick second push = to the saved value (amber); lands on the grid
                return
            if self._page == PAGE_DEVICE:
                self._device_push(index, turned_held)
            elif self._page == PAGE_SCENES:
                arm = self._sb_arm.pop(index, 0)
                if turned_held:  # push + turn right, let go: the scene's launch settings (left: nothing)
                    if arm > 0 and self._scene_at(index) is not None:
                        self._sb_open(self._scene_at(index))
                    else:
                        self._draw_labels()
                else:
                    self._scene_push(index)
            elif self._page in CLIP_PAGES:
                arm = self._sb_arm.pop(index, 0)
                if turned_held:
                    if arm > 0 and self._scene_knob(index) is not None:
                        self._sb_open(self._scene_knob(index))  # push + turn right on a scene, let go: its launch settings
                    else:
                        self._draw_labels()  # turned back: nothing (the tablet stops showing the arm)
                else:
                    self._clip_push(index)
            elif self._page == PAGE_TRACK_CLIPS:
                if not turned_held:  # a scroll knob turned while pressed: not a launch
                    self._tc_push(index)
            elif self._page in (PAGE_FX, PAGE_MASTER):
                self._fx_push(index, turned_held)
            elif self._page == PAGE_STRIPS:
                self._strip_push(index, turned_held)
            else:
                self._mixer_push_released(index, turned_held)

    # ------------------------------------------------------------------ encoders

    def _bind_knob(self, index):
        """Map knob `index` to the parameter it drives on this page (Live then turns it directly), or leave it free
        for the script (no parameter)."""
        if self.__dict__.get("_mrow_real") is not None and index < MROW_FIRST:
            return  # (11 Dec) inside a Main row call: the other knobs stay bound to the launch page
        param = self._knob_param(index)
        if index == FX_VOLUME_KNOB and (self._page == PAGE_MASTER or self._mrow_role(index) == "vol"):
            param = None  # (11 Dec) Main Volume: not mapped - the script turns it (_mvol_turn), never above 0 dB
        self._city_bind(index, param)  # (5 Dec) the city view hears this knob's turns through its parameter
        knob = self._encoders[index]
        if param is not None:
            try:
                knob.connect_to(param)
                return
            except Exception as error:
                self.log_message(LOG_PREFIX + "knob %d left free, Live refused the parameter (%r)" % (index + 1, error))
        knob.release_parameter()

    def _knob_param(self, index):
        """The Live parameter knob `index` drives on this page (None: not mapped)."""
        if self._page == PAGE_FILM:
            return None  # (7 Dec) the film page drives no Live parameter
        role = self._mrow_role(index)
        if role is not None:
            return self._mrow_param(role)  # (11 Dec) the Main row: Volume / Filter / Space mapped, the rest turned by the script
        if self._page == PAGE_DEVICE:
            param = self._bank_params[index]
        elif self._page in (PAGE_SCENES, PAGE_TRACK_CLIPS) + CLIP_PAGES:
            param = None  # scenes / clips pages: knobs aren't mapped (scroll knobs only)
        elif self._page in (PAGE_FX, PAGE_MASTER):
            param = self._fx_param(index)
        elif self._page == PAGE_STRIPS:
            param = self._strip_cell(index)[2]
            if isinstance(param, str):
                param = None  # mute / solo / play: the knob does nothing
        else:
            entry = self._mix_slots.get(index)
            param = entry.gain if entry is not None else None  # Mixer: always the volume
        return param

    # ------------------------------------------------------------------ drawing

    @staticmethod
    def _param_amount(param):
        """Where a parameter stands, as a ring amount: 0 (its minimum) to 16383 (its maximum)."""
        low, high = param.min, param.max
        if high - low:
            share = (param.value - low) / (high - low)
        else:
            share = 0.0
        return min(16383, max(0, int(share * 16383)))

    # which method draws a page's rings (the Mixer for any page not listed)
    RING_BY_PAGE = dict([(page, "_clip_ring_state") for page in CLIP_PAGES]
                        + [(PAGE_FILM, "_film_ring"), (PAGE_DEVICE, "_device_ring"), (PAGE_SCENES, "_scene_ring_state"),
                           (PAGE_TRACK_CLIPS, "_tc_ring_state"), (PAGE_FX, "_fx_ring_state"), (PAGE_MASTER, "_fx_ring_state"),
                           (PAGE_STRIPS, "_strip_ring_state")])

    def _ring_for(self, index):
        """What ring `index` shows now: (ring, (r, g, b), amount 0-16383, bipolar[, marks]), by page."""
        role = self._mrow_role(index)
        if role is not None:
            return self._mrow_ring(index, role)  # (11 Dec) the Main row: Main FX's rings
        if self._sb is not None and self._page in SB_PAGES:
            return self._sb_ring(index)
        return getattr(self, self.RING_BY_PAGE.get(self._page, "_mixer_ring"))(index)

    def _device_ring(self, index):
        """Device page: the parameter's value; a parameter with a range around 0 (pan, detune) fills from the centre."""
        param = self._bank_params[index]
        if param is None:
            return (index, RGB_DARK, 0, False)
        centred = param.min < 0 < param.max
        if not RING_OWNER_COLOURS:
            return (index, DEVICE_COLORS[index], self._param_amount(param), centred)
        try:  # (3 Dec) the device's track colour (the page is one track)
            owner = self.song().view.selected_track
        except Exception:
            owner = None
        return (index, live_color_to_ring(getattr(owner, "color", 0x7F7F7F)), self._param_amount(param), centred)

    def _mixer_ring(self, index):
        """Mixer page: the track's volume, or its level while Live plays; its colour, mute / solo / playing as marks."""
        entry = self._mix_slots.get(index)
        if entry is None:
            return (index, RGB_DARK, 0, False)
        param, track = entry.gain, entry.track
        if RING_OWNER_COLOURS:
            color = live_color_to_ring(track.color)  # (3 Dec) the track's colour; mute / solo / playing are marks
            if self._mx_waiting(index, track):
                color = self._waiting_color(color)  # (13 Dec) a mute / solo waiting for its grid point: blinks on the beat
        elif track.mute:
            color = MIX_RGB_MUTE  # track off: red
        elif getattr(track, "solo", False):
            color = RING_SOLO  # soloed: blue (push + turn right)
        else:
            color = live_color_to_ring(track.color) if MIXER_TRACK_COLORS else MIX_RGB_PLAYING
        amount = self._param_amount(param)
        # Muted tracks show their level too, in red - but a muted track Live reports no level for keeps its volume ring.
        if self._showing_meter(index) and (not track.mute or self._meter_level(track) > 0.0):
            amount = self._meter_amount(index, track, param)
        if RING_OWNER_COLOURS:  # (3 Dec) no green flash: the playing mark at the bottom
            return (index, color, amount, False, self._track_marks(track, self._clip_playing(track)))
        if self._blink_on and index not in self._volume_shown and self._clip_playing(track):
            if CLIP_BLINK_STYLE == "off":
                return (index, RGB_DARK, 0, False)  # a clip is playing: dark for a moment
            # Green: the lit part turns green (at least one LED, so a silent moment still shows it).
            return (index, MIX_RGB_PLAYING, max(amount, ONE_LED), False)
        return (index, color, amount, False)

    def _showing_meter(self, index):
        """Mixer ring shows the level (not the volume): Live plays, push not held,
        knob not just turned."""
        return (MIXER_METERS and self.song().is_playing and not self._held[index]
                and index not in self._volume_shown)

    def _bar_shift(self):
        """(10 Dec, SeihQN: the beat boxes a beat off, Live's metronome right) Live counts bars from the last time signature
        change, not from beat 0: after 4/4 <-> 3/4 changes its bar lines are no longer at multiples of the bar length -
        and a change made mid-beat (the script switches at the push) puts them a fraction of a beat off (SeihQN: "slightly
        earlier than the metronome"). Returns where Live's bars start, as song time modulo the bar, to the tick. Read from
        Live's own bar.beat.sixteenth.tick position (as its metronome and position display count)."""
        song = self.song()
        try:
            t = float(song.current_song_time)
            bar = self._bar_length()
            bt = song.get_current_beats_song_time()
            den = int(getattr(song, "signature_denominator", 4) or 4)
            ticks = int(getattr(bt, "ticks", 0) or 0)
            top = max(ticks, self.__dict__.get("_bt_tick_max", 0))
            self._bt_tick_max = top
            per16 = next((n for n in (60, 120, 240, 480, 960) if top <= n), 960)  # ticks per sixteenth, learned from what Live sends (11 Dec: Live sends 0..60 inclusive, so 60 stays 60)
            coarse = (int(bt.beats) - 1) * 4.0 / den + (int(bt.sub_division) - 1) * 0.25
            n = self.__dict__.get("_bt_samples", 0) + 1
            self._bt_samples = n
            if n < 30:  # (until the tick range is known: the whole / half beat it is in)
                d = round(((t % bar) - coarse - 0.125) * 2.0) / 2.0
            else:
                d = (t % bar) - (coarse + ticks * 0.25 / per16)
            d = (d + bar / 2.0) % bar - bar / 2.0  # -bar/2 .. bar/2: readings round 0 stay together
            sig = (int(getattr(song, "signature_numerator", 4) or 4), den)
            if sig != self.__dict__.get("_bshift_sig"):
                self._bshift_sig = sig  # (11 Dec) a new time signature: the new bar start counts at once, not after 9 readings
                self._bshift_hist = []
                self._bshift_logged = None  # (11 Dec) the first reading after a signature change is always logged
            hist = self.__dict__.setdefault("_bshift_hist", [])
            hist.append(d)
            del hist[:-9]
            d = sorted(hist)[len(hist) // 2] % bar  # the middle of the last readings: one late tick can't move it
            if bar - d < 0.01 or d < 0.01:
                d = 0.0
            last = self.__dict__.get("_bshift_logged")
            now = time.time()
            # (11 Dec) log a move of more than 0.06 beat, at most once per 10 s (the 0..60 tick bug gave 1,240 lines in 5 min);
            # the first line after a reload or a signature change always
            if last is None or (min(abs(d - last), bar - abs(d - last)) > 0.06
                                and now - self.__dict__.get("_bshift_logt", 0.0) >= 10.0):
                self._bshift_logged = d
                self._bshift_logt = now
                self.log_message(LOG_PREFIX + "Live's bars start %+.2f beats off the plain grid (bar %d.%d.%d tick %d/%d, song %.3f)"
                                 % (d, int(bt.bars), int(bt.beats), int(bt.sub_division), ticks, per16, t))
            self._bshift = d
            return d
        except Exception:
            return self.__dict__.get("_bshift", 0.0)

    def _bar_pos(self, t=None):
        """(10 Dec) Where in Live's own bar the song is (beats from Live's bar line)."""
        if t is None:
            t = float(self.song().current_song_time)
        return (t - self._bar_shift()) % self._bar_length()

    def _bar_length(self):
        """One bar in beats (quarter notes), from Live's time signature: 4/4 = 4, 6/8 = 3."""
        song = self.song()
        try:
            length = song.signature_numerator * 4.0 / song.signature_denominator
        except Exception:
            length = 4.0
        return length if length > 0 else 4.0

    @staticmethod
    def _clip_playing(track):
        try:
            return track.playing_slot_index >= 0  # -1 / -2: no Session clip playing
        except Exception:
            return False  # e.g. the master or a return track

    @staticmethod
    def _meter_level(track):
        try:
            level = track.output_meter_level if track.has_audio_output else 0.0
        except Exception:
            level = 0.0  # e.g. a MIDI track without an instrument
        return max(0.0, min(1.0, level))

    def _meter_amount(self, index, track, volume):
        """Level, normalised to the track's recent peak and scaled to the volume:
        the loudest moment fills the ring up to the volume position, never past it."""
        level = self._meter_level(track)
        peak = max(self._meter_peaks.get(index, METER_PEAK_FLOOR), level, METER_PEAK_FLOOR)
        self._meter_peaks[index] = peak
        fraction = (level / peak) * (self._param_amount(volume) / 16383.0)
        return int(round(fraction * METER_STEPS)) * 16383 // METER_STEPS

    def _decay_meter_peaks(self):
        """Once per level update: let each remembered peak fall back a little."""
        factor = 0.5 ** (1.0 / (METER_PEAK_HALF_LIFE_BEATS * METER_UPDATES_PER_BEAT))
        for index in list(self._meter_peaks):
            self._meter_peaks[index] = max(METER_PEAK_FLOOR, self._meter_peaks[index] * factor)

    def _draw_ring(self, index, page=None):
        if self.__dict__.get("_mrow_real") is not None and index < MROW_FIRST:
            return  # (11 Dec) inside a Main row call: only the Main row's rings
        if page is not None and page != self._page:
            return  # a listener for the page that isn't showing
        try:
            state = self._ring_for(index)
        except Exception:
            self._queue_rebuild()
            return
        if self._ring_cache.get(index) == state:
            return  # the E16 already shows exactly this
        self._ring_cache[index] = state
        self._send_rings([state])
        self._ctl.note("ring %d" % index)


    def _send_rings(self, states):
        """Ring states (the ring language, drivers/base.py): mirrored to the tablet, then drawn by the controller."""
        for st in states:
            if 0 <= st[0] < NUM_KNOBS:
                self._phone_state["rings"][st[0]] = [list(st[1]), st[2], st[3] if isinstance(st[3], str) else bool(st[3])]
                self._phone_version += 1
        self._ctl.send_rings(states)  # the driver draws them its own way (arcs, patterns, overlays)

    def _draw_all(self):
        if self.__dict__.get("_mrow_real") is not None:
            self._mrow_due = True  # (11 Dec) inside a Main row call: after it
            return
        if self._ctl.hold_rings():
            return  # the controller is drawing a screen: the rings follow with the next one
        if not RING_BATCH:
            for index in range(NUM_KNOBS):
                self._draw_ring(index)
            return
        changed = []
        for index in range(NUM_KNOBS):
            try:
                state = self._ring_for(index)
            except Exception:
                self._queue_rebuild()
                continue
            if self._ring_cache.get(index) != state:
                self._ring_cache[index] = state
                changed.append(state)
        if changed:
            self._send_rings(changed)  # one message for all changed rings
            self._ctl.note("rings %d in one message" % len(changed))

    def _draw_marks(self):
        """(3 Dec) The beat blink of the marks / waiting rings: only the rings that changed, right away (not held back
        while a screen is on its way - a few bytes, and the blink must keep time)."""
        changed = []
        for index in range(NUM_KNOBS):
            try:
                state = self._ring_for(index)
            except Exception:
                continue
            if self._ring_cache.get(index) != state:
                self._ring_cache[index] = state
                changed.append(state)
        if changed:
            self._send_rings(changed)

    def _draw_labels(self, page=None):
        if self.__dict__.get("_mrow_real") is not None:
            return  # (11 Dec) inside a Main row call: the labels stay the launch page's
        if page is not None and page != self._page:
            return
        if self._sb is not None and self._page in SB_PAGES:
            title, labels = self._sb_title(), self._sb_labels()
            if (title, labels) != self._sb_labels_sent:
                self._sb_labels_sent = (title, labels)
                self._ctl.send_labels(title, labels)
                self._phone_set(title, labels)
            return
        if self._page == PAGE_DEVICE:
            title, labels = self._device_title(), []
            for index, param in enumerate(self._bank_params):
                try:
                    labels.append(param_label(param.name) if param is not None else "")
                except Exception:
                    labels.append("")
        elif self._page == PAGE_SCENES:
            title, labels = self._scenes_title(), self._scene_labels()
        elif self._page in CLIP_PAGES:
            title, labels = self._clips_title(), self._clip_labels()
        elif self._page == PAGE_TRACK_CLIPS:
            if self._ctl.has("clips_screen"):
                self._ctl.draw_clips()  # the controller draws the page itself (E16 Live: names as on page 2)
                return
            title, labels = self._tc_title(), self._tc_labels()
        elif self._page in (PAGE_FX, PAGE_MASTER):
            title, labels = self._fx_title(), self._fx_labels()
        elif self._page == PAGE_STRIPS:
            title, labels = self._strip_title(), self._strip_labels()
        elif self._page == PAGE_FILM:
            title, labels = self._film_title(), self._film_labels()
            if (title, labels) == self.__dict__.get("_film_lab_sent"):
                return  # (unchanged: the E16 screen already shows it)
            self._film_lab_sent = (title, labels)
        else:
            count = len(self.song().visible_tracks)
            title, labels = "MIXER", []
            if count > MIXER_TRACKS:
                title = "MIXER %d-%d" % (self._mixer_offset + 1, min(self._mixer_offset + MIXER_TRACKS, count))
            kp = self.__dict__.get("_mix_kp")
            if kp is not None:  # (13 Dec) Mixer per song: the song's title
                try:
                    title = self._songs()[kp[0]]["n"].upper()[:16] or "MIXER"
                except Exception:
                    pass
            stale = False
            for index in range(NUM_KNOBS):
                slot = self._mix_slots.get(index)
                name = ""
                if slot is not None:
                    try:
                        name = track_label(slot.track.name)
                    except Exception:  # the track went away under the knob: blank now, the page is rebuilt
                        stale = True
                labels.append(name)
            if stale:
                self._queue_rebuild()
        self._ctl.show_labels(title, labels, fill=CLIPS_TITLE_FILL, grid=self._page in CLIP_PAGES)  # the driver shows them (and mirrors them to the tablet)

    # ------------------------------------------------------------------ experiment: framebuffer


    def _scroll_steps(self):
        """Clicks per scroll step (the controller may send one message per detent)."""
        return self._ctl.scroll_clicks(SCROLL_STEPS)













    def _track_number(self, track):
        """The number Live shows in the track header (its place among all tracks)."""
        song = self.song()
        for attribute in ("tracks", "visible_tracks"):
            try:
                for i, t in enumerate(getattr(song, attribute)):
                    if t == track:
                        return i + 1
            except Exception:
                pass
        return 0



    def _device_title(self):
        if self._device is None:
            return "NO DEVICE"
        try:
            name = self._device.name
        except Exception:
            return "NO DEVICE"
        banks = self._bank_count()
        if banks > 1:
            suffix = " %d/%d" % (self._bank + 1, banks)
            return name[: 16 - len(suffix)] + suffix
        return name[:16]

    # ------------------------------------------------------------------ page 3: device

    def _watch_selected_track(self):
        """Follow the selected device of whichever track is selected."""
        self._forget(self._track_regs)
        track = self.song().view.selected_track
        if track is not None:
            self._observe(self._track_regs, track.view, "selected_device",
                         Notify(self._follow_selected_device))

    def _live_selected_track_changed(self):
        self._watch_selected_track()
        self._follow_selected_device()
        self._fx_follow_selection()
        self._tc_follow_selection()
        if self._page in (PAGE_DEVICE, PAGE_FX, PAGE_TRACK_CLIPS):
            self._touch(self.song().view.selected_track)  # stepped to it on the controller (or in Live)

    def _on_device_param_changed(self, index, param):
        if self._page == PAGE_DEVICE:
            self._touch(self.song().view.selected_track, param)
        self._draw_ring(index, PAGE_DEVICE)

    def _follow_selected_device(self):
        track = self.song().view.selected_track
        device = track.view.selected_device if track is not None else None
        if device is None and track is not None and self._track_devices(track):
            device = self._track_devices(track)[0]
        self._set_device(device)

    def _set_device(self, device):
        with self.component_guard():
            if device != self._device:
                self._bank = 0
            self._device = device
            # The DeviceComponent puts Live's blue hand on this device; setting
            # appointed_device as well covers framework versions that don't.
            self._dev_comp.set_device(device)
            try:
                if device is not None and self.song().appointed_device != device:
                    self.song().appointed_device = device
            except Exception:
                pass
            self._forget(self._device_regs)
            if device is not None:
                self._observe(self._device_regs, device, "name",
                             Notify(self._draw_labels, PAGE_DEVICE))
                self._observe(self._device_regs, device, "parameters",
                             Notify(self._load_bank))
            self._load_bank()

    def _pick_device(self, device):
        if device is None:
            return
        try:
            self.song().view.select_device(device)
        except Exception:
            pass
        self._set_device(device)

    def _bank_count(self):
        count = len(device_parameters(self._device))
        return max(1, (count + DEVICE_PARAMS - 1) // DEVICE_PARAMS)

    def _load_bank(self):
        """Put the current bank's 14 parameters on knobs 1-14."""
        # Drop the value listeners of the previous bank (the first two regs are
        # the device's name and parameters listeners, which stay).
        keep = self._device_regs[:2] if self._device is not None else []
        self._forget(self._device_regs[len(keep):])
        self._device_regs[:] = keep
        params = device_parameters(self._device)
        self._bank = max(0, min(self._bank, self._bank_count() - 1))
        start = self._bank * DEVICE_PARAMS
        chunk = params[start:start + DEVICE_PARAMS]
        self._bank_params = chunk + [None] * (NUM_KNOBS - len(chunk))
        for index, param in enumerate(self._bank_params):
            if param is not None:
                self._observe(self._device_regs, param, "value",
                             Notify(self._on_device_param_changed, index, param))
        if self._page == PAGE_DEVICE:
            self._redraw()

    def _device_push(self, index, turned_held=False):
        if not turned_held and index < len(self._bank_params) and self._bank_params[index] is not None:
            param, value = self._dev_target(index)  # a parameter push: back to its default
            if param is not None and value is not None:
                try:
                    param.value = max(param.min, min(param.max, value))
                except Exception:
                    pass
                self._draw_ring(index)
            return

    def _change_bank(self, step):
        new_bank = max(0, min(self._bank + step, self._bank_count() - 1))
        if new_bank != self._bank:
            self._bank = new_bank
            self._load_bank()

    # Device page defaults: push = the parameter back to its saved default (else Live's own default);
    # long push = the value as it is becomes the saved default (stored in the set, per track).

    def _dev_key(self, device):
        devices = self._device_list()
        return "%d:%s" % (devices.index(device), device.name) if device in devices else None

    def _dev_param_number(self, index):
        return self._bank * DEVICE_PARAMS + index

    def _dev_saved(self, index):
        """The saved default of the Device page parameter on knob `index`, or None."""
        track, key = self.song().view.selected_track, self._dev_key(self._device) if self._device is not None else None
        if track is None or key is None:
            return None
        try:
            for entry in track.get_data(DEVDEF_KEY, None) or []:
                if entry[0] == key and entry[1] == self._dev_param_number(index):
                    return float(entry[2])
        except Exception:
            pass
        return None

    def _dev_save(self, index, param):
        track, key = self.song().view.selected_track, self._dev_key(self._device) if self._device is not None else None
        if track is None or key is None:
            return False
        number = self._dev_param_number(index)
        entries = [e for e in (track.get_data(DEVDEF_KEY, None) or []) if not (e[0] == key and e[1] == number)]
        entries.append([key, number, round(float(param.value), 6)])
        track.set_data(DEVDEF_KEY, entries)
        self.show_message(MSG_PREFIX + "%s - %s saved as its default (save the Live set to keep it)" % (self._device.name, param.name))
        return True

    def _dev_target(self, index):
        """(param, value) a Device page push goes back to: the saved default, else Live's default."""
        param = self._bank_params[index] if index < len(self._bank_params) else None
        if param is None:
            return None, None
        value = self._dev_saved(index)
        if value is None and not getattr(param, "is_quantized", False):
            value = getattr(param, "default_value", None)
        return param, (float(value) if value is not None else None)

    def _device_list(self, track=None):
        """The Device page's selectable devices: the track's devices (not "E16 Trim") and,
        right after each rack, what's inside it (one level; Drum Racks only themselves)."""
        if track is None:
            track = self.song().view.selected_track
        out = []
        for device in self._track_devices(track) if track is not None else []:
            out.append(device)
            if getattr(device, "can_have_chains", False) and getattr(device, "class_name", "") != "DrumGroupDevice":
                try:
                    for chain in device.chains:
                        out.extend(d for d in chain.devices if not self._is_trim(d))
                except Exception:
                    pass
        return out

    def _step_device(self, step):
        """Select the previous/next device on the selected track (racks: their contents too)."""
        track = self.song().view.selected_track
        devices = self._device_list(track) if track is not None else []
        if not devices:
            return
        try:
            position = devices.index(self._device)
        except ValueError:
            position = 0 if step > 0 else len(devices)
        target = position + step
        if 0 <= target < len(devices):
            self._pick_device(devices[target])  # Live's blue hand and the page (also when Live doesn't report a device inside a rack)

    # ------------------------------------------------------------------ page 1: mixer

    def _track_list_changed(self):
        """Live: tracks added, removed, moved, folded."""
        self._songs_memo = None  # (12 Dec) songs: looked up again
        self._queue_rebuild()

    def _queue_rebuild(self):
        """Many changes in one go (a whole set loading) cost one rebuild, on the next tick; none while one runs."""
        if not (self._rebuild_queued or self._rebuilding):
            self._rebuild_queued = True
            self.schedule_message(1, self._queued_rebuild)

    def _queued_rebuild(self):
        self._rebuild_queued = False
        self._lv_listen_fired()  # launch listeners for the tracks as they are now
        self._capture_baselines()  # tracks added since: their current mix is their baseline
        self._refresh_mixer()
        self._refresh_scenes()  # clip slots change with the track list
        self._refresh_clips()
        if self._page == PAGE_FX and self._fx_track not in list(self.song().visible_tracks):
            self._fx_track = self._fx_track_from_live()  # its track was deleted
        if self._page in (PAGE_FX, PAGE_MASTER):
            self._fx_rebuild()
        if self._page == PAGE_STRIPS:
            self._strip_rebuild()
        if self._page == PAGE_TRACK_CLIPS:
            self._tc_rebuild()  # also picks another track if its track was deleted

    def _refresh_mixer(self):
        """Hang the Mixer page on its tracks again: the tracks of the song the square is in, or a window of the set's
        tracks (knob 15 scrolls them)."""
        self._rebuilding = True
        try:
            with self.component_guard():
                self._mix_slots_clear()
                for index, track in self._mixer_places():
                    self._mix_slot_attach(index, track)
                if self._page == PAGE_MIXER:
                    for index in range(NUM_KNOBS):
                        self._held[index] = False
                        self._turned_held[index] = False
                    self._redraw()
        finally:
            self._rebuilding = False

    def _mixer_places(self):
        """[(knob, track)] for the Mixer, and its offset / song set to match."""
        all_tracks = list(self.song().visible_tracks)
        ms = self._mix_song()
        if ms is not None:  # (13 Dec, SeihQN) Mixer per song: knobs 1-15 its tracks, knob 16 its group / marker fader
            window = ms["win"]
            self._mixer_offset = window[0] if window else max(0, ms["g"])
            places = [(i, all_tracks[v]) for i, v in enumerate(window)]
            if 0 <= ms["g"] < len(all_tracks):
                places.append((NUM_KNOBS - 1, all_tracks[ms["g"]]))
            return places
        self._mix_kp = None
        last = max(0, (len(all_tracks) - 1) // MIXER_TRACKS * MIXER_TRACKS)
        if MIXER_FOLLOWS_FRAME:
            last = max(0, len(all_tracks) - MIXER_TRACKS)  # 16 tracks from the frame, stopping at the last track
            self._mixer_offset = self._clip_track_offset
        self._mixer_offset = max(0, min(self._mixer_offset, last))
        return list(enumerate(all_tracks[self._mixer_offset:self._mixer_offset + MIXER_TRACKS]))

    def _mix_slots_clear(self):
        """Take every Mixer listener off Live and empty the knobs."""
        slots, self._mix_slots = self._mix_slots, {}
        for slot in slots.values():
            self._forget(slot.watches)

    def _mix_slot_attach(self, index, track):
        """Put `track` on Mixer knob `index`: the knob turns its volume; the ring follows volume, mute, solo and colour,
        the screen its name. Anything Live refuses leaves the knob empty (its listeners taken off again)."""
        self._meter_peaks.pop(index, None)  # another track may sit on this knob now
        slot = None
        try:
            slot = MixSlot(track)
            self._observe(slot.watches, slot.gain, "value", Notify(self._on_volume_changed, index))
            for prop in ("mute", "solo", "color", "name"):
                fn = Notify(self._draw_labels, PAGE_MIXER) if prop == "name" else Notify(self._draw_ring, index, PAGE_MIXER)
                try:
                    self._observe(slot.watches, track, prop, fn)
                except Exception:
                    if prop != "solo":  # a group or return track may have no solo; anything else is a real problem
                        raise
        except Exception as error:
            if slot is not None:
                self._forget(slot.watches)
            self.log_message(LOG_PREFIX + "Mixer knob %d stays empty, Live refused its track (%r)" % (index + 1, error))
            return False
        self._mix_slots[index] = slot
        return True


    # (13 Dec, SeihQN) Mixer per song. With songs in the set the Mixer shows only the song the square is in (the song of the square's
    # scene, _pos - the one place Clips / Scenes / Sections share): its tracks as Live shows them (folding followed, groups inside
    # it included) on knobs 1-15 in Live's order, empty places after (no parameter: the knob does nothing, its ring off), and
    # knob 16 = the song's own fader (the "SONG: ..." group; a marker song: the marker track). A song with more than 15 tracks:
    # parts of 15; a swipe shows the next part before the next song. The tablet's one-finger swipe (mixsong) / Shift + knob 15 =
    # the next / previous song: the square goes to that song's first row and the Mixer follows. No songs: the Mixer as before.
    MIX_SONG_N = NUM_KNOBS - 1

    def _mix_song_k(self):
        """The song (index) the square is in, None without songs."""
        songs = self._songs()
        if not songs:
            return None
        pos = self._pos if self._pos is not None else [self._clip_windows[PAGE_CLIPS][1], self._clip_windows[PAGE_CLIPS][0]]
        try:
            return self._song_at_scene(int(pos[1]))
        except Exception:
            return None

    def _mix_song_tracks(self, k):
        """Song k's tracks on the Mixer: visible-track indices in Live's order (its group / marker left out)."""
        songs, scopes = self._songs_info()
        song = self.song()
        all_tracks = list(song.tracks)
        scope = [all_tracks[j] for j in sorted(scopes[k]) if j < len(all_tracks)]
        g = songs[k]["g"]
        out = []
        for v, track in enumerate(song.visible_tracks):
            if v != g and any(track == other for other in scope):
                out.append(v)
        return out

    def _mix_song(self):
        """The Mixer's song now: {"k", "n", "c", "g", "part", "parts", "win": visible indices on knobs 1-15}; None without songs."""
        k = self._mix_song_k()
        if k is None:
            return None
        try:
            x = self._songs()[k]
            mem = self._mix_song_tracks(k)
        except Exception as error:
            self.log_message(LOG_PREFIX + "mixer song: %r" % (error,))
            return None
        n = self.MIX_SONG_N
        parts = max(1, (len(mem) + n - 1) // n)
        kp = self.__dict__.get("_mix_kp")
        part = kp[1] if kp is not None and kp[0] == k else 0
        part = max(0, min(part, parts - 1))
        self._mix_kp = (k, part)
        return {"k": k, "n": x["n"], "c": x["c"], "g": x["g"], "part": part, "parts": parts,
                "win": mem[part * n:(part + 1) * n]}

    def _mix_song_next(self, ms, d):
        """Where a step d (+1 / -1) goes from the Mixer's song: (song, part), None at the end."""
        if 0 <= ms["part"] + d < ms["parts"]:
            return ms["k"], ms["part"] + d
        songs = self._songs()
        ks = sorted([j for j, x in enumerate(songs) if x["tracks"] or j == ms["k"]], key=lambda j: songs[j]["s0"])
        if ms["k"] not in ks:
            return None
        p = ks.index(ms["k"]) + d
        return (ks[p], 0) if 0 <= p < len(ks) else None

    def _mix_song_step(self, d):
        """(13 Dec, SeihQN) The next / previous song on the Mixer (a part first, for a song over 15 tracks): the square goes to that
        song's first row, the Mixer follows. False without songs or at the end."""
        ms = self._mix_song()
        if ms is None:
            return False
        to = self._mix_song_next(ms, 1 if d > 0 else -1)
        if to is None:
            return False
        k, part = to
        if k != ms["k"]:
            x = self._songs()[k]
            track = x["tracks"][0] if x["tracks"] else max(0, x["g"])
            self._clip_windows[PAGE_CLIPS][0] = x["s0"]
            self._clip_windows[PAGE_CLIPS][1] = track
            self._pos = [track, x["s0"]]  # the square's place: Scenes / Sections / Clips follow
        self._mix_kp = (k, part)
        self._refresh_mixer()
        self._update_session_box()
        ms = self._mix_song()
        if ms is not None:
            self.show_message(MSG_PREFIX + "Mixer - %s%s" % (ms["n"], " (%d/%d)" % (ms["part"] + 1, ms["parts"]) if ms["parts"] > 1 else ""))
        return True

    def _mix_lite_tile(self, track):
        """A neighbouring song's track as a Mixer tile (the tablet's slide shows it before Live switches)."""
        param = track.mixer_device.volume
        tile = {"t": track.name, "n": self._param_text(param), "f": self._fraction(param), "c": track.color,
                "m": 1 if track.mute else 0, "s": 1 if getattr(track, "solo", False) else 0, "p": "mute"}
        tile["kl"], tile["kv"], tile["kf"] = "Vol", tile["n"], tile["f"]
        tile["st"] = self._mx_stop_state(track)  # (13 Dec) double push = stop: the red square right of the ring
        try:
            clip, playing = self._track_clip_name(track)
            if clip:
                tile["cn"], tile["cp"] = clip, playing
        except Exception:
            pass
        return tile

    def _mix_song_state(self):
        """The tablet's Mixer song bar: {"n", "c", "k", "p", "np", "nb": [previous, next] = {"n", "c", "tiles"} or None}."""
        ms = self._mix_song()
        if ms is None:
            return None
        tracks = list(self.song().visible_tracks)
        out = {"n": ms["n"], "c": ms["c"], "k": ms["k"], "p": ms["part"], "np": ms["parts"], "nb": [None, None]}
        for side, d in ((0, -1), (1, 1)):
            to = self._mix_song_next(ms, d)
            if to is None:
                continue
            try:
                k, part = to
                x = self._songs()[k]
                mem = self._mix_song_tracks(k)
                n = self.MIX_SONG_N
                tiles = [None] * NUM_KNOBS
                for i, v in enumerate(mem[part * n:(part + 1) * n]):
                    tiles[i] = self._mix_lite_tile(tracks[v])
                if 0 <= x["g"] < len(tracks):
                    tiles[NUM_KNOBS - 1] = self._mix_lite_tile(tracks[x["g"]])
                out["nb"][side] = {"n": x["n"], "c": x["c"], "k": k, "p": part, "tiles": tiles}
            except Exception as error:
                self.log_message(LOG_PREFIX + "mixer song neighbour: %r" % (error,))
        return out

    def _on_volume_changed(self, index):
        """Volume moved (knob, mouse or automation): show it for a moment, then the level again."""
        entry = self._mix_slots.get(index)
        if entry is not None and self._page == PAGE_MIXER:
            self._touch(entry.track, entry.gain)
            if self._held[index]:  # turned while the push is held: no mute, no save on release
                try:
                    own = self._lv_script_vol.get(entry.track)
                    if own is None or abs(float(entry.gain.value) - own) > 1e-5:
                        self._turned_held[index] = True
                except Exception:
                    self._turned_held[index] = True
                if self._turned_held[index]:
                    hold = self.__dict__.get("_mx_hold", {}).get(index)
                    if hold is not None:
                        hold["moved"] = True  # (13 Dec) the volume moved while pushed (not the knob: it is unmapped while held)
            else:
                self._mx_pre_turn(index, entry)  # (13 Dec) a turn just before a push: undone if it was a slip
        if MIXER_METERS and self.song().is_playing:
            self._volume_token += 1
            self._volume_shown[index] = self._volume_token
            self.schedule_message(VOLUME_SHOW_TICKS, Notify(self._end_volume_show, index, self._volume_token))
        self._draw_ring(index, PAGE_MIXER)

    def _end_volume_show(self, index, token):
        if self._volume_shown.get(index) == token:  # no newer turn since
            del self._volume_shown[index]
            self._draw_ring(index, PAGE_MIXER)

    def _live_song_time_changed(self):
        """While Live plays: every new beat flips the mixer flash, and every
        1/METER_UPDATES_PER_BEAT beat the level rings are refreshed."""
        song = self.song()
        try:  # (3 Dec) the playing marks (and waiting rings) blink on the beat: first half of each beat on
            on = song.is_playing and (float(song.current_song_time) % 1.0) < 0.5
        except Exception:
            on = False
        if on != self.__dict__.get("_mark_on", False):
            self._mark_on = on
            self._draw_marks()
        self._auto_tick()  # (3 Dec) Shuffle / Evolve / FX drift of the playing section / scene
        if SCENE_SWAP and self.__dict__.get("_swap") is not None:
            self._swap_tick()  # (15 Dec, 2c) the A / B swap's next turn (on every page)
        if song.is_playing and self._ctl.beat_redraw():
            return  # the controller redrew its page screen on the beat (E16: flashes, the beat kept in step)
        if not song.is_playing or self._page != PAGE_MIXER:
            return
        time = song.current_song_time  # counted in beats
        step = int(time * METER_UPDATES_PER_BEAT)
        beat = int(time)
        changed = False
        if MIXER_METERS and step != self._meter_step:
            self._meter_step = step
            self._decay_meter_peaks()
            changed = True
        blink = CLIP_BLINK and self._bar_pos(time) < CLIP_BLINK_LENGTH  # (10 Dec) Live's own bars
        if blink != self._blink_on:
            self._blink_on = blink
            changed = True
        if changed:
            self._draw_mixer_colors()

    def _live_playing_changed(self):
        """Stopped: steady track colours. Playing: flashing starts on the next beat."""
        self._beat = -1
        self._meter_step = -1
        self._blink_on = False
        self._volume_shown = {}
        if self._page == PAGE_MIXER:
            self._draw_mixer_colors()

    def _draw_mixer_colors(self):
        """Redraw the mixer rings that change with time (flash and level).
        Unchanged rings are skipped by _draw_ring's cache."""
        for index in list(self._mix_slots):
            if not self._held[index]:
                self._draw_ring(index)

    def _mixer_solo_turn(self, index, value):
        """Mixer, push held + turn = solo / unsolo (13 Dec, SeihQN; was a double push since 27 Nov). It toggles on the first clear
        turn while pushed (more than MIXER_SLIP_CLICKS clicks, any direction), lands on the grid like the mute, and further
        turning is ignored until the release. A slip of MIXER_SLIP_CLICKS clicks or fewer still counts as the push (mute). The
        volume is unmapped while held, so the turn moves nothing; a slip just before the push is put back."""
        hold = self.__dict__.setdefault("_mx_hold", {}).setdefault(index, {"vol": None, "clicks": 0, "pre": 0, "moved": False})
        hold["clicks"] += value if value < 64 else 128 - value
        if hold["clicks"] + hold.get("pre", 0) <= MIXER_SLIP_CLICKS:
            return
        self._turned_held[index] = True
        done = self.__dict__.setdefault("_mixer_solo_done", {})
        if done.get(index):
            return  # one toggle per push: further turning is ignored until the release
        done[index] = True
        entry = self._mix_slots.get(index)
        if entry is None:
            return
        hold["solo"] = True
        self._mx_slip_back(entry, hold)  # the roll just before the push moved the fader: back where it was
        self._mixer_queue(index, entry.track, "solo", clicks=hold["clicks"] + hold.get("pre", 0))
        self._draw_ring(index)

    def _mixer_push_released(self, index, turned_held):
        """Mixer push: mute; a quick second push: the track's clip stops instead (13 Dec, SeihQN; was solo). The mute lands on
        Live's global Quantization, at the first grid point at least the double-push time away - so a second push can always
        still cancel it; the stop lands on Live's launch quantization (Live's own stop button). Push + turn = solo."""
        entry = self._mix_slots.get(index)
        hold = self.__dict__.get("_mx_hold", {}).pop(index, None)
        if entry is not None and not turned_held:
            self._mx_slip_back(entry, hold)  # (13 Dec) a slip moved the fader just before the push: back where it was
            self._mixer_queue(index, entry.track)
        elif entry is not None and hold is not None and hold.get("solo"):
            pass  # push + turn: the solo is queued (logged there)
        elif entry is not None:
            if hold is not None and hold.get("moved") and hold.get("clicks", 0) + hold.get("pre", 0) <= MIXER_SLIP_CLICKS:
                why = "the volume moved while held (automation / mouse)"
            else:
                why = "knob turned %d clicks while held (push + turn)" % ((hold or {}).get("clicks", 0) + (hold or {}).get("pre", 0))
            self._mx_note(entry.track, "push ignored: " + why)
        self._bind_knob(index)  # back to volume
        self._draw_ring(index)

    # ---------- (13 Dec, SeihQN: "four unmutes at once, nothing the next bar") mixer pushes in Live's log and the move log
    def _mx_note(self, track, text):
        line = "E16 mixer push %s: %s" % (getattr(track, "name", "?"), text)
        try:
            self.log_message(LOG_PREFIX + "%s, song %.2f" % (line, float(getattr(self.song(), "current_song_time", 0.0))))
        except Exception:
            pass
        self._mv(line)

    def _mx_bar_beat(self, beat):
        """Live's bar.beat of song beat `beat` (bars from 1, after time signature changes as Live counts them)."""
        try:
            song = self.song()
            num = float(getattr(song, "signature_numerator", 4) or 4)
            d = self._bar_shift()
            b = float(beat) - d
            bar = int(math.floor(b / num + 1e-9))
            beat_in = int(math.floor(b - bar * num + 1e-9)) + 1
            try:  # Live's own bar number now, plus the bars until then
                now_bar = int(math.floor((float(song.current_song_time) - d) / num + 1e-9))
                return "%d.%d" % (int(song.get_current_beats_song_time().bars) + bar - now_bar, beat_in)
            except Exception:
                return "%d.%d" % (bar + 1, beat_in)
        except Exception:
            return "?"

    def _mx_release_note(self, index, early):
        """A mixer push released without a mute: the long push saved the volume, or it was let go in between."""
        hold = self.__dict__.get("_mx_hold", {}).pop(index, None)
        entry = self._mix_slots.get(index)
        if entry is None:
            return
        try:
            held = int(round((time.time() - self._pressed_at[index]) * 1000))
        except Exception:
            held = -1
        if early:
            self._mx_note(entry.track, "push ignored: held %d ms (more than 1/4 of the %d ms long push, let go before it saved)"
                          % (held, self._setup["hold"]))
        elif self._default_saved and self._default_saved[0] == index:
            self._mx_note(entry.track, "long push (%d ms): volume saved as its default, no mute" % held)

    def _mx_hold_start(self, index):
        """The push went down: remember the volume, and a small turn just before it (the finger rolling the knob)."""
        entry = self._mix_slots.get(index)
        hold = {"vol": None, "clicks": 0, "pre": 0, "moved": False}
        try:
            hold["vol"] = float(entry.gain.value)
            pre = self.__dict__.get("_mx_pre", {}).pop(index, None)
            if pre and pre["track"] is entry.track and time.time() - pre["t"] <= MIXER_SLIP_PRE_S and pre["n"] <= MIXER_SLIP_CLICKS:
                hold["vol"], hold["pre"] = pre["from"], pre["n"]
        except Exception:
            pass
        self.__dict__.setdefault("_mx_hold", {})[index] = hold

    def _mx_pre_turn(self, index, entry):
        """Volume changed while not pushed: kept as a run of changes (where it started, how many), so a slip of a click or
        two right before a push can be undone."""
        try:
            now, v = time.time(), float(entry.gain.value)
        except Exception:
            return
        last = self.__dict__.setdefault("_mx_last_vol", {})
        pres = self.__dict__.setdefault("_mx_pre", {})
        prev = last.get(index)
        last[index] = (entry.track, v)
        if prev is None or prev[0] is not entry.track:
            pres.pop(index, None)
            return
        pre = pres.get(index)
        if pre is None or pre["track"] is not entry.track or now - pre["t"] > MIXER_SLIP_PRE_S:
            pre = {"track": entry.track, "from": prev[1], "n": 0}
            pres[index] = pre
        pre["t"], pre["n"] = now, pre["n"] + 1

    def _mx_slip_back(self, entry, hold):
        """A push that counted despite a slip: the fader goes back to where it was when the push started."""
        if not hold or hold.get("vol") is None or not (hold.get("clicks") or hold.get("pre")):
            return
        try:
            vol = entry.gain
            if int(getattr(vol, "automation_state", 0) or 0) != 0:
                return  # automated: never written by the script (Live would switch the automation off)
            if abs(float(vol.value) - hold["vol"]) > 1e-6:
                vol.value = hold["vol"]
                self._mx_note(entry.track, "slip of %d click(s): volume put back" % (hold.get("clicks", 0) + hold.get("pre", 0)))
        except Exception:
            pass

    MIXER_GRIDS = {"half": 0.5, "beat": 1.0}  # beats; "bar" = the time signature; "now" = after the double-push time

    # (1 Dec) Live's global Quantization (transport bar) -> beats; bars x the time signature; None = immediate
    LIVE_QUANT_BEATS = {1: ("bars", 8), 2: ("bars", 4), 3: ("bars", 2), 4: ("bars", 1), 5: ("beats", 2.0), 6: ("beats", 4.0 / 3),
                        7: ("beats", 1.0), 8: ("beats", 2.0 / 3), 9: ("beats", 0.5), 10: ("beats", 1.0 / 3), 11: ("beats", 0.25),
                        12: ("beats", 1.0 / 6), 13: ("beats", 0.125)}

    def _live_landing(self, wait):
        """(1 Dec) Seconds from now until a queued push lands: the next point of Live's global Quantization at least `wait`
        away (the double-push time), so the mixer, resets, FX and clip launches all land together. None / stopped: `wait`."""
        song = self.song()
        try:
            kind, size = self.LIVE_QUANT_BEATS.get(int(song.clip_trigger_quantization), (None, 0))
            if kind is None or not song.is_playing:
                return wait
            step = size * (float(getattr(song, "signature_numerator", 4) or 4) if kind == "bars" else 1.0)
            spb = 60.0 / max(20.0, float(song.tempo))
            beat = float(song.current_song_time)
            d = self._bar_shift()  # (10 Dec) Live's bar lines after time signature changes
            target = (math.floor((beat - d) / step + 1e-9) + 1) * step + d
            while (target - beat) * spb < wait:
                target += step
            return (target - beat) * spb
        except Exception:
            return wait

    def _mixer_landing(self, wait):
        """Seconds from now until the mute / solo lands: Live's global Quantization (1 Dec)."""
        return self._live_landing(wait)

    def _mixer_queue(self, index, track, kind="mute", clicks=0):
        """Queue a mute (push) or solo (push + turn) on the grid. A second push within the double-push time while the mute
        waits: the mute is cancelled and the track's clips stop instead (13 Dec, SeihQN)."""
        pending = self.__dict__.setdefault("_mx_pending", {})
        now, wait = time.time(), self._setup["double"] / 1000.0
        key = index if kind == "mute" else ("solo", index)
        old = pending.get(key)
        if kind == "mute" and old and old["track"] == track and now - old["t"] < wait:
            pending.pop(key, None)  # its timer finds nothing to land
            self._mx_note(track, "second push: stop instead, the queued %s is cancelled" % ("unmute" if track.mute else "mute"))
            self._mixer_stop(index, track)
            self._redraw()
            return
        if old and old["track"] == track:
            self._mx_note(track, "%s again: replaces the %s still waiting" % ("pushed" if kind == "mute" else "push + turn", old["kind"]))
        entry = {"track": track, "kind": kind, "t": now}
        pending[key] = entry
        delay = self._mixer_landing(wait)
        try:
            song = self.song()
            if song.is_playing:
                at = float(song.current_song_time) + delay * float(song.tempo) / 60.0
                where = "bar.beat %s" % self._mx_bar_beat(at)
            else:
                where = "Live stopped"
        except Exception:
            where = "?"
        if kind == "solo":
            what = "push + turn (%d clicks): %s" % (clicks, "unsolo" if getattr(track, "solo", False) else "solo")
        else:
            what = "unmute" if track.mute else "mute"
        self._mx_note(track, "%s queued, lands in %d ms (%s)" % (what, int(round(delay * 1000)), where))
        try:
            timer = Live.Base.Timer(callback=lambda: self._mixer_land(key, entry), interval=max(1, int(delay * 1000)), repeat=False)
            entry["timer"] = timer  # keep it alive
            timer.start()
        except Exception:
            self.schedule_message(max(1, int(round(delay * 10))), lambda: self._mixer_land(key, entry))
        self._redraw()

    def _mx_waiting(self, index, track):
        """(13 Dec) What waits for its grid point on this knob: "mute", "solo", "mute+solo" or None."""
        pending = self.__dict__.get("_mx_pending", {})
        kinds = [e["kind"] for e in (pending.get(index), pending.get(("solo", index))) if e and e["track"] == track]
        return "+".join(kinds) if kinds else None

    def _mx_stop_targets(self, track):
        """The tracks a Mixer double push stops: the track itself, or a group's (song group's) member clip tracks."""
        if getattr(track, "is_foldable", False):
            return [t for _, t in self._grp_leaves(track)]
        return [track]

    def _mx_stop_state(self, track):
        """For the tablet's stop square: 2 = a stop is queued (Live: fired_slot_index -2), 1 = a clip plays, 0 = nothing to stop."""
        out = 0
        for t in self._mx_stop_targets(track):
            try:
                if getattr(t, "fired_slot_index", -1) == -2:
                    return 2
                if getattr(t, "playing_slot_index", -1) >= 0 or getattr(t, "fired_slot_index", -1) >= 0:
                    out = 1
            except Exception:
                pass
        return out

    def _mixer_stop(self, index, track):
        """(13 Dec, SeihQN) Mixer double push: the track's clip stops - on Live's launch quantization, as Live's own stop button.
        A group (the song group on knob 16 too): all its members' clips stop."""
        targets = self._mx_stop_targets(track)
        playing = 0
        jobs = self.__dict__.get("_play_jobs", {})
        try:
            all_tracks = self._scene_all_tracks()
        except Exception:
            all_tracks = []
        for t in targets:
            try:
                if getattr(t, "playing_slot_index", -1) >= 0:
                    playing += 1
                t.stop_all_clips()
                ti = self._index_of(all_tracks, t)
                if ti >= 0:
                    jobs.pop(ti, None)  # (play modes) a clip in Passes / Part doesn't come back
            except Exception as error:
                self.log_message(LOG_PREFIX + "mixer stop %s: %r" % (getattr(t, "name", "?"), error))
        self._touch(track)
        group = getattr(track, "is_foldable", False)
        line = "E16 mixer stop %s%s" % (getattr(track, "name", "?"),
                                         " (group: %d tracks, %d playing)" % (len(targets), playing) if group else ("" if playing else " (nothing playing)"))
        try:
            self.log_message(LOG_PREFIX + "%s, song %.2f" % (line, float(getattr(self.song(), "current_song_time", 0.0))))
        except Exception:
            pass
        self._mv(line)
        self.show_message(MSG_PREFIX + "stop %s" % getattr(track, "name", "?"))

    def _mixer_land(self, index, entry):
        with self.component_guard():
            pending = self.__dict__.get("_mx_pending", {})
            if pending.get(index) is not entry:
                return
            del pending[index]
            track = entry["track"]
            try:
                if entry["kind"] == "solo":
                    track.solo = not track.solo
                    done = "soloed" if track.solo else "unsoloed"
                else:
                    track.mute = not track.mute
                    done = "muted" if track.mute else "unmuted"
                self._touch(track)
                self._mx_note(track, "landed: %s (at %s)" % (done, self._mv_pos()))
            except Exception as error:
                self.log_message(LOG_PREFIX + "mixer %s: %r" % (entry["kind"], error))
                self._mx_note(track, "landing failed: %r" % (error,))
            self._redraw()

    # ------------------------------------------------------------------ page 2: scenes

    def _shown_scenes(self):
        """The scenes on pushes 1-15, as a list of (push index, scene)."""
        scenes = list(self.song().scenes)
        start = self._scene_offset
        return list(enumerate(scenes[start:start + self._spp()]))

    def _live_scenes_changed(self):
        self._songs_memo = None  # (12 Dec) songs: looked up again
        self._queue_rebuild()

    def _live_selected_scene_changed(self):
        if self._page in (PAGE_SCENES,) + CLIP_PAGES:
            self._draw_all()

    def _refresh_scenes(self):
        """(Re)attach listeners to the scenes in the window, then redraw."""
        self._forget(self._scene_regs)
        count = len(self.song().scenes)
        last_offset = max(0, (count - 1) // self._spp() * self._spp())
        self._scene_offset = max(0, min(self._scene_offset, last_offset))
        # Any clip starting or stopping can change several scenes' state at once
        # (launching scene B stops scene A's clips), so redraw all scene rings.
        ring = Notify(self._schedule_scene_redraw)
        for index, scene in self._shown_scenes():
            try:
                self._observe(self._scene_regs, scene, "name", Notify(self._draw_labels, PAGE_SCENES))
                self._observe(self._scene_regs, scene, "color", ring)
                self._observe(self._scene_regs, scene, "is_triggered", ring)
                self._observe(self._scene_regs, scene, "is_triggered", Notify(self._on_scene_triggered, scene))
                for slot in scene.clip_slots:
                    self._watch_slot(self._scene_regs, slot, ring, Notify(self._queue_rebuild))
            except Exception as error:
                self.log_message(LOG_PREFIX + "could not watch scene %d: %r" % (self._scene_offset + index + 1, error))
        if self._page == PAGE_SCENES:
            self._redraw()

    def _watch_slot(self, regs, slot, ring, rebuild=None):
        """Redraw when a clip starts, stops or is launched: watch the slot AND
        its clip, as Live's own controller scripts do (a clip taken over by
        another scene's clip may only report the change on the clip)."""
        for target, kind in ((slot, "playing_status"), (slot, "is_triggered")):
            try:
                self._observe(regs, target, kind, ring)
            except Exception:
                pass
        try:
            if slot.has_clip:
                self._observe(regs, slot.clip, "playing_status", ring)
            if rebuild is not None:
                self._observe(regs, slot, "has_clip", rebuild)  # new clip: watch it too
        except Exception:
            pass

    def _schedule_scene_redraw(self):
        """Collapse the burst of clip events at a launch into one redraw, next tick."""
        if self._page != PAGE_SCENES or self._scene_redraw_pending:
            return
        self._scene_redraw_pending = True
        self.schedule_message(1, self._run_scene_redraw)

    def _run_scene_redraw(self):
        self._scene_redraw_pending = False
        if self._page == PAGE_SCENES:
            self._draw_all()

    def _scene_at(self, index):
        position = self._scene_offset + index
        scenes = self.song().scenes
        return scenes[position] if index < self._spp() and position < len(scenes) else None

    def _scene_ring_state(self, index):
        if index == PAGE_KEY:
            return (index, RING_STOP, 16383, False)  # push 16: stop all clips
        scene = self._scene_at(index)
        if scene is None:
            return (index, RGB_DARK, 0, False)
        if RING_LANGUAGE:
            return self._rl_scene(index, scene)  # (15 Dec, 1) playing: alternates with full green, as on Scenes
        return (index, self._scene_color(scene), 16383, False, self._track_marks(None, self._scene_playing(scene)))

    # ------------------------------------------------------------------ scene firing settings
    def _scene_knob(self, index):
        """The scene on this knob (Grid: the right column; Scenes page: knobs 1-15), else None."""
        try:
            if self._page == PAGE_SCENES:
                return self._scene_at(index) if index != PAGE_KEY else None
            if self._page in CLIP_PAGES:
                kind, target = self._clip_target(index)
                return target if kind == "scene" else None
        except Exception:
            pass
        return None

    def _scene_pos(self, scene):
        try:
            return list(self.song().scenes).index(scene)
        except Exception:
            return -1

    # (13 Dec, cfgsave) Live keeps no data on a Scene: scene.set_data raises (or is not saved) and an .als has no
    # ViewData on <Scene>. So a scene's settings (current SCENECUR_KEY and saved SCENECFG_KEY) live in the Song's data:
    # {"<position>": {...}, "_layout": ["name|colour" of every scene when it was written]}. On reading, the old layout
    # is lined up with the scenes as they are now (difflib), so the settings follow their scenes when scenes are
    # inserted, deleted or renamed in place (four "Var" scenes alike stay apart). An older store without "_layout"
    # is read by position, as before. Sections keep their own store (Section.get_data / set_data).
    @staticmethod
    def _scene_base(scene):
        return "%s|%s" % ((getattr(scene, "name", "") or "").strip(), getattr(scene, "color", 0))

    def _scene_store_map(self, store):
        """{old position: position now} for the store's entries."""
        import difflib
        now = [self._scene_base(sc) for sc in list(self.song().scenes)]
        old = store.get("_layout")
        keys = [k for k in store if k != "_layout" and str(k).isdigit()]
        if not isinstance(old, list):
            return dict((int(k), int(k)) for k in keys if int(k) < len(now))
        out = {}
        for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, old, now, autojunk=False).get_opcodes():
            if tag == "equal" or (tag == "replace" and i2 - i1 == j2 - j1):
                for d in range(i2 - i1):
                    out[i1 + d] = j1 + d  # the same scene (or renamed / recoloured in place)
        return out

    def _scene_store_get(self, scene, key):
        if isinstance(scene, Section):
            return scene.get_data(key, None)
        try:
            store = self.song().get_data(key, None)
        except Exception:
            store = None
        if isinstance(store, dict) and store:
            pos = self._scene_pos(scene)
            for old, new in self._scene_store_map(store).items():
                if new == pos and isinstance(store.get(str(old)), dict):
                    return store[str(old)]
            return None
        try:
            return scene.get_data(key, None)  # (a Song without data: the fake Live)
        except Exception:
            return None

    def _scene_store_put(self, scene, key, data):
        """data None / {}: the entry goes. Every entry is re-keyed to where its scene is now."""
        if isinstance(scene, Section):
            scene.set_data(key, data if data else {})
            return
        song = self.song()
        store = song.get_data(key, None)
        store = store if isinstance(store, dict) else {}
        pos = self._scene_pos(scene)
        new = {}
        for old, now in self._scene_store_map(store).items():
            entry = store.get(str(old))
            if isinstance(entry, dict) and now != pos:
                new[str(now)] = entry
        if data and pos >= 0:
            new[str(pos)] = dict(data)
        new["_layout"] = [self._scene_base(sc) for sc in list(song.scenes)]
        song.set_data(key, new)

    def _legato_local_once(self):
        """(5 Dec, SeihQN) "all scenes to standard Local legato": once per set, every scene's saved and current Legato -> Local,
        the Default preset too. Local is the default from now on (scenes without saved settings follow it)."""
        if self.__dict__.get("_legato_local_done"):
            return
        self._legato_local_done = True
        song = self.song()
        try:
            if song.get_data(LEGATO_LOCAL_KEY, None):
                return
        except Exception:
            return
        changed, backup = 0, []
        for scene in list(song.scenes):
            for key in (SCENECFG_KEY, SCENECUR_KEY):
                try:
                    data = scene.get_data(key, None)
                    if isinstance(data, dict) and "legato" in data and int(data["legato"]) != 0:
                        backup.append([self._scene_pos(scene), key, int(data["legato"])])  # what it was, to undo
                        data = dict(data)
                        if key == SCENECFG_KEY:
                            data["legato"] = 0
                        else:
                            data.pop("legato")  # the current choice: back to the saved (Local)
                        scene.set_data(key, data)
                        changed += 1
                except Exception:
                    pass
        try:
            allcfg = song.get_data(SCENECFG_KEY, None)  # (the set-wide fallback store)
            if isinstance(allcfg, dict):
                allcfg = dict((k, (dict(v, legato=0) if isinstance(v, dict) and "legato" in v else v)) for k, v in allcfg.items())
                song.set_data(SCENECFG_KEY, allcfg)
            presets = song.get_data(PRESET_KEY, None)
            if isinstance(presets, list) and presets and isinstance(presets[0], dict) and int(presets[0].get("legato", 0)) != 0:
                presets = list(presets)
                presets[0] = dict(presets[0], legato=0)  # the Default preset = the defaults
                song.set_data(PRESET_KEY, presets)
        except Exception:
            pass
        self.__dict__["_scene_cfg_cache"] = {}
        for scene in list(self._scene_pending.keys()):
            self._scene_pending[scene].pop("legato", None)
        try:
            song.set_data(LEGATO_LOCAL_KEY, {"done": 1, "before": backup})  # the old values kept in the set (undo)
        except Exception:
            pass
        self.log_message(LOG_PREFIX + "legato: every scene set to Local (%d stored settings changed)" % changed)

    def _scenes_local_once(self):
        """(9 Dec, SeihQN: "the clips on their own watch ... the default for the scenes page") every scene's Clock to Local,
        once per set (saved and current choices; sections keep theirs - they're stored apart); the old values kept."""
        if self.__dict__.get("_local_done"):
            return
        self._local_done = True
        song = self.song()
        try:
            if song.get_data(SCENES_LOCAL_KEY, None):
                return
        except Exception:
            return
        if SCENE_CLOCK_DEFAULT != 0:  # (13 Dec) the scene default is no longer Local: never force Local (or anything) here;
            try:                      # stored values change only through the scene_settings job (preview first)
                song.set_data(SCENES_LOCAL_KEY, {"done": 1, "old": [], "skipped": "13 Dec scene defaults"})
            except Exception:
                pass
            return
        backup, changed = [], 0
        for scene in list(song.scenes):
            for key in (SCENECFG_KEY, SCENECUR_KEY):
                try:
                    data = scene.get_data(key, None)
                    if isinstance(data, dict) and "legato" in data and int(data["legato"]) != SCENE_CLOCK_DEFAULT:
                        backup.append([self._scene_pos(scene), key, int(data["legato"])])
                        scene.set_data(key, dict(data, legato=SCENE_CLOCK_DEFAULT))
                        changed += 1
                except Exception:
                    pass
        try:
            for key in (SCENECFG_KEY, SCENECUR_KEY):  # (13 Dec) SCENECUR_KEY: the scenes' current settings, in the Song's data now
                allcfg = song.get_data(key, None)
                if isinstance(allcfg, dict):
                    song.set_data(key, dict((k, (dict(v, legato=SCENE_CLOCK_DEFAULT) if isinstance(v, dict) and "legato" in v else v))
                                            for k, v in allcfg.items()))
        except Exception:
            pass
        for sc, cur in list(self.__dict__.get("_scene_pending", {}).items()):
            if not isinstance(sc, Section) and isinstance(cur, dict) and "legato" in cur:
                cur["legato"] = SCENE_CLOCK_DEFAULT
        self.__dict__.setdefault("_scene_cfg_cache", {}).clear()
        try:
            song.set_data(SCENES_LOCAL_KEY, {"done": 1, "old": backup})
        except Exception:
            pass
        self.log_message(LOG_PREFIX + "scenes: Clock Local for every scene (%d settings changed; sections unchanged)" % changed)

    def _clock_once(self):
        """(6 Dec, SeihQN) Legato became Clock (Local / Scene / Section); every scene to Section once - the old Legato
        Local (5 Dec), On and Phrase alike - the Default and Smooth switch presets too; the old values kept in the set."""
        if self.__dict__.get("_clock_done"):
            return
        self._clock_done = True
        song = self.song()
        try:
            if song.get_data(CLOCK_KEY, None):
                return
        except Exception:
            return
        backup, changed = [], 0
        for scene in list(song.scenes):
            for key in (SCENECFG_KEY, SCENECUR_KEY):
                try:
                    data = scene.get_data(key, None)
                    if isinstance(data, dict) and "legato" in data and int(data["legato"]) != 2:
                        backup.append([self._scene_pos(scene), key, int(data["legato"])])
                        data = dict(data, legato=2)
                        scene.set_data(key, data)
                        changed += 1
                except Exception:
                    pass
        try:
            allcfg = song.get_data(SCENECFG_KEY, None)
            if isinstance(allcfg, dict):
                song.set_data(SCENECFG_KEY, dict((k, (dict(v, legato=2) if isinstance(v, dict) and "legato" in v else v)) for k, v in allcfg.items()))
            presets = song.get_data(PRESET_KEY, None)
            if isinstance(presets, list):
                presets = list(presets)
                for k, p_ in enumerate(presets):
                    if isinstance(p_, dict) and "legato" in p_ and (k == 0 or int(p_["legato"]) == 1):
                        presets[k] = dict(p_, legato=2)  # Default, and Legato On (Smooth switch) -> Section
                song.set_data(PRESET_KEY, presets)
        except Exception:
            pass
        self.__dict__["_scene_cfg_cache"] = {}
        for scene in list(self._scene_pending.keys()):
            if "legato" in self._scene_pending[scene]:
                self._scene_pending[scene]["legato"] = 2
        try:
            song.set_data(CLOCK_KEY, {"done": 1, "before": backup})
        except Exception:
            pass
        self.log_message(LOG_PREFIX + "clock: every scene on Section (%d stored settings changed)" % changed)

    def _scene_cfg_saved(self, scene, raw=False):
        """The scene's saved launch settings (in the set), else the defaults (read once, then kept).
        (15 Dec) raw = as stored; else Push as it acts (push_migrate)."""
        if not raw:
            return push_migrate(self._scene_cfg_saved(scene, raw=True), scene)
        self._clock_once()  # (6 Dec) replaces the 5 Dec "every scene to Local" step
        self._scenes_local_once()  # (9 Dec, SeihQN) scenes (not sections): Clock Local, once
        cache = self.__dict__.setdefault("_scene_cfg_cache", {})
        if scene in cache:
            cfg = dict(cache[scene])
            cfg["trk"] = dict(cfg.get("trk") or {})
            return cfg
        cfg = kind_defaults(scene)  # (13 Dec) a scene from the Scenes page: its own Start / Push defaults
        cfg["trk"] = {}
        data = None
        try:
            data = self._scene_store_get(scene, SCENECFG_KEY)  # (13 Dec) in the Song's data (Live keeps none on a Scene)
        except Exception:
            data = None
        if isinstance(data, dict):
            if int(data.get("v", 0) or 0) < 2:  # (29 Nov) settings saved before the launch settings page: translate
                data = dict(data)
                data["quant"] = {0: 0, 1: 1, 2: 3, 3: 4, 4: 5, 5: 6, 6: 7}.get(int(data.get("quant", 0)), 0)
                data["again"] = 1 if int(data.get("again", 0)) == 3 else 0
                data["others"] = 2 if int(data.get("layer", 0)) else 0  # "layer" was: only the scene's clips (= Others: keep)
                data["layer"] = 0
            data = auto_upgrade(fxt_upgrade(data))  # (30 Nov / 1 Dec) FX timing got new options; (4 Dec) while playing
            for key in SCENE_CFG_KEYS:
                if key in data:
                    try:
                        top = AGAIN_MIX + 1 if key == "again" else self._scene_cfg_count(key)  # (15 Dec) Push 7 / 8 survive a rollback (push_migrate)
                        cfg[key] = max(0, min(top - 1, int(data[key])))
                    except Exception:
                        pass
            if isinstance(data.get("trk"), dict):
                cfg["trk"] = dict((str(k), int(v)) for k, v in data["trk"].items() if int(v) in (1, 2))
        cache[scene] = dict(cfg)
        if scene not in self._scene_pending:  # (30 Nov) the current choices, as left last time
            try:
                cur = self._scene_store_get(scene, SCENECUR_KEY)  # (13 Dec) was scene.get_data: never saved by Live
                if isinstance(cur, dict) and cur:
                    cur = auto_upgrade(fxt_upgrade(cur))
                    self._scene_pending[scene] = dict((k, (dict(v) if k == "trk" else int(v))) for k, v in cur.items()
                                                      if k in SCENE_CFG_KEYS or k == "trk")
            except Exception:
                pass
        cfg["trk"] = dict(cfg["trk"])
        return cfg

    def _scene_cfg_store(self, scene, cfg):
        cfg = push_store_form(cfg, scene)  # (15 Dec) PUSH_MERGE: written so it reads back the same (old pairs untouched)
        data = dict((key, int(cfg[key])) for key in SCENE_CFG_KEYS)
        data["trk"] = dict(cfg.get("trk") or {})
        data["v"] = SCENE_DATA_V
        self.__dict__.setdefault("_scene_cfg_cache", {}).pop(scene, None)
        try:
            self._scene_store_put(scene, SCENECFG_KEY, data)  # (13 Dec) the Song's data: what Live saves
            return True
        except Exception:
            pass
        try:
            scene.set_data(SCENECFG_KEY, data)  # (a Song without data: older Lives / the fake Live)
            return True
        except Exception as error:
            self.log_message(LOG_PREFIX + "could not save the scene settings: %r" % (error,))
            return False

    def _scene_cfg(self, scene):
        """What the next push on this scene uses: the saved settings with unsaved choices on top.
        (15 Dec, PUSH_MERGE) a Push chosen now counts as chosen; otherwise push_migrate on the whole."""
        cfg = self._scene_cfg_saved(scene, raw=True)  # (first: it reads the current choices from the set the first time)
        pending = self._scene_pending.get(scene, {})
        cfg.update(pending)
        if "again" not in pending or not PUSH_MERGE:
            push_migrate(cfg, scene)
        cfg["trk"] = dict(cfg.get("trk") or {})
        return cfg

    @staticmethod
    def _scene_cfg_count(key):
        if key in CONT_MAX:
            return CONT_MAX[key] + 1
        return len(SCENE_CFG_OPTIONS[key])

    @staticmethod
    def _scene_cfg_text(key, value):
        if key in CONT_MAX:
            return str(int(value))
        options = SCENE_CFG_OPTIONS[key]
        return options[max(0, min(len(options) - 1, int(value)))]

    @staticmethod
    def _track_key(track):
        return (getattr(track, "name", "") or "").strip()

    def _scene_pending_store(self, scene):
        try:
            cur = dict(self._scene_pending.get(scene, {}))
            if cur:
                cur["v"] = SCENE_DATA_V
        except Exception:
            return
        try:
            self._scene_store_put(scene, SCENECUR_KEY, cur)  # (13 Dec) was scene.set_data: Live never saved it
            return
        except Exception as error:
            self.log_message(LOG_PREFIX + "could not keep the scene's current settings: %r" % (error,))
        try:
            scene.set_data(SCENECUR_KEY, cur)
        except Exception:
            pass

    def _scene_pending_clean(self, scene):
        """Current choices that equal the saved ones are no choices (and the rest is kept in the set)."""
        pending = self._scene_pending.get(scene)
        if pending is None:
            self._scene_pending_store(scene)
            return
        saved = self._scene_cfg_saved(scene)
        for key in list(pending):
            if pending[key] == saved.get(key):
                del pending[key]
        if not pending:
            self._scene_pending.pop(scene, None)
        self._scene_pending_store(scene)

    def _scene_cfg_set(self, scene, key, value, track=None):
        """One launch setting (or one track's stop / keep): not saved until a long push; used for the next
        launch, then the saved one counts again."""
        cfg = self._scene_cfg(scene)
        pending = self._scene_pending.setdefault(scene, {})
        if key == "trk":
            trk = dict(cfg["trk"])
            name = self._track_key(track)
            if value:
                trk[name] = int(value)
            else:
                trk.pop(name, None)
            pending["trk"] = trk
        else:
            pending[key] = max(0, min(self._scene_cfg_count(key) - 1, int(value)))
        self._scene_pending_clean(scene)

    def _scene_cfg_save(self, scene, key=None, track=None):
        """Long push: this setting (key None: all of them) becomes the saved one."""
        cfg, saved = self._scene_cfg(scene), self._scene_cfg_saved(scene)
        if key is None:
            saved = cfg
        elif key == "trk":
            name = self._track_key(track)
            value = cfg["trk"].get(name, 0)
            if value:
                saved["trk"][name] = value
            else:
                saved["trk"].pop(name, None)
        else:
            saved[key] = cfg[key]
        if not self._scene_cfg_store(scene, saved):
            return False
        self._scene_pending_clean(scene)
        return True

    def _scene_cfg_turn(self, index, value):
        """Turning a scene knob: its Timing (until it fires or is saved)."""
        scene = self._scene_knob(index)
        if scene is None:
            return
        d = self._sb_step(index, value)
        if not d:
            return
        new = self._scene_cfg(scene)["quant"] + d
        self._scene_cfg_set(scene, "quant", new)
        self.show_message(MSG_PREFIX + "%s - Timing: %s" % (scene.name, self._scene_cfg_text("quant", self._scene_cfg(scene)["quant"])))
        self._draw_labels()

    def _cont_step(self, index, value):
        """(4 Dec) Continuous settings: 1 per click, faster turns bigger steps."""
        now = time.time()
        last = self.__dict__.setdefault("_cont_last", {}).get(index, 0)
        self._cont_last[index] = now
        dt = now - last
        size = 5 if dt < 0.025 else 2 if dt < 0.06 else 1
        return size if value < 64 else -size

    def _rscope_step(self, d):
        """(8 Dec) Reset all's scope one on / back (push + turn on its tile), in RSCOPE_ORDER."""
        cur = self._rscope()
        i = RSCOPE_ORDER.index(cur) if cur in RSCOPE_ORDER else RSCOPE_ORDER.index(RSCOPE_DEFAULT)
        v = RSCOPE_ORDER[max(0, min(len(RSCOPE_ORDER) - 1, i + d))]
        if v == cur:
            return
        self._rscope_v = v
        try:
            self.song().set_data(RSCOPE_KEY2, v)
        except Exception as error:
            self.log_message(LOG_PREFIX + "reset scope: %r" % (error,))
        self.show_message(MSG_PREFIX + "Reset all acts on: %s" % RSCOPE_NAMES[v])

    def _mutes_back(self):
        """(8 Dec) Reset all with Mute/Solo: every track's mute and solo back to how the set started (MUTE0_KEY)."""
        changed = 0
        for track, muted in list(self._mute_baseline.items()):
            try:
                if bool(track.mute) != muted:
                    track.mute = muted
                    changed += 1
                solo = self._solo_baseline.get(track)
                if solo is not None and bool(track.solo) != solo:
                    track.solo = solo
                    changed += 1
            except Exception:
                pass
        if self.__dict__.get("_frz_muted"):
            self._frz_muted = []  # (Freeze no longer owns any mute)
        self.log_message(LOG_PREFIX + "reset all: mutes and solos back to the start (%d changed)" % changed)

    def _sbr_queue(self, scene):
        """(5 Dec) Reset all: waits for its Countdown (at least the double-push time, so a second push can still step the
        scope instead); FX timing: Immediate = at once, Glide in = FX drift glides back over the countdown, Jump = at it."""
        wait = self._setup["double"] / 1000.0
        begin, glide = self._reset_timing("sbreset", wait)
        entry = {"scene": scene, "keys": tuple(self._rscope_keys()), "glide": glide, "main": self._rscope() in RSCOPE_MAIN,
                 "mutes": self._rscope() in RSCOPE_MUTES}
        self._sbr_pending = entry
        def land():
            with self.component_guard():
                if entry.get("cancel") or self.__dict__.get("_sbr_pending") is not entry:
                    return
                self._sbr_pending = None
                if SCENE_SWAP:
                    self._swap_end("Reset all")  # (15 Dec, 2c) a scene / section Reset all ends the A / B swap
                self._drift_back_beats = glide  # how the effects come back (None = one bar)
                for key in entry["keys"]:
                    self._scene_cfg_set(entry["scene"], key, scene_default(entry["scene"], key))
                if entry["main"]:  # (5 Dec) + Main FX: its reset as on that page (every track and Main to the start), with this FX timing
                    page, keep = self._page, self.__dict__.get("_rs_glide")
                    self._page, self._rs_glide = PAGE_MASTER, glide
                    try:
                        self._fx_full_reset(start=True)
                    except Exception as error:
                        self.log_message(LOG_PREFIX + "reset all + Main FX: %r" % (error,))
                    finally:
                        self._page, self._rs_glide = page, keep
                if entry.get("mutes"):  # (8 Dec, SeihQN) + every mute and solo back to how the set started
                    try:
                        self._mutes_back()
                    except Exception as error:
                        self.log_message(LOG_PREFIX + "reset all + mute / solo: %r" % (error,))
                self.show_message(MSG_PREFIX + "%s - settings back to default" % getattr(entry["scene"], "name", ""))
                if self._sb is not None:
                    self._sb_refresh()
        self._later(begin, land, key="sbreset")
        self._sb_refresh()

    def _rscope(self):
        v = self.__dict__.get("_rscope_v")
        if v is None:
            try:
                song = self.song()
                v = song.get_data(RSCOPE_KEY2, None)
                if v is None:
                    old = song.get_data(RSCOPE_KEY, None)
                    v = RSCOPE_DEFAULT if old is None else {0: 0, 1: 1, 2: 3}.get(int(old), RSCOPE_DEFAULT)  # (the old 3 scopes)
                v = int(v)
                if v == 1 and not song.get_data(RSCOPE_MOVE_KEY, None):  # (6 Dec) the old default once moved to the new one
                    v = RSCOPE_DEFAULT
                    song.set_data(RSCOPE_KEY2, v)
                    self.log_message(LOG_PREFIX + "Reset all now acts on: %s (the new default)" % RSCOPE_NAMES[v])
                song.set_data(RSCOPE_MOVE_KEY, 1)
            except Exception:
                v = RSCOPE_DEFAULT
            v = v if 0 <= v < len(RSCOPE_NAMES) else RSCOPE_DEFAULT
            self._rscope_v = v
        return v

    def _rscope_keys(self):
        keys = RSCOPE_KEYS[self._rscope()]
        if keys and PUSH_MERGE:
            keys = tuple(k for k in keys if k != "layer")  # (15 Dec) Clip start is part of Push now: a Start reset leaves it
        return keys or SCENE_CFG_KEYS

    def _sb_step(self, index, value):
        """Clicks to steps for the settings knobs (0 = not yet)."""
        d = 1 if value < 64 else -1
        acc = self._scene_cfg_acc.get(index, 0)
        acc = (acc if acc * d > 0 else 0) + d
        if abs(acc) < self._scroll_steps():
            self._scene_cfg_acc[index] = acc
            return 0
        self._scene_cfg_acc[index] = 0
        return d

    def _scene_push_kind(self, scene):
        if scene is None:
            return None
        if self._scene_playing(scene):
            cfg = self._scene_cfg(scene)
            mode = push_layer(cfg)
            if mode == 1 and self._scene_layer_rest(scene):
                return ("launch", "Next clip")
            if PUSH_MERGE and mode == 1:
                return None  # (15 Dec) One per push, all playing: a push does nothing
            if PUSH_MERGE and mode == 2:
                return ("next", "Mix")
            what = self._scene_cfg_text("again", cfg["again"])
            return {"Restart": ("again", "Again"), "Restart in place": ("again", "Again"), "Nothing": None}.get(what, ("next", what))
        return ("launch", "Launch")

    def _scene_tracks_playing(self, scene):
        """The tracks whose clip in this scene is playing (or about to)."""
        out = []
        tracks = list(self.song().tracks)
        for i, slot in enumerate(scene.clip_slots):
            if i < len(tracks) and slot.has_clip and (slot_playing(slot) or slot_triggered(slot)):
                out.append(tracks[i])
        return out

    def _scene_all_tracks(self):
        song = self.song()
        return list(getattr(song, "tracks", None) or song.visible_tracks)

    def _scene_clip_tracks(self, scene):
        """The tracks with a clip in this scene (not group tracks)."""
        tracks = self._scene_all_tracks()
        scope = self._scene_scope(scene)  # (12 Dec) songs: only its own song's tracks
        out = []
        for i, slot in enumerate(scene.clip_slots):
            if i < len(tracks) and slot.has_clip and not getattr(tracks[i], "is_foldable", False) and (scope is None or i in scope):
                out.append(tracks[i])
        return out

    def _scene_random_pick(self, scene):
        """(2 Dec) Clip start Random: (start these, stop these, first push). Not playing: one random clip starts.
        Playing: add / toggle / remove one clip (RANDOM_MOVES %); a move that can't happen is drawn again among the
        others; the last playing clip is never stopped."""
        tracks = self._scene_all_tracks()
        scope = self._scene_scope(scene)  # (12 Dec) songs: only its own song's tracks
        clips = [slot for i, slot in enumerate(scene.clip_slots)
                 if slot.has_clip and not (i < len(tracks) and getattr(tracks[i], "is_foldable", False)) and (scope is None or i in scope)]
        if not clips:
            return [], [], True
        on = [slot for slot in clips if slot_playing(slot) or slot_triggered(slot)]
        off = [slot for slot in clips if slot not in on]
        if not on:
            return [random.choice(clips)], [], True
        moves = []
        for name, weight in RANDOM_MOVES:
            if name == "add" and off:
                moves.append((name, weight))
            elif name == "remove" and len(on) > 1:
                moves.append((name, weight))
            elif name == "toggle" and (off or len(on) > 1):
                moves.append((name, weight))
        if not moves:
            return [], [], False
        roll = random.uniform(0, sum(w for _, w in moves))
        for name, weight in moves:
            roll -= weight
            if roll <= 0:
                break
        if name == "toggle":
            pick = random.choice(off + (on if len(on) > 1 else []))
            name = "add" if pick in off else "remove"
        else:
            pick = random.choice(off if name == "add" else on)
        self._scene_dbg("random %s: %s" % (name, getattr(pick.clip, "name", "?")), scene)
        self.show_message(MSG_PREFIX + "%s - random %s: %s" % (scene.name, "+" if name == "add" else "-", getattr(pick.clip, "name", "")))
        return ([pick], [], False) if name == "add" else ([], [pick], False)

    def _scene_layer_rest(self, scene):
        """Layer: the scene's clips that don't play yet, left to right."""
        tracks = self._scene_all_tracks()
        out = []
        for i, slot in enumerate(scene.clip_slots):
            if i < len(tracks) and getattr(tracks[i], "is_foldable", False):
                continue
            if slot.has_clip and not (slot_playing(slot) or slot_triggered(slot)):
                out.append(slot)
        return out

    def _push_look(self, scene, cfg):
        """(15 Dec) What the push symbol on a scene tile / the fire tile shows: "ag" = the PUSH_SYMS key of what the next push
        does (One per push: "serial" while clips are still to start, then "nothing"; Adds, swaps, removes: "mix").
        Without PUSH_MERGE: as before (Clip start Random "mix", Serial "ser" 1 / 2 over the Push symbol)."""
        mode = push_layer(cfg)
        if PUSH_MERGE:
            if mode == 1:
                rest = not self._scene_playing(scene) or self._scene_layer_rest(scene)
                return {"ag": "serial" if rest else "nothing", "ser": 0}
            return {"ag": AGAIN_KEYS[cfg["again"]], "ser": 0}
        if mode == 2:
            return {"ag": "mix", "ser": 0}  # (2 Dec) Random: a push changes the mix (its own symbol in the ring)
        if mode:
            return {"ag": AGAIN_KEYS[cfg["again"]],  # serial: clips still to start (1) / all playing (2)
                    "ser": 1 if (not self._scene_playing(scene) or self._scene_layer_rest(scene)) else 2}
        return {"ag": AGAIN_KEYS[cfg["again"]], "ser": 0}

    def _scene_tile_extra(self, tile, scene, index):
        """Scene tiles: turn = Timing (amber = not saved yet), the hold marks, the launch settings."""
        if SCENE_SWAP and self._swap_has(scene):
            tile["swap"] = 1  # (15 Dec, 2c) one of the two scenes of the A / B swap (the waiting one also has "fired")
            sw = self.__dict__.get("_swap") or {}
            if sw.get("next") == scene and (scene in self._scene_waits or any(sl.has_clip and slot_triggered(sl) for sl in scene.clip_slots)):
                tile["fired"] = 1  # its turn waits (launched clip by clip: Live's scene isn't "triggered" itself)
        if tile.get("play"):   # (1 Dec) the playing progress, as on clip tiles: the scene's longest playing clip (its phrase)
            try:
                best, size = None, -1.0
                for slot in scene.clip_slots:
                    if slot.has_clip and slot_playing(slot):
                        clip = slot.clip
                        length = (clip.loop_end - clip.loop_start) if getattr(clip, "looping", True) else (clip.end_marker - clip.start_marker)
                        if length > size:
                            best, size = slot, length
                if best is not None:
                    tile["f"], tile["v"] = self._slot_progress(best)
                    tile["len"] = self._clip_length_text(best.clip)
            except Exception:
                pass
        if CLOCK_MARKS and not tile.get("play"):
            try:
                tracks_ = self._scene_all_tracks()
                fw = self._ck_best_waiting([(tracks_[i] if i < len(tracks_) else None, sl) for i, sl in enumerate(scene.clip_slots)])
                if fw is not None:
                    tile["fw"] = fw  # (15 Dec, 2b) waiting: where its longest waiting clip comes in
            except Exception:
                pass
        cfg = self._scene_cfg(scene)
        tile["cfk"] = SCENE_CFG_NAMES["quant"]
        tile["ag"] = AGAIN_KEYS[cfg["again"]]  # (30 Nov) the ring shows what a push on it while it plays does
        tile["cfg"] = dict((k, cfg[k]) for k in ("others", "legato", "layer", "fx", "fxt", "fxl", "shuf", "evolve", "drift", "unsync")
                           if not (PUSH_MERGE and k == "layer"))  # (5 Dec) the summary left of the ring; (15 Dec) no Clip start under PUSH_MERGE
        if CLOCK_SELECTOR:
            tile["cfg"]["legato"] = self._start_of(scene, cfg)  # (15 Dec) where its launch by hand starts: the selector's word
        if isinstance(scene, Section):
            tile["cfg"]["sec"] = 1  # (a scene has no pools: no Clip shuffle place)
        look = self._push_look(scene, cfg)  # (15 Dec) the push symbol: "ag" (+ "ser" without PUSH_MERGE)
        tile["ag"] = look["ag"]
        if look["ser"]:
            tile["ser"] = look["ser"]
        tile["cfv"] = self._scene_cfg_text("quant", cfg["quant"])
        top = float(self._scene_cfg_count("quant") - 1)
        tile["cff"] = cfg["quant"] / top  # the ring: where Timing stands
        saved = self._scene_cfg_saved(scene)["quant"]
        if saved != cfg["quant"]:
            tile["cfd"] = saved / top  # the saved Timing (amber tick)
        if self._scene_pending.get(scene):
            tile["cfp"] = 1  # something not saved yet
        if self._page in SB_PAGES:
            tile["sbk"] = 1  # push + turn: the launch settings (left of the name)
            if self._sb_arm.get(index, 0) > 0 and self._held[index]:
                tile["arm"] = 1
            if self._sb is not None and self._sb.get("scene") == scene:
                tile["sbo"] = 1
        if scene in self._scene_waits:
            tile["q"] = 1  # waiting for its 16 / 32 bars
        self._hold_marks(tile, index)

    def _scene_dbg(self, what, scene=None):
        """(30 Nov, temporary) what a scene push did, for the log."""
        try:
            song = self.song()
            text = LOG_PREFIX + "scene dbg %s - song %.2f quant %s" % (what, float(song.current_song_time), song.clip_trigger_quantization)
            if scene is not None:
                cells = []
                for i, slot in enumerate(scene.clip_slots):
                    if slot.has_clip:
                        clip = slot.clip
                        cells.append("%d:%s%s q%s" % (i, "P" if clip.is_playing else "-", "T" if clip.is_triggered else "-",
                                                      getattr(clip, "launch_quantization", "?")))
                text += " | %s | %s" % (scene.name, " ".join(cells))
            playing = []  # (2 Dec, temporary) what each track plays right now (scene number: clip), to compare with the launch
            for track in list(song.tracks)[:16]:
                k = getattr(track, "playing_slot_index", -1)
                if k is not None and k >= 0:
                    try:
                        playing.append("%s=%d:%s" % (track.name[:10], k + 1, track.clip_slots[k].clip.name[:14]))
                    except Exception:
                        pass
            text += " | now: " + (", ".join(playing) or "nothing")
            self.log_message(text)
        except Exception as error:
            self.log_message(LOG_PREFIX + "scene dbg failed %r" % (error,))

    def _scene_tap(self, index, scene):
        """A push on a scene: fire it with its launch settings; a quick second push: stop it."""
        if SCENE_SWAP and self.__dict__.get("_swap") is not None:
            if self._swap_end("push on %s" % getattr(scene, "name", "?"), scene):
                return  # (15 Dec, 2c) a push on either scene of the swap only ends it: the one playing keeps playing
        now = time.time()
        last = self.__dict__.get("_scene_dbl")
        self._scene_dbg("tap knob %d, last %s, dt %s, double window %s ms" % (
            index, last and last[0], last and round((now - last[2]) * 1000), self._setup["double"]), scene)
        if last and last[0] == index and last[1] == scene and now - last[2] < self._setup["double"] / 1000.0:
            self._scene_dbl = None
            self._push_flash = (index, self._page, "dbl", now)
            self._scene_stop(scene)
            return
        self._scene_dbl = (index, scene, now)
        self._push_flash = (index, self._page, "push", now)
        self._scene_go(scene)

    # ---------- (15 Dec, SeihQN, next build 2c) the A / B swap: two scenes of one section take turns by themselves
    def _swap_scenes(self):
        sw = self.__dict__.get("_swap")
        return (sw["a"], sw["b"]) if sw is not None else ()

    def _swap_has(self, scene):
        return any(scene == x for x in self._swap_scenes())

    def _swap_press(self, index):
        """A push on a scene knob (Scenes page) while another scene knob is held (not turned): the A / B swap starts with the
        pushed scene (B). Both pushes are used up: no launch, no double push, no long-push save on their release; a save the
        held knob already did (held past the long-push time) is undone. Returns True when the push was taken."""
        if self._page != PAGE_CLIPS or self._shift_held or self._sb is not None:
            return False
        try:
            kind, b = self._clip_target(index)
        except Exception:
            return False
        if kind != "scene" or b is None or isinstance(b, Section):
            return False
        j, a = None, None
        for k in range(NUM_KNOBS):
            if k == index or not self._held[k] or self._turned_held[k]:
                continue
            try:
                kind_, a_ = self._clip_target(k)
            except Exception:
                continue
            if kind_ == "scene" and a_ is not None and not isinstance(a_, Section) and a_ != b:
                j, a = k, a_
                break
        if a is None:
            return False
        self._held[index] = True
        self._turned_held[index] = False
        self._pressed_at[index] = time.time()
        for k in (j, index):
            self._combo_used[k] = True  # their releases do nothing
            self._save_armed.pop(k, None)
            self._sb_arm.pop(k, None)
        undo = (self.__dict__.get("_swap_save_undo") or {}).pop(j, None)
        if undo is not None and undo[0] == self._hold_tokens.get(j) and undo[1] == a:
            self._swap_save_undo_apply(a, undo[2], undo[3])  # held past the long-push time: its save is taken back
            if self._default_saved and self._default_saved[0] == j:
                self._default_saved = None
        for k in (j, index):
            self._hold_tokens[k] = self._hold_tokens.get(k, 0) + 1  # a long-push check still to come: off
        self._scene_dbl = None
        try:
            pa, pb = self._scene_pos(a), self._scene_pos(b)
            same_sec = self._clock_key(a, 2) == self._clock_key(b, 2)
            same_song = self._song_at_scene(pa) == self._song_at_scene(pb) if self._songs() else True
        except Exception:
            same_sec = same_song = False
        if not (same_sec and same_song):
            self.log_message(LOG_PREFIX + "E16 A/B swap not started: %s and %s are not in one %s"
                             % (a.name, b.name, "section" if same_song else "song"))
            self.show_message(MSG_PREFIX + "A / B swap only inside one section")
            self._draw_labels()
            return True
        self._swap_start(a, b)
        return True

    def _swap_save_undo_apply(self, scene, raw, pending):
        self.__dict__.setdefault("_scene_cfg_cache", {}).pop(scene, None)
        try:
            self._scene_store_put(scene, SCENECFG_KEY, raw)
        except Exception:
            try:
                scene.set_data(SCENECFG_KEY, raw if raw else {})
            except Exception as error:
                self.log_message(LOG_PREFIX + "A/B swap: the save could not be taken back: %r" % (error,))
        if pending:
            self._scene_pending[scene] = dict(pending)
            try:
                self._scene_pending_store(scene)
            except Exception:
                pass
        self.__dict__.setdefault("_scene_cfg_cache", {}).pop(scene, None)
        self.log_message(LOG_PREFIX + "E16 A/B swap: the long-push save of %s taken back (the knob was held for the swap)" % scene.name)

    def _swap_start(self, a, b):
        if self.__dict__.get("_swap") is not None:
            self._swap_end("a new swap", cancel=False)
        self._swap = {"a": a, "b": b, "next": None, "land": None, "at": None, "n": 0}
        self.log_message(LOG_PREFIX + "E16 A/B swap starts: %s <-> %s, each for its own Countdown (%s / %s), clock selector %s"
                         % (a.name, b.name, self._scene_cfg_text("quant", self._scene_cfg(a)["quant"]),
                            self._scene_cfg_text("quant", self._scene_cfg(b)["quant"]), CLOCKSEL_NAMES.get(self._clocksel(), "?")))
        self._mv("A/B swap: %s <-> %s" % (a.name, b.name))
        self.show_message(MSG_PREFIX + "A / B swap %s <-> %s" % (a.name, b.name))
        self._swap_turn(b, None)

    def _swap_turn(self, scene, after=None):
        """One turn: the scene relaunches (never its Push action, also when it still partly plays), Parallel, on the clock
        selector. The first turn waits for its own Countdown; later ones for the Countdown of the scene playing (`after`):
        that one plays for its own Countdown."""
        sw = self.__dict__.get("_swap")
        if sw is None:
            return
        song = self.song()
        q = int(self._scene_cfg(after if after is not None else scene)["quant"])
        live_q = SCENE_QUANTS[q][1]
        if live_q is None:
            try:
                live_q = int(song.clip_trigger_quantization)
            except Exception:
                live_q = 4
        if live_q == 0:
            q = SWAP_FALLBACK_QUANT  # "0" can't time a turn: 1 bar
        self._sg_landing = None
        self._swap_busy = True
        try:
            self._scene_go(scene, again=False, over={"quant": q, "layer": 0})  # (15 Dec) "layer": 0 = all clips together, also under PUSH_MERGE (_scene_go)
        finally:
            self._swap_busy = False
        try:
            now = float(song.current_song_time)
            land = now + float(self._sg_landing or 0.0) * float(song.tempo) / 60.0
        except Exception:
            now = land = 0.0
        sw.update({"next": scene, "land": land, "at": now, "n": sw["n"] + 1})
        word = self._scene_cfg_text("quant", q)
        self.log_message(LOG_PREFIX + "E16 A/B swap launch scene %s (turn %d, after %s: Countdown %s), lands at beat %.2f, song %.2f"
                         % (scene.name, sw["n"], after.name if after is not None else "the push", word, land, now))
        self._mv("A/B swap: launch %s (turn %d, %s)" % (scene.name, sw["n"], word))
        self._phone_version += 1

    def _swap_tick(self):
        """On every song-time change: when the waiting scene has come in, the other one is launched for the next turn."""
        sw = self.__dict__.get("_swap")
        if sw is None or sw.get("land") is None or self.__dict__.get("_swap_busy"):
            return
        song = self.song()
        try:
            if not song.is_playing:
                self._swap_end("Live stopped", cancel=False)
                return
            now = float(song.current_song_time)
        except Exception:
            return
        if sw.get("at") is not None and now < sw["at"] - 0.5:
            self._swap_end("the song went back", cancel=False)
            return
        if now < sw["land"] + SWAP_LAND_CHECK or sw["next"] in self._scene_waits:
            return
        if sw.get("queued"):
            return
        cur = sw["next"]
        if not self._scene_playing(cur):
            self._swap_end("%s did not come in" % cur.name, cancel=False)
            return
        sw["queued"] = True  # (deferred: never a launch inside Live's song-time callback)
        self.schedule_message(1, Notify(self._swap_turn_later, sw, sw["a"] if cur == sw["b"] else sw["b"], cur))

    def _swap_turn_later(self, sw, scene, after):
        if self.__dict__.get("_swap") is not sw:
            return  # ended meanwhile
        sw["queued"] = False
        with self.component_guard():
            self._swap_turn(scene, after)

    def _swap_end(self, why, scene=None, cancel=True):
        """The swap ends: the scene playing keeps playing; the turn still waiting is taken back (cancel). Returns True when
        `scene` was one of the pair (its push only ends the swap)."""
        sw = self.__dict__.get("_swap")
        if sw is None or self.__dict__.get("_swap_busy"):
            return False
        self._swap = None
        pair = scene is not None and (scene == sw["a"] or scene == sw["b"])
        waiting = None
        try:
            if sw.get("next") is not None and float(self.song().current_song_time) < float(sw["land"]):
                waiting = sw["next"]
        except Exception:
            pass
        if cancel and waiting is not None:
            self._swap_cancel(waiting)
        self.log_message(LOG_PREFIX + "E16 A/B swap ends (%s) after %d turns%s"
                         % (why, sw["n"], ", %s's waiting turn taken back" % waiting.name if cancel and waiting is not None else ""))
        self._mv("A/B swap ends (%s)" % why)
        self.show_message(MSG_PREFIX + "A / B swap ends")
        self._phone_version += 1
        try:
            self._draw_labels()
            self._draw_all()
        except Exception:
            pass
        return pair

    def _swap_cancel(self, scene):
        """The waiting turn is taken back: a track that plays gets its own clip again in place (Live's legato: it keeps
        playing, the waiting clip never starts); a track that plays nothing only loses the waiting launch."""
        self._later_cancel(("wait", scene))
        self._later_cancel(("sfx", scene))
        self._scene_waits.pop(scene, None)
        row = self._scene_pos(scene)
        for track in self._scene_all_tracks():
            try:
                if getattr(track, "is_foldable", False):
                    continue
                f = getattr(track, "fired_slot_index", -1)
                if f is None or (f != row and f != -2):
                    continue
                k = getattr(track, "playing_slot_index", -1)
                if k is not None and k >= 0:
                    self._slot_fire(track.clip_slots[k], True)
                else:
                    track.stop_all_clips()
            except Exception as error:
                self.log_message(LOG_PREFIX + "A/B swap cancel %s: %r" % (getattr(track, "name", "?"), error))

    def _scene_stop(self, scene):
        self._mv("stop %s" % getattr(scene, "name", "?"))  # (11 Dec) the move log
        return self._scene_stop_body(scene)

    def _scene_stop_body(self, scene):
        """Double push: the scene's clips stop; a launch still waiting (16 / 32 bars, effects) is cancelled."""
        self._later_cancel(("wait", scene))
        self._later_cancel(("sfx", scene))
        self._scene_waits.pop(scene, None)
        if isinstance(scene, Section):
            scene.fresh.clear()  # (picks waiting for a launch: the clip that plays is the one to stop)
        tracks = self._scene_all_tracks()
        for i, slot in enumerate(scene.clip_slots):
            try:
                if slot.has_clip and (slot_playing(slot) or slot_triggered(slot)):
                    track = tracks[i] if i < len(tracks) else None
                    if track is not None and not getattr(track, "is_foldable", False):
                        track.stop_all_clips()  # the track's stop wins over a launch / restart still waiting
                    else:
                        slot.stop()
            except Exception as error:
                self.log_message(LOG_PREFIX + "scene stop: %r" % (error,))
        self.show_message(MSG_PREFIX + "stop scene %s" % scene.name)
        self._scene_dbg("stop done", scene)
        self._later(0.6, lambda: self._scene_dbg("0.6 s after stop", scene))
        self._draw_labels()

    def _scene_go(self, scene, again=True, over=None):
        """Fire a scene with its launch settings; a scene already playing restarts or goes to the next one.
        over (15 Dec, A / B swap): settings used for this launch only (its Countdown, Parallel)."""
        cfg = self._scene_cfg(scene)
        if over:
            cfg = dict(cfg)
            cfg.update(over)
        if CLOCK_SELECTOR:
            cfg = dict(cfg)
            cfg["legato"] = self._start_of(scene, cfg)  # (15 Dec) from where it starts: the selector (a section: its clock)
        song = self.song()
        layer = None
        mix = None
        mode = 0 if (over and "layer" in over and not over["layer"]) else push_layer(cfg)  # (15 Dec) PUSH_MERGE: from Push; the swap: all together
        if mode == 2:
            mix = self._scene_random_pick(scene)  # (2 Dec) Random: (start these, stop these, first push)
        elif mode:
            rest = self._scene_layer_rest(scene)
            if rest:
                layer = (rest[0], len(rest) < len(self._scene_clip_tracks(scene)))  # (the slot, the scene already started)
        if layer is None and mix is None and again and self._scene_playing(scene):
            what = self._scene_cfg_text("again", cfg["again"])
            if what == "Nothing" or (PUSH_MERGE and mode == 1):  # (15 Dec) One per push: all play, a push does nothing
                self.show_message(MSG_PREFIX + "%s plays (push: nothing; double push: stop)" % scene.name)
                return
            if what == "Restart in place":
                cfg = dict(cfg)
                cfg["_inplace"] = True  # the clips restart where they are (Live's own legato)
            elif what == "Restart":
                cfg = dict(cfg)
                cfg["_restart"] = True  # (4 Dec) a restart is from the top; (6 Dec) and starts a new clock
            elif what != "Restart":
                target = self._scene_repush_target(scene, what)
                if target is not None and target != scene:
                    self._scene_go(target, again=False)
                    return
        self._later_cancel(("wait", scene))
        self._scene_waits.pop(scene, None)
        quant = SCENE_QUANTS[cfg["quant"]][1]
        slots = [layer[0]] if layer else None
        others = not (layer and layer[1])  # a layer after the first: the other tracks were already handled
        stops = None
        if mix is not None:
            slots, stops, others = mix[0], mix[1], mix[2]  # Random: only the first push handles the other tracks
            if not slots and not stops:
                return
        if quant is not None and quant < 0:
            landing = self._scene_wait_fire(scene, cfg, -quant, slots, others, stops)
        else:
            landing = self._launch_landing_s(quant)
            self._scene_fire(scene, cfg, quant, slots, others, stops)
        self._sg_landing = landing  # (15 Dec, A / B swap) seconds until this launch starts
        self._scene_dbg("fired: timing %s, others %s, again %s, legato %s, layer %s, fx %s, fxt %s, fxl %s" % (
            quant, cfg["others"], cfg["again"], cfg["legato"], mode, self._scene_cfg_text("fx", cfg["fx"]),
            self._scene_cfg_text("fxt", cfg["fxt"]), cfg.get("fxl", 0)), scene)
        if CLOCK_SELECTOR:
            self._start_note("launch %s %s" % ("section" if isinstance(scene, Section) else "scene", getattr(scene, "name", "?")),
                             cfg["legato"], scene)
        if mix is None or mix[2]:
            self._scene_fx_on_launch(scene, cfg, landing)  # (Random: only on the first push)
        self._scene_launched(scene)
        self.show_message(MSG_PREFIX + "launch scene %s%s" % (scene.name, " (next clip)" if layer else ""))
        self._draw_labels()

    def _scene_section(self, scene):
        """The run of adjacent scenes with the scene's colour (a section), as positions."""
        scenes = list(self.song().scenes)
        position = self._scene_pos(scene)
        color = getattr(scene, "color", None)
        first = last = position
        while first > 0 and getattr(scenes[first - 1], "color", None) == color:
            first -= 1
        while last < len(scenes) - 1 and getattr(scenes[last + 1], "color", None) == color:
            last += 1
        return scenes, position, first, last

    def _scene_repush_target(self, scene, what):
        """Next / Next in section / Previous / Random in section: the scene a repush goes to (None: none)."""
        if isinstance(scene, Section):  # (2 Dec) sections: Next / Previous = the neighbour section; "in section" = new clips
            sections = self._sections()
            k = sections.index(scene) if scene in sections else -1
            if what == "Next":
                return sections[k + 1] if 0 <= k < len(sections) - 1 else None
            if what == "Previous":
                return sections[k - 1] if k > 0 else None
            if what in ("Next in section", "Random in section"):
                scene.repick("random" if what == "Random in section" else "next")
                return scene  # (the same section: it launches again with the new picks)
            return None
        scenes, position, first, last = self._scene_section(scene)
        if what == "Next":
            return scenes[position + 1] if position + 1 < len(scenes) else None
        if what == "Previous":
            return scenes[position - 1] if position > 0 else None
        if what == "Next in section":
            return scenes[position + 1] if position < last else scenes[first]
        if what == "Random in section":
            others = [i for i in range(first, last + 1) if i != position]
            return scenes[random.choice(others)] if others else None
        return None

    def _slot_fire(self, slot, legato):
        self._mark_fired([slot])
        try:
            slot.fire(force_legato=legato)
        except Exception:
            slot.fire()

    def _mark_fired(self, slots):
        """(6 Dec) Remember what the script launched: a clip that starts without it (a follow action, a launch in Live
        itself) is Live's own, and the sync check leaves it alone (scene 14: the build "starts but then jumps")."""
        marks = self.__dict__.setdefault("_fired_marks", [])
        now = time.time()
        marks[:] = [m for m in marks if now - m[1] < FIRED_MARK_S]
        for slot in slots:
            marks.append((slot, now))

    def _fired_by_us(self, slot):
        now = time.time()
        for x, t in self.__dict__.get("_fired_marks", []):
            try:
                if now - t < FIRED_MARK_S and x == slot:
                    return True
            except Exception:
                pass
        return False

    def _scene_track_mode(self, cfg, track):
        """A track without a clip in the scene, when it fires: "Local" (its stop button in Live), "Stop" or "Keep".
        Row 3's choice for the track or its group, else Others."""
        t, depth = track, 0
        while SB_ROW3 and t is not None and depth < 8:
            value = cfg["trk"].get(self._track_key(t), 0)
            if value:
                return SCENE_TRK_OPTIONS[value]
            t = getattr(t, "group_track", None) if getattr(t, "is_grouped", False) else None
            depth += 1
        return self._scene_cfg_text("others", cfg["others"])

    # ---------- (11 Dec, SeihQN) clip play modes: Loop, Once, Passes, Part - the clip on the clock, only WHEN it is heard varies
    def _play_store(self, track):
        try:
            data = track.get_data(PLAY_KEY, None)
            return dict(data) if isinstance(data, dict) else {}
        except Exception:
            return {}

    def _play_key(self, slot_index, slot):
        try:
            return "%d|%s" % (int(slot_index), slot.clip.name)
        except Exception:
            return "%s|?" % slot_index

    def _clip_play(self, track, slot_index, slot=None):
        """(mode index, chance) of a clip: Loop (0) unless set."""
        if slot is None:
            try:
                slot = track.clip_slots[slot_index]
            except Exception:
                return 0, PLAY_CHANCE_DEFAULT
        entry = self._play_store(track).get(self._play_key(slot_index, slot))
        if not isinstance(entry, dict):
            return 0, PLAY_CHANCE_DEFAULT
        try:
            return max(0, min(len(PLAY_MODES) - 1, int(entry.get("m", 0)))), max(0, min(100, int(entry.get("c", PLAY_CHANCE_DEFAULT))))
        except Exception:
            return 0, PLAY_CHANCE_DEFAULT

    def _clip_play_saved(self, track, slot_index, slot=None):
        """(11 Dec) The clip's saved play mode (a long push in Play mode): (mode, chance), or None."""
        if slot is None:
            try:
                slot = track.clip_slots[slot_index]
            except Exception:
                return None
        entry = self._play_store(track).get(self._play_key(slot_index, slot))
        if not isinstance(entry, dict) or "sm" not in entry:
            return None
        try:
            return max(0, min(len(PLAY_MODES) - 1, int(entry["sm"]))), max(0, min(100, int(entry.get("sc", PLAY_CHANCE_DEFAULT))))
        except Exception:
            return None

    def _clip_play_set(self, track, slot_index, slot, mode, chance, saved=False):
        """The clip's play mode; saved=True: it also becomes its saved one (amber)."""
        store = self._play_store(track)
        key = self._play_key(slot_index, slot)
        old = store.get(key) if isinstance(store.get(key), dict) else {}
        entry = {"m": int(mode), "c": int(chance)}
        if saved:
            entry["sm"], entry["sc"] = int(mode), int(chance)
        elif "sm" in old:
            entry["sm"], entry["sc"] = old["sm"], old.get("sc", PLAY_CHANCE_DEFAULT)
        if entry == {"m": 0, "c": PLAY_CHANCE_DEFAULT} or (saved and mode == 0 and chance == PLAY_CHANCE_DEFAULT):
            store.pop(key, None)  # Loop at the default chance, nothing else saved: nothing to keep
        else:
            store[key] = entry
        try:
            track.set_data(PLAY_KEY, store)
        except Exception as error:
            self.log_message(LOG_PREFIX + "play mode: %r" % (error,))

    def _play_turn(self, index, track, slot_index, value):
        """The clip knobs in Play mode: turn = the clip's play mode (a few clicks per step), push + turn = its chance."""
        if slot_index is None:
            return
        try:
            slot = track.clip_slots[slot_index]
        except Exception:
            return
        mode, chance = self._clip_play(track, slot_index, slot)
        d = 1 if value < 64 else -1
        if self._held[index]:
            self._turned_held[index] = True  # push + turn: the chance, never a launch
            chance = max(0, min(100, chance + 5 * d))
        else:
            acc = self.__dict__.setdefault("_play_acc", {})
            a = acc.get(index, 0)
            a = (a if a * d > 0 else 0) + d
            if abs(a) < self._scroll_steps():
                acc[index] = a
                return
            acc[index] = 0
            mode = max(0, min(len(PLAY_MODES) - 1, mode + (1 if a > 0 else -1)))
        self._clip_play_set(track, slot_index, slot, mode, chance)
        self.show_message(MSG_PREFIX + "%s - %s plays %s%s" % (track.name, slot.clip.name, PLAY_MODES[mode],
                                                       (" (%d)" % chance) if mode in (2, 3) else ""))
        self._mv("play %s / %s: %s%s" % (track.name, slot.clip.name, PLAY_MODES[mode], (" %d" % chance) if mode in (2, 3) else ""))
        self._redraw()

    def _play_quant(self, fn):
        """fn on Live's 1-beat launch timing, the user's Quantization kept (as the scene launches do)."""
        song = self.song()
        try:
            if self.__dict__.get("_quant_user") is None:
                aq = self.__dict__.get("_align_q")
                self._quant_user = aq if aq is not None else song.clip_trigger_quantization
            before = self._quant_user
            song.clip_trigger_quantization = PLAY_BEAT_QUANT
            try:
                fn()
            finally:
                self.schedule_message(1, Notify(self._scene_quant_restore, before))
        except Exception as error:
            self.log_message(LOG_PREFIX + "play timing: %r" % (error,))

    def _play_tick_safe(self):
        try:
            self._play_tick()
        except Exception as error:
            if not self.__dict__.get("_play_err"):
                self._play_err = True
                self.log_message(LOG_PREFIX + "play modes: %r" % (error,))

    def _play_plan(self, job, n):
        """What pass n does: (in beat, out beat) within the pass, None = silent. Decided once per pass."""
        plans = job.setdefault("plans", {})
        if n in plans:
            return plans[n]
        L = job["len"]
        mode, chance = job["mode"], job["chance"]
        if mode == 1:  # Once: one full length from where it landed
            plan = (0.0, L) if n == 0 else None
        elif mode == 2:  # Passes
            plan = (0.0, L) if (n == 0 or random.uniform(0, 100) < chance) else None
        else:  # Part
            beats = max(1, int(round(L)))
            size = max(1, min(beats, int(round(beats * chance / 100.0))))
            a = 0 if n == 0 else random.randint(0, beats - size)  # pass 0: the launch itself is its way in
            plan = (float(a), float(a + size))
        plans[n] = plan
        for k in [k for k in plans if k < n - 2]:
            plans.pop(k, None)
        return plan

    def _play_tick(self):
        """Each tick: clips in Once / Passes / Part. A pass is the clip's loop length from where it first landed; the
        clip's own position always follows that grid, so it stays on the clock. Silence = the clip stopped (never the
        track mute); back in = launched on Live's 1-beat timing and put back onto its place in the pass."""
        song = self.song()
        jobs = self.__dict__.setdefault("_play_jobs", {})
        if not song.is_playing:
            jobs.clear()
            return
        t = float(song.current_song_time)
        own = self.__dict__.setdefault("_play_own", {})
        for ti, track in enumerate(self._scene_all_tracks()):
            if getattr(track, "is_foldable", False):
                continue
            try:
                k = track.playing_slot_index
            except Exception:
                continue
            job = jobs.get(ti)
            mine = own.get(ti)
            if k is not None and k >= 0 and (job is None or job["slot"] != k):
                if mine is not None and mine[0] == "fire" and mine[1] == k:
                    pass  # our own relaunch landed
                else:
                    slot = track.clip_slots[k]
                    mode, chance = self._clip_play(track, k, slot)
                    jobs.pop(ti, None)
                    if mode == 0 or not slot.has_clip:
                        continue
                    L = self._loop_len(slot.clip)
                    if L < 1:
                        continue
                    job = {"slot": k, "mode": mode, "chance": chance, "len": L, "start": float(round(t)), "on": True}
                    jobs[ti] = job
                    self._mv("play %s / %s: %s%s" % (track.name, slot.clip.name, PLAY_MODES[mode], (" %d" % chance) if mode in (2, 3) else ""))
            if job is None:
                continue
            if (k is None or k < 0) and job["on"]:
                if mine and mine[0] == "fire" and time.time() - mine[2] < 3.0:
                    continue  # our relaunch is on its way (lands on the next beat)
                jobs.pop(ti, None)  # stopped by hand: the mode's job ends
                continue
            if k is not None and k >= 0 and k != job["slot"]:
                jobs.pop(ti, None)
                continue
            if k is not None and k >= 0 and mine and mine[0] == "fire" and mine[1] == k and not job.get("placed"):
                self._play_place(track, job, t)  # just back in: onto its place in the pass
            self._play_step(ti, track, job, t)

    def _play_place(self, track, job, t):
        try:
            clip = track.clip_slots[job["slot"]].clip
            L = job["len"]
            start = float(clip.loop_start) if getattr(clip, "looping", True) else 0.0
            want = (t - job["start"]) % L
            now = float(clip.playing_position) - start
            step = ((want - now + L / 2.0) % L) - L / 2.0
            step = float(round(step))  # whole beats: it landed on a beat
            if abs(step) >= 1 and hasattr(clip, "move_playing_pos"):
                clip.move_playing_pos(step)
            job["placed"] = True
        except Exception:
            job["placed"] = True

    def _play_step(self, ti, track, job, t):
        """In the beat before a change: launch / stop on Live's 1-beat timing, so it lands exactly on that beat."""
        L = job["len"]
        rel = t - job["start"]
        n = int(rel // L)
        x = rel - n * L  # where in pass n
        nxt_beat = math.floor(x + 1e-6) + 1.0  # the next beat line in this pass
        plan = self._play_plan(job, n)
        wanted_next = None
        if nxt_beat >= L - 1e-6:
            nplan = self._play_plan(job, n + 1)
            wanted_next = bool(nplan) and nplan[0] < 0.5
            at = job["start"] + (n + 1) * L
        else:
            wanted_next = bool(plan) and plan[0] <= nxt_beat < plan[1]
            at = job["start"] + n * L + nxt_beat
        if at - t > 1.0 + 1e-6 or job.get("sent") == at:
            return
        own = self.__dict__.setdefault("_play_own", {})
        slot = track.clip_slots[job["slot"]]
        if wanted_next and not job["on"]:
            job["sent"], job["on"], job["placed"] = at, True, False
            own[ti] = ("fire", job["slot"], time.time())
            self._mark_fired([slot])
            self._play_quant(lambda: slot.fire())
        elif not wanted_next and job["on"]:
            job["sent"], job["on"] = at, False
            own[ti] = ("stop", job["slot"], time.time())
            self._play_quant(lambda: track.stop_all_clips())

    # ---------- (11 Dec, SeihQN) the move log: every move with Live's bar.beat, and marks for the parts he liked
    def _mv_dir(self):
        base = os.path.dirname(os.path.abspath(__file__))
        return os.path.join(base, "movelog")  # (release) always movelog/ next to this script

    def _mv_pos(self):
        song = self.song()
        try:
            bt = song.get_current_beats_song_time()
            return "%d.%d.%d" % (int(bt.bars), int(bt.beats), int(bt.sub_division))
        except Exception:
            return "%.2f" % float(getattr(song, "current_song_time", 0.0))

    def _mv(self, text, always=False):
        """One line in the move log (only while Live plays, unless always)."""
        if not MOVELOG:
            return
        try:
            if not always and not self.song().is_playing:
                return
            import datetime
            stamp = datetime.datetime.now().strftime("%H:%M:%S.%f")[:-3]
            page = PAGE_NAMES[self._page] if 0 <= self._page < len(PAGE_NAMES) else "?"
            self.__dict__.setdefault("_mv_buf", []).append("%s  %-10s  %-9s  %s" % (stamp, self._mv_pos(), page, text))
        except Exception:
            pass

    def _mv_flush(self, force=False):
        buf = self.__dict__.get("_mv_buf")
        now = time.time()
        if not buf or (not force and now - self.__dict__.get("_mv_flush_t", 0.0) < MOVELOG_FLUSH_S):
            return
        self._mv_flush_t = now
        lines, self._mv_buf = list(buf), []
        try:
            folder = self._mv_dir()
            if not os.path.isdir(folder):
                os.makedirs(folder)
            import datetime
            path = os.path.join(folder, "moves-%s.txt" % datetime.date.today().strftime("%Y-%m-%d"))
            with open(path, "a") as f:
                f.write("\n".join(lines) + "\n")
        except Exception as error:
            if not self.__dict__.get("_mv_err"):
                self._mv_err = True
                self.log_message(LOG_PREFIX + "move log: %r" % (error,))

    def _mv_mark(self, source):
        """A mark: 'I liked that' - into the move log (at once) and Live's log."""
        if not MARK_BUTTON:
            return 0  # (15 Dec) Mark off: nothing written
        n = self.__dict__.get("_mv_marks", 0) + 1
        self._mv_marks = n
        self._mv_turns_out(force=True)
        self._mv("MARK %d (%s)" % (n, source), always=True)
        self._mv_flush(force=True)
        self.log_message(LOG_PREFIX + "MARK %d at %s (%s)" % (n, self._mv_pos(), source))
        try:
            self.show_message(MSG_PREFIX + "mark %d" % n)
        except Exception:
            pass
        self._mv_mark_t = time.time()
        self._phone_version += 1
        return n

    def _push_track(self, index):
        """The track of a Grid / Sections clip knob (None if none)."""
        try:
            tracks = self._clip_tracks()
            column = self._clip_cell(index)[1]
            return tracks[column] if column < len(tracks) else None
        except Exception:
            return None

    def _launch_note(self, slot, what, track=None):
        """(12 Dec, SeihQN) every clip launch / stop / restart from the controller into Live's log and the move log: track, clip, row, page
        (before, single clip pushes left no line - a missing line said nothing about where a launch came from)."""
        try:
            if track is None:
                track = slot.canonical_parent
            row = list(track.clip_slots).index(slot) + 1
            clip = slot.clip.name if slot.has_clip else "(empty slot)"
            text = "%s %s / %s (row %d)" % (what, getattr(track, "name", "?"), clip, row)
        except Exception:
            text = "%s (a clip)" % what
        page = PAGE_NAMES[self._page] if 0 <= self._page < len(PAGE_NAMES) else "?"
        self.log_message(LOG_PREFIX + "E16 %s, %s page, song %.2f" % (text, page, float(getattr(self.song(), "current_song_time", 0.0))))
        self._mv("E16 " + text)

    def _mv_launch(self, scene, cfg, slots, others, stops):
        try:
            name = getattr(scene, "name", "?")
            if slots is None and others:
                kind = "section" if isinstance(scene, Section) else "scene"
                how = " (restart)" if cfg.get("_restart") else " (restart in position)" if cfg.get("_inplace") else ""
                parts = ["%s %s" % (SCENE_CFG_NAMES.get(k, k), self._scene_cfg_text(k, cfg[k]))
                         for k in ("quant", "legato", "others", "again", "layer", "play") if k in cfg and k in SCENE_CFG_OPTIONS
                         and not (PUSH_MERGE and k == "layer")]
                self._mv("launch %s %s%s: %s" % (kind, name, how, ", ".join(parts)))
            else:
                self._mv("auto %s: +%d%s" % (name, len(slots or []), (" -%d" % len(stops)) if stops else ""))
        except Exception:
            pass

    def _mv_turns_out(self, force=False):
        turns = self.__dict__.get("_mv_turns") or {}
        now = time.time()
        for key in list(turns):
            t = turns[key]
            if force or now - t["t"] >= MOVELOG_REST_S:
                turns.pop(key, None)
                if abs(t["to"] - t["from"]) >= 1:
                    self._mv("turn %s%s: %d%% -> %d%%%s" % (t["page"] + " " if t["page"] else "", t["label"] or "knob %d" % (key[1] + 1),
                                                          t["from"], t["to"], " (auto)" if t["auto"] else ""))

    def _mv_tick_safe(self):
        if not MOVELOG:
            return
        try:
            self._mv_tick()
        except Exception as error:
            if not self.__dict__.get("_mv_err2"):
                self._mv_err2 = True
                self.log_message(LOG_PREFIX + "move log tick: %r" % (error,))

    def _mv_tick(self):
        """Each tick, cheap: tempo, time signature, Freeze, mute / solo, and knob turns on the knob pages (from the rings:
        the script doesn't see a mapped knob being turned, only its value changing - FX drift / motion loops = auto)."""
        song = self.song()
        playing = bool(song.is_playing)
        snap = self.__dict__.setdefault("_mv_snap", {})
        if not playing:
            self._mv_turns_out(force=True)
            self._mv_flush(force=bool(self.__dict__.get("_mv_buf")))
            snap.clear()
            return
        def changed(key, value):
            old = snap.get(key, value)
            snap[key] = value
            return old != value
        bpm = int(round(float(song.tempo)))
        if changed("bpm", bpm):
            self._mv("tempo %d BPM" % bpm)
        sig = "%d/%d" % (int(song.signature_numerator), int(song.signature_denominator))
        if changed("sig", sig):
            self._mv("time signature %s" % sig)
        frz = int(round(float(self.__dict__.get("_frz_amt", 0.0) or 0.0) * 10))
        if changed("frz", frz):
            self._mv("Freeze %d%%" % (frz * 10) if frz else "Freeze out")
        for track in list(song.visible_tracks)[:64]:
            try:
                key = ("ms", track.name)
                ms = (bool(track.mute), bool(track.solo))
                old = snap.get(key, ms)
                snap[key] = ms
                if old != ms:
                    if old[0] != ms[0]:
                        self._mv("mute %s %s" % (track.name, "on" if ms[0] else "off"))
                    if old[1] != ms[1]:
                        self._mv("solo %s %s" % (track.name, "on" if ms[1] else "off"))
            except Exception:
                pass
        page = self._page
        if changed("page", page):
            self._mv_turns_out(force=True)
            for k in [k for k in snap if isinstance(k, tuple) and k[0] == "ring"]:
                snap.pop(k, None)
            self._mv("page %s" % (PAGE_NAMES[page] if 0 <= page < len(PAGE_NAMES) else page))
        if page in (PAGE_MIXER, PAGE_FX, PAGE_MASTER, PAGE_DEVICE, PAGE_STRIPS) and self._sb is None:
            labels = (self.__dict__.get("_phone_state") or {}).get("labels") or []
            auto = bool(self.__dict__.get("_drift_touched")) or bool((self.__dict__.get("_mo_state") or {}).get("loops"))
            turns = self.__dict__.setdefault("_mv_turns", {})
            for index in range(NUM_KNOBS):
                st = self._ring_cache.get(index)
                if not st or isinstance(st[3], str):
                    continue
                pct = int(round(st[2] * 100.0 / 16383))
                key = ("ring", index)
                old = snap.get(key)
                snap[key] = pct
                if old is None or old == pct:
                    continue
                t = turns.get((page, index))
                if t is None:
                    turns[(page, index)] = {"from": old, "to": pct, "t": time.time(), "auto": auto, "page": "",
                                            "label": labels[index] if index < len(labels) else ""}
                else:
                    t["to"], t["t"] = pct, time.time()
                    t["auto"] = t["auto"] or auto
        self._mv_turns_out()
        self._mv_flush()

    def _signature_takes_over(self, scene, cfg, slots, others):
        """(11 Dec, SeihQN) A scene's time signature only when the scene takes over: a section launch, or a full scene launch
        whose clips make up at least half of what plays afterwards (Empty slot = Stop counts as taking over). A scene that
        adds a clip or two on top (a 3/4 scene with one clip over another scene's 4/4 clips) leaves it alone."""
        if isinstance(scene, Section):
            return True
        if slots is not None or not others:
            return False
        try:
            if not getattr(scene, "time_signature_enabled", False):
                return False
            tracks = self._scene_all_tracks()
            mode = self._scene_cfg_text("others", cfg["others"])
            mine, rest = 0, 0
            for i, slot in enumerate(scene.clip_slots):
                track = tracks[i] if i < len(tracks) else None
                if track is None or getattr(track, "is_foldable", False):
                    continue
                if slot.has_clip:
                    mine += 1
                    continue
                k = getattr(track, "playing_slot_index", -1)
                if k is None or k < 0:
                    continue
                if mode == "Stop" or (mode == "Local" and getattr(slot, "has_stop_button", True)):
                    continue  # stops with this launch
                rest += 1
            if mine >= rest:
                return True
            song = self.song()
            self.log_message(LOG_PREFIX + "time signature left at %d/%d: %s only adds %d clip%s over %d playing"
                             % (int(song.signature_numerator), int(song.signature_denominator), getattr(scene, "name", "?"),
                                mine, "" if mine == 1 else "s", rest))
            return False
        except Exception:
            return True

    def _scene_signature(self, scene):
        """(9 Dec, SeihQN: 3/4 clips, 3/4 scenes, yet the E16 said 4/4) Live switches the set to a scene's time signature only
        when the scene itself is fired (scene.fire). The script mostly launches clip by clip (clock, legato, pools), so the
        switch never happened. Now: an active scene time signature becomes the set's, before the launch (so the launch
        lands on a bar of the new metre, and the Mixer blink and the E16's beat boxes count it)."""
        try:
            src = scene
            if isinstance(scene, Section):  # (10 Dec, SeihQN: started a section, Live stayed 4/4) a section has no signature
                src = next((sc for sc in scene.scenes() if getattr(sc, "time_signature_enabled", False)), None)  # of its own: its scenes'
                if src is None:
                    return
            if not getattr(src, "time_signature_enabled", False):
                return
            num = int(src.time_signature_numerator)
            den = int(src.time_signature_denominator)
            if num < 1 or den < 1:
                return
            song = self.song()
            if (int(song.signature_numerator), int(song.signature_denominator)) == (num, den):
                return
            old = (int(song.signature_numerator), int(song.signature_denominator), self._bar_shift())
            song.signature_numerator = num
            song.signature_denominator = den
            self.log_message(LOG_PREFIX + "time signature %d/%d (scene %s)" % (num, den, getattr(scene, "name", "?")))
            return old
        except Exception as error:
            self.log_message(LOG_PREFIX + "scene time signature: %r" % (error,))

    def _scene_fire(self, scene, cfg, quant, slots=None, others=True, stops=None):
        """Launch: Live's own scene launch when nothing differs from it, else clip by clip.
        stops (2 Dec, Random): the scene's slots whose tracks stop, on the same timing."""
        song = self.song()
        self._mv_launch(scene, cfg, slots, others, stops)  # (11 Dec) the move log
        if self._signature_takes_over(scene, cfg, slots, others):
            old = self._scene_signature(scene)  # (9 Dec) the scene's own time signature, also when the clips go out one by one
            if old and song.is_playing:
                # (11 Dec, SeihQN: Live's metronome only changes when the new scene starts) the E16's boxes keep the old metre
                # until the launch lands on the new metre's first bar line, then turn over there
                try:
                    land = float(song.current_song_time) + self._launch_landing_s(quant) * float(song.tempo) / 60.0
                    self._bb_hold = {"num": old[0], "den": old[1], "shift": old[2], "until": land}
                    self.log_message(LOG_PREFIX + "beat boxes: keep %d/%d until the new scene lands (song %.2f)" % (old[0], old[1], land))
                except Exception:
                    self._bb_hold = None
        if slots is None:  # (10 Dec, SeihQN) what this launch goes with: lit on its Start tiles while it plays
            self.__dict__.setdefault("_scene_ie", {})[self._ie_key(scene)] = dict((k, cfg.get(k)) for k in START_KEYS)
        if slots is None and others and self.__dict__.get("_unsync"):  # (5 Dec) a real launch (not an automatic change): back in step first
            self._unsync_back()
        # (6 Dec) Clock: Local = each clip's own launch; Scene / Section = new clips line up to that clock. A full launch that
        # starts a new clock (a scene; a section that isn't the running one; a Restart) starts everything from the top there
        clock = int(cfg["legato"])
        legato = bool(cfg.get("_inplace")) and clock == 0  # Restart in place on Local: Live's own legato
        phrase = clock in (1, 2)  # (6 Dec) on a clock, Restart in place = every playing clip back onto the clock
        mc = None
        if CLOCK_MODEL == "multi":
            mc = self._mc_launch(scene, cfg, quant, slots, others)  # (13 Dec) a clock per section / scene: which one, started / read / running
            new_clock = mc["new"]
        else:
            new_clock = phrase and not cfg.get("_inplace") and self._clock_new(scene, clock, slots is None and others, cfg.get("_restart"))
            if new_clock and not (slots is None and others) and self._clock_infer(scene, clock, slots):
                new_clock = False  # (6 Dec) a swap / pool pick of a section that already plays: its clock read from it, not started anew
            if new_clock and not cfg.get("_restart") and clock == 2 and (slots is None and others) \
                    and any(sl.has_clip and slot_playing(sl) for sl in scene.clip_slots) and self._clock_infer(scene, clock, None):
                # (9 Dec, SeihQN: "a sudden jump in the clip") back to a section whose clips still play (A -> B -> A again): they
                # keep their own clock. A new one at the launch put them whole beats off it, and the safety net jumped them back
                new_clock = False
                self.log_message(LOG_PREFIX + "clock: %s's clips still play - their clock goes on" % getattr(scene, "name", "?"))
            if phrase:
                self._local_hold(False)  # a launch on a Scene / Section clock: clocks are read and kept again
            if clock == 0 and slots is None and others:
                # (9 Dec, SeihQN: "the clips on their own watch") Clock = Local: no clock at all from here on - nothing is lined up
                # or moved by the safety net until a launch on a Scene / Section clock starts one again
                # (9 Dec, SeihQN: "there was still a correction") ... and no clock read back from the playing clips either
                self._local_hold(True)
                if self.__dict__.get("_clock") is not None:
                    self._clock = None
                    self.log_message(LOG_PREFIX + "clock: %s is Local - no clock, clips on their own timing" % getattr(scene, "name", "?"))
            if new_clock:
                self._clock_start(scene, clock, quant)
            elif phrase:
                cur_ = self.__dict__.get("_clock")
                if cur_ is None or cur_.get("key") != self._clock_key(scene, clock):
                    self._clock_infer(scene, clock, slots)  # (6 Dec) no clock for what plays (a reload forgets it): read it from the playing clips
        aligned, tops = [], []
        before = None
        try:
            if quant is not None:
                # (3 Dec) the user's own Quantization is kept once: launches close together (Shuffle, Evolve, a push)
                # must not take a borrowed value for it and leave Live's Quantization changed
                if self.__dict__.get("_quant_user") is None:
                    aq = self.__dict__.get("_align_q")
                    self._quant_user = aq if aq is not None else song.clip_trigger_quantization  # (6 Dec) never a jump's brief 0
                before = self._quant_user
                song.clip_trigger_quantization = quant
            if stops:
                tracks_ = self._scene_all_tracks()
                for slot in stops:
                    try:
                        i = list(scene.clip_slots).index(slot)
                        if i < len(tracks_):
                            tracks_[i].stop_all_clips()  # on the timing (Live's launch quantization, set above)
                    except Exception as error:
                        self.log_message(LOG_PREFIX + "random stop: %r" % (error,))
            keep = (legato or phrase) and not cfg.get("_restart") and any(slot.has_clip and slot_playing(slot) for slot in scene.clip_slots)
            scope = self._scene_scope(scene)  # (12 Dec) songs: the launch leaves other songs' tracks alone (clip by clip)
            if scope is not None and others and not cfg.get("_inplace") and self._other_songs_mode(scene, cfg) == "stop":
                self._stop_other_songs(scene, scope)  # (13 Dec, SeihQN) on the launch's timing (Live's quantization, set above)
            if slots is None and others and cfg["others"] == 0 and not (SB_ROW3 and cfg["trk"]) and not keep and not phrase and scope is None:  # (6 Dec) a clock: clip by clip (the ones started from the top measure the lag)
                try:
                    self._mark_fired(list(scene.clip_slots))
                    scene.fire(force_legato=legato)
                except Exception:
                    scene.fire()
                return
            tracks = self._scene_all_tracks()
            for i, slot in enumerate(scene.clip_slots):
                track = tracks[i] if i < len(tracks) else None
                if track is None or getattr(track, "is_foldable", False):
                    continue  # a group's own slot: its tracks are handled one by one
                if scope is not None and i not in scope:
                    continue  # (12 Dec) another song's track: left alone
                if slot.has_clip:
                    if keep and slot_playing(slot) and (slots is None or slot in slots):
                        if phrase and not new_clock and not self._track_free(track):
                            aligned.append(slot)  # (3 Dec) kept, but put back on the clock if it drifted off it
                        continue  # (2 Dec) Legato: a clip that already plays is left alone - relaunching it cuts its sounding notes (MIDI)
                    if slots is None or slot in slots:
                        if phrase and (self._track_free(track) or new_clock):
                            self._slot_fire(slot, False)  # (3 Dec) Free / (6 Dec) a new clock: from the top, on the Countdown
                            tops.append(slot)
                        elif phrase and getattr(track, "playing_slot_index", -1) is not None and getattr(track, "playing_slot_index", -1) >= 0:
                            # (6 Dec) the track already plays on the clock: Live's own legato starts the new clip exactly where the
                            # old one is - no start from the top and a jump 0.15 beat later (heard as the shuffles drifting)
                            self._slot_fire(slot, True)
                            aligned.append(slot)  # (only moved if its length makes it land off the clock)
                        else:
                            self._slot_fire(slot, legato)
                            if phrase:
                                aligned.append(slot)
                            elif not legato:
                                tops.append(slot)  # (5 Dec) started from the top by Live: a clean measure of the lag
                    continue
                if not others:
                    continue
                mode = self._scene_track_mode(cfg, track)
                try:
                    if mode == "Local":
                        if getattr(slot, "has_stop_button", True):
                            slot.fire()  # an empty slot with a stop button stops the track (on the timing)
                    elif mode == "Stop":
                        if getattr(track, "playing_slot_index", -1) >= 0 or getattr(track, "fired_slot_index", -1) >= 0:
                            track.stop_all_clips()  # on the timing (Live's launch quantization, set above)
                except Exception as error:
                    self.log_message(LOG_PREFIX + "scene launch, track %s: %r" % (getattr(track, "name", "?"), error))
        finally:
            if before is not None:
                self.schedule_message(1, Notify(self._scene_quant_restore, before))
            if mc is not None:
                self._mc_after(scene, mc, slots)  # (13 Dec) which clock each launched clip follows; the clocks it is the first of start
            cur_ = mc["clock"] if mc is not None else self.__dict__.get("_clock")
            if tops and new_clock and cur_ is not None:
                cur_["tops"] = list(tops)  # (6 Dec) this clock's clips started from the top: the only fair measure of the lag
            if tops:  # (5 Dec) measure the lag first, on clips Live started from the top (always on the grid)
                try:
                    land = float(song.current_song_time) + self._launch_landing_s(quant) * float(song.tempo) / 60.0  # the grid point they start on
                except Exception:
                    land = None
                if land is not None:
                    self._later(self._launch_landing_s(quant) + PHRASE_ALIGN_AFTER_S * 0.5, lambda: self._phrase_calibrate(tops, land), key=("phrasecal", scene))
            if aligned:  # (3 Dec) just after they start: into the playing phrase
                # (11 Dec, SeihQN: Pad 6 beats off when Restart in position and a shuffle landed in the same second, 10 Dec 20:47)
                # a second launch before the line-up ran used to REPLACE it: now its clips are added to the waiting ones
                pend = self.__dict__.setdefault("_align_pending", {})
                pkey = ("phrase", scene)
                waiting = pend.get(pkey) or []
                pend[pkey] = waiting + [sl for sl in aligned if not any(sl is x for x in waiting)]

                def _align_waiting(pkey=pkey):
                    slots_ = (self.__dict__.get("_align_pending") or {}).pop(pkey, None)
                    if slots_:
                        if mc is not None:
                            self._phrase_align(slots_, clock=mc["key"])  # (13 Dec) onto ITS clock
                        else:
                            self._phrase_align(slots_)
                self._later(self._launch_landing_s(quant) + PHRASE_ALIGN_AFTER_S, _align_waiting, key=pkey)

    # ---------- (3 Dec) Phrase Legato and the tracks' Sync
    def _track_free(self, track):
        """Sync = Free (kept in the set per track): its clips start from the top, never jump into the phrase."""
        try:
            return bool(track.get_data(SYNC_KEY, 0))
        except Exception:
            return False

    def _track_set_free(self, track, free):
        try:
            track.set_data(SYNC_KEY, 1 if free else 0)
        except Exception as error:
            self.log_message(LOG_PREFIX + "sync: %r" % (error,))

    @staticmethod
    def _loop_len(clip):
        try:
            if getattr(clip, "looping", True):
                return float(clip.loop_end - clip.loop_start)
            return float(clip.length)
        except Exception:
            return 0.0

    def _phrase_ref(self, skip):
        """The phrase: the longest clip that plays (not one just launched). None: nothing plays."""
        best, ref = 0.0, None
        for track in self._scene_all_tracks():
            try:
                k = track.playing_slot_index
                if k is None or k < 0:
                    continue
                slot = track.clip_slots[k]
                if slot in skip or not slot.has_clip:
                    continue
                length = self._loop_len(slot.clip)
                if length > best:
                    best, ref = length, slot.clip
            except Exception:
                pass
        return ref, best

    def _phrase_calibrate(self, slots, land):
        """(5 Dec) The lag (how far behind the song Live reports clip positions) measured on clips Live has just started
        from the top: they are on the grid by definition, so whatever they show is the lag - never a clip that was off."""
        song = self.song()
        if not song.is_playing:
            return
        rel = float(song.current_song_time)
        samples = []
        for slot in slots:
            try:
                if not slot.has_clip or not slot_playing(slot):
                    continue
                clip = slot.clip
                length = self._loop_len(clip)
                start = float(clip.loop_start) if getattr(clip, "looping", True) else float(getattr(clip, "start_marker", 0.0))
                now = float(clip.playing_position)
                if length <= 0 or now - start > 2.0:  # (only a clip that has just begun)
                    continue
                samples.append((now - start) - (rel - land))  # reported position - real time since it started on the grid
            except Exception:
                pass
        samples = sorted(x for x in samples if abs(x) <= 1.0)
        if samples:
            self._phrase_lag_cal = samples[len(samples) // 2]
            if SCENE_DEBUG:
                self.log_message(LOG_PREFIX + "phrase lag measured %.2f beats (%d clips started from the top)" % (self._phrase_lag_cal, len(samples)))

    def _clock_key(self, scene, clock):
        """Which clock a launch belongs to: the scene itself (Scene) or its section (Section)."""
        if clock == 1:
            return ("scene", self._scene_pos(scene) if not isinstance(scene, Section) else ("sec", scene.first))
        if isinstance(scene, Section):
            return ("section", scene.ident, scene.first)
        try:
            pos = list(self.song().scenes).index(scene)
            for section in self._sections():
                if section.first <= pos <= section.last:
                    return ("section", section.ident, section.first)
        except Exception:
            pass
        return ("scene", self._scene_pos(scene))

    def _clock_new(self, scene, clock, full=True, restart=False):
        """Does this launch start a new clock? A launch of another section (Section) / scene (Scene) than the running clock's
        always does - also when its clips come one by one (Clip start Random, a pool pick); a full launch of a scene on
        Scene, or a Restart, too. (6 Dec: a Random section launch had kept the previous section's clock - clips off by
        whole beats, the kick against its copies.)"""
        cur = self.__dict__.get("_clock")
        if cur is None or cur.get("key") != self._clock_key(scene, clock):
            return True
        return bool(full and (restart or clock == 1))

    def _clock_start(self, scene, clock, quant):
        """(6 Dec) A new clock starts where this launch lands."""
        song = self.song()
        try:
            land = float(song.current_song_time) + self._launch_landing_s(quant) * float(song.tempo) / 60.0
        except Exception:
            land = 0.0
        try:
            at = float(song.current_song_time)
        except Exception:
            at = land
        self._clock = {"key": self._clock_key(scene, clock), "origin": land, "mode": clock, "at": at}  # (9 Dec) at: when it was started
        if SCENE_DEBUG:
            self.log_message(LOG_PREFIX + "clock %s starts at beat %.2f" % (self._clock["key"], land))

    def _local_hold(self, on=None):
        """(9 Dec) After a Local launch: no clock is read from the playing clips (the sync check made one and moved
        two of its tracks onto it). Kept over a script reload (this Live run only); a Scene / Section clock launch ends it."""
        import builtins
        if on is not None:
            if bool(on) != bool(builtins.__dict__.get("_e16dj_local_hold")):
                self.log_message(LOG_PREFIX + "clock: %s" % ("Local - the clips keep their own timing, no clock read from them"
                                                         if on else "a Scene / Section clock again"))
            builtins.__dict__["_e16dj_local_hold"] = bool(on)
        return bool(builtins.__dict__.get("_e16dj_local_hold"))

    def _sync_check(self):
        """(6 Dec, diagnosis) Every 4 bars: each playing clip's position against the running clock (and the song), in the log."""
        if CLOCK_MODEL == "multi":
            return self._mc_check()  # (13 Dec) every clip launched on a clock against ITS clock
        cur = self.__dict__.get("_clock")
        song = self.song()
        if not song.is_playing:
            return
        t = float(song.current_song_time)
        bar = float(getattr(song, "signature_numerator", 4) or 4)
        mark = math.floor(t / (4 * bar))
        cur = self._clock_valid()
        if cur is None and mark != self.__dict__.get("_sync_mark") and not self._local_hold():
            sec = self.__dict__.get("_auto_sec")
            if sec is None:  # (after a reload: the section with the most playing clips)
                sec = self._playing_section()
            if sec is not None and self._clock_infer(sec, 2):  # (no clock after a reload: read it from the playing section)
                cur = self.__dict__.get("_clock")
        if cur is None:
            return
        if mark == self.__dict__.get("_sync_mark"):
            return
        self._sync_mark = mark
        rel = t - cur["origin"]
        parts = []
        # (6 Dec) Live's own launches: a clip that started since the last check without the script (a follow action, a launch
        # in Live's own window) is left where Live started it, as long as it plays (scene 14's build "starts but then jumps")
        seen = self.__dict__.get("_sync_seen")
        own = self.__dict__.setdefault("_live_own", {})
        now_seen = {}
        new_own = False
        outside = {}  # (10 Dec) started without the script since the last check
        for i, track in enumerate(self._scene_all_tracks()):
            try:
                k = track.playing_slot_index
                if k is None or k < 0 or getattr(track, "is_foldable", False):
                    own.pop(i, None)
                    continue
                now_seen[i] = k
                if own.get(i) is not None and own[i] != k:
                    own.pop(i, None)
                if seen is not None and seen.get(i) != k and not self._fired_by_us(track.clip_slots[k]):
                    outside[i] = k
            except Exception:
                pass
        if outside:
            # (10 Dec, SeihQN: "why piano out of sync?" - no follow actions in the set, the clip's start unexplained) a clip in the
            # running clock's rows, while other clips of that clock play, goes on the clock like the rest; only a clip
            # outside it (or the clock's only clips) stays where it started
            scenes_ = list(song.scenes)
            on_clock = lambda k: k < len(scenes_) and self._clock_key(scenes_[k], cur["mode"]) == cur["key"]
            others_on = [i for i, k in now_seen.items() if i not in outside and i not in own and on_clock(k)]
            joined = []
            for i, k in outside.items():
                if on_clock(k) and others_on:
                    joined.append(i)
                else:
                    own[i] = k
                    new_own = True
            if joined:
                self.log_message(LOG_PREFIX + "clock check: started outside the script, kept on the clock: %s" % ", ".join(
                    "%s (%s)" % (self._scene_all_tracks()[i].name[:10], self._scene_all_tracks()[i].clip_slots[outside[i]].clip.name) for i in joined))
        self._sync_seen = now_seen
        if new_own:
            self.log_message(LOG_PREFIX + "clock check: started by Live itself, left as is: %s" % ", ".join(
                "%s (%s)" % (self._scene_all_tracks()[i].name[:10], self._scene_all_tracks()[i].clip_slots[k].clip.name) for i, k in own.items()))
            scenes_ = list(song.scenes)
            mine = [i for i, k in now_seen.items() if i not in own and k < len(scenes_) and self._clock_key(scenes_[k], cur["mode"]) == cur["key"]]
            ours = [i for i, k in own.items() if k < len(scenes_) and self._clock_key(scenes_[k], cur["mode"]) == cur["key"]]
            if ours and not mine:  # only Live's own clips play on this clock: the clock follows them (no jump, later launches line up)
                if self._clock_infer(scenes_[own[ours[0]]], cur["mode"]):
                    cur = self.__dict__.get("_clock") or cur
                    rel = t - cur["origin"]
        for i_, track in enumerate(self._scene_all_tracks()):
            try:
                k = track.playing_slot_index
                if k is None or k < 0 or getattr(track, "is_foldable", False):
                    continue
                clip = track.clip_slots[k].clip
                length = self._loop_len(clip)
                if length <= 0:
                    continue
                start = float(clip.loop_start) if getattr(clip, "looping", True) else 0.0
                now = float(clip.playing_position)
                off = ((now - (start + rel % length) + length / 2.0) % length) - length / 2.0
                us = (self.__dict__.get("_unsync") or {}).get(self._track_key(track)) or {}
                off -= float(us.get("off", 0.0) or 0.0)  # (8 Dec) Unsync's own offset is meant: not drift
                warp = "" if getattr(clip, "is_midi_clip", False) else ("" if getattr(clip, "warping", True) else " UNWARPED")
                parts.append([track.name[:10], off, " free" if self._track_free(track) else (" live" if own.get(i_) == k else ""), warp, length, i_, k])
            except Exception:
                pass
        fr = sorted(p_[1] - round(p_[1]) for p_ in parts if not p_[2])
        mid = fr[len(fr) // 2] if fr else 0.0  # Live's reporting delay (the fraction part): every track shown against the clock
        off_slots = []
        for i_, track in enumerate(self._scene_all_tracks()):  # (6 Dec) the safety net: a clip of this clock off it goes back on
            try:
                k = track.playing_slot_index
                if k is None or k < 0 or getattr(track, "is_foldable", False) or self._track_free(track) or own.get(i_) == k \
                        or self._tc_is_own(track, k):  # (12 Dec) launched on the Clips page: its own clock
                    continue
                if self._clock_key(list(song.scenes)[k], cur["mode"]) != cur["key"]:
                    continue
                off_slots.append(track.clip_slots[k])
            except Exception:
                pass
        wrap = lambda o, L: ((o - mid + L / 2.0) % L) - L / 2.0
        # (8 Dec) the safety net moves a clip only when it is a whole beat or more off AND read the same on the check before
        # (7 Dec: late readings under load moved clips by a third of a beat - heard as skips - and one bad reading moved
        # all 7 tracks by a beat)
        prev = self.__dict__.get("_sync_prev") or {}
        seen_off, confirmed, waiting = {}, [], []
        for n, o, f, w, L, i_, k in parts:
            d = wrap(o, L)
            if f or abs(d) < SYNC_NET_MIN:
                continue
            seen_off[(i_, k)] = d
            p = prev.get((i_, k))
            (confirmed if p is not None and abs(p - d) < 0.25 else waiting).append((n, i_, k, d))
        self._sync_prev = seen_off
        if any(abs(wrap(o, L)) >= PHRASE_TOLERANCE for n, o, f, w, L, i_, k in parts if not f) or SCENE_DEBUG:
            text = " | ".join("%s %+.2f%s%s" % (n, wrap(o, L), f, w) for n, o, f, w, L, i_, k in parts)
            self.log_message(LOG_PREFIX + "clock check at %.1f (clock %.1f, delay %+.2f): %s" % (t, rel, mid, text))
        if waiting:
            self.log_message(LOG_PREFIX + "clock check: off, waiting for the next check to confirm: %s" % ", ".join("%s %+.2f" % (n, d) for n, i_, k, d in waiting))
        tracks_ = self._scene_all_tracks()
        # (9 Dec, SeihQN: "it jumped", 21:39:20) every clip of the clock the same whole beats off = the CLOCK is off, not the
        # clips (a launch right after a time signature change landed a beat from where the script expected it): the clock
        # moves to them - nothing audible - instead of all tracks jumping a beat
        mine = [(i_, k, round(d)) for n, i_, k, d in confirmed
                if i_ < len(tracks_) and any(x == tracks_[i_].clip_slots[k] for x in off_slots)]
        n_clock = sum(1 for n, o, f, w, L, i_, k in parts if not f and i_ < len(tracks_)
                      and any(x == tracks_[i_].clip_slots[k] for x in off_slots))
        if mine and n_clock:
            votes = {}
            for i_, k, r in mine:
                votes[r] = votes.get(r, 0) + 1
            r, c = max(votes.items(), key=lambda kv: kv[1])
            if r and c >= 2 and c >= SYNC_CLOCK_SHARE * n_clock:
                cur["origin"] = float(cur["origin"]) - r
                self._sync_prev = {}
                self.log_message(LOG_PREFIX + "clock check: the clock follows its clips (%d of %d were %+d beats off) - no clip moved" % (c, n_clock, r))
                return
        move = [tracks_[i_].clip_slots[k] for n, i_, k, d in confirmed if i_ < len(tracks_) and any(x == tracks_[i_].clip_slots[k] for x in off_slots)]
        if move:
            self.log_message(LOG_PREFIX + "clock check puts back on the clock (confirmed twice): %s" % ", ".join("%s %+.2f" % (n, d) for n, i_, k, d in confirmed))
            for n, i_, k, d in confirmed:
                self._sync_prev.pop((i_, k), None)
                us = (self.__dict__.get("_unsync") or {}).get(self._track_key(tracks_[i_]))
                if us:
                    us["off"] = 0.0  # its Unsync starts again from the clock
            self._phrase_align(move, whole=True)

    def _clock_valid(self):
        """(7 Dec) The running clock, or None when the song went back before its start (Live stopped and played from
        the top again): that clock is gone - the evening's "out of sync again", every clip said "no clock" for minutes."""
        cur = self.__dict__.get("_clock")
        if cur is None or cur.get("origin") is None:
            return cur
        try:
            # (9 Dec) a new clock's origin is where the launch LANDS, a moment ahead: only a song position before the moment
            # it was started means Live went back (it used to be dropped right after every launch, then read back seconds later)
            start = min(float(cur["origin"]), float(cur.get("at", cur["origin"])))
            if float(self.song().current_song_time) < start - 0.5:
                self._clock = None
                self.log_message(LOG_PREFIX + "clock dropped: the song went back before its start (%.1f < %.1f)"
                                 % (float(self.song().current_song_time), float(cur["origin"])))
                return None
        except Exception:
            pass
        return cur

    def _clock_infer(self, scene, clock, skip=None, pairs=None, share=False, _out=None):
        """(6 Dec) The running scene's / section's clock read from its playing clips (looping, any length, not
        Free, not one being launched now). Every clip votes for where its own start was; the place most of them agree on
        wins (one clip a shuffle put off can't drag the clock - the 6 Dec "3 beats off"); among those, the longest decides.
        Used after a script reload (the clock is not kept), for Restart in place and the first swap of a playing section."""
        song = self.song()
        skip = list(skip or [])
        bar = float(getattr(song, "signature_numerator", 4) or 4)
        t = float(song.current_song_time)
        tracks = self._scene_all_tracks()
        cands = []
        key = self._clock_key(scene, clock)
        scenes = list(song.scenes)
        given = pairs is not None  # (13 Dec) the clips to read from given (the ones that keep playing): any row
        pairs = list(pairs or [])
        for i, track in ([] if given else enumerate(tracks)):  # (6 Dec) every playing clip of this clock - any row of the section, not just this
            try:                            # scene's row (after a reload the section played from several rows: nothing voted,
                k = track.playing_slot_index  # a shuffle started a new clock and 7 tracks were put 3 beats off)
                if k is None or k < 0 or k >= len(scenes) or getattr(track, "is_foldable", False):
                    continue
                if self._clock_key(scenes[k], clock) != key:  # (never compare a Live scene with a Section: Live raises)
                    continue
                pairs.append((i, track.clip_slots[k]))
            except Exception:
                pass
        if not pairs and not given:
            pairs = list(enumerate(scene.clip_slots))
        self._clock_infer_why = None
        why = []
        for i, slot in pairs:
            try:
                if any(x == slot for x in skip) or not slot.has_clip or not slot_playing(slot):
                    continue
                if i < len(tracks) and (self._track_free(tracks[i]) or self._tc_is_own(tracks[i], tracks[i].playing_slot_index)):
                    continue  # (12 Dec: a Clips page launch keeps its own clock)
                clip = slot.clip
                length = self._loop_len(clip)
                if not getattr(clip, "looping", True) or length < 1.0:
                    why.append("%s %s" % (clip.name, "not looping" if length >= 1.0 else "%.2f beats" % length))
                    continue
                start = float(clip.loop_start)
                into = (float(clip.playing_position) - start) % length
                cands.append((t - into, length, clip.name))
            except Exception:
                pass
        if not cands:
            if SCENE_DEBUG:
                self.log_message(LOG_PREFIX + "clock not read: %d playing clips of %s, none fit (%s)" % (len(pairs), key, ", ".join(why) or "-"))
            self._clock_infer_why = "%d playing clips, none fit (%s)" % (len(pairs), ", ".join(why) or "-")
            return False

        # (6 Dec) Any loop length (this set's sections are 18 + 8 beats in 3/4 - the old 1/2/4/8/16-bar rule read nothing and
        # a shuffle started a new clock, 7 tracks put 3 beats off). Each clip only knows its start modulo its own length,
        # so the candidates are every loop start of every clip going back (up to 288 beats); the one most clips fit wins
        # (a clip a shuffle put off can't drag it); a tie: the latest.
        def fits(x, c):
            d = (x - c[0]) % c[1]
            return min(d, c[1] - d) < 0.25
        horizon = 288.0
        best, votes = None, -1
        for c in cands:
            m = 0
            while m * c[1] <= horizon:
                x = c[0] - m * c[1]
                v = sum(1 for o in cands if fits(x, o))
                if v > votes or (v == votes and x > best + 0.25):
                    best, votes = x, v
                m += 1
        if share and votes < SYNC_CLOCK_SHARE * len(cands):
            self._clock_infer_why = "no majority: %d of %d playing clips agree" % (votes, len(cands))
            return False
        who = max((c for c in cands if fits(best, c)), key=lambda c: c[1])
        if _out is not None:  # (13 Dec) multi: the clock goes back to the caller, self._clock untouched
            _out.append({"key": self._clock_key(scene, clock), "origin": best, "mode": clock, "tops": []})
            self.log_message(LOG_PREFIX + "clock read from the playing clips: %d of %d agree (%s, %.0f beats), origin %.2f" % (votes, len(cands), who[2], who[1], best))
            return True
        self._clock = {"key": self._clock_key(scene, clock), "origin": best, "mode": clock, "tops": []}
        self.log_message(LOG_PREFIX + "clock read from the playing clips: %d of %d agree (%s, %.0f beats), origin %.2f" % (votes, len(cands), who[2], who[1], best))
        return True

    # ---------- (15 Dec, SeihQN) the clock selector: Off / Scene / Section (global; see CLOCK_SELECTOR)
    def _clocksel_path(self):
        return os.path.join(os.path.dirname(os.path.abspath(__file__)), CLOCKSEL_FILE)

    def _clocksel(self):
        """The selector: "off" / "scene" / "section" (read once from its file next to tablet_settings.json)."""
        v = self.__dict__.get("_clocksel_v")
        if v is None:
            v = CLOCKSEL_DEFAULT
            try:
                with open(self._clocksel_path()) as handle:
                    got = str(json.load(handle).get("clocksel", "")).lower()
                if got in CLOCKSEL_VALUES:
                    v = got
            except Exception:
                pass
            self._clocksel_v = v
        return v

    def _clocksel_set(self, value):
        """A tap on the tablet: how later launches by hand land. Launches nothing, touches nothing that plays."""
        value = str(value or "").lower()
        if value not in CLOCKSEL_VALUES:
            return False
        old = self._clocksel()
        self._clocksel_v = value
        try:
            with open(self._clocksel_path(), "w") as handle:
                json.dump({"clocksel": value}, handle)
        except Exception as error:
            self.log_message(LOG_PREFIX + "clock selector not stored: %r" % (error,))
        if value != old:
            self.log_message(LOG_PREFIX + "clock selector: %s" % CLOCKSEL_NAMES[value])
            self._mv("clock selector: %s" % CLOCKSEL_NAMES[value], always=True)
            self.show_message(MSG_PREFIX + "clock %s" % CLOCKSEL_NAMES[value])
            self._phone_version += 1
            if self._sb is not None:
                self._sb_labels_sent = None  # the Push wording follows the selector
                try:
                    self._sb_refresh()
                except Exception:
                    pass
        return True

    def _start_of(self, scene, cfg=None):
        """From where a launch by hand starts: 0 = the clip's start (free), 1 = its scene's clock, 2 = its section's clock.
        Selector on: a section (Sections page) always 2, a scene the selector. Off (rollback): the scene's own Start."""
        if not CLOCK_SELECTOR:
            cfg = self._scene_cfg(scene) if cfg is None else cfg
            return int(cfg.get("legato", 0) or 0)
        if isinstance(scene, Section):
            return 2
        return CLOCKSEL_START[self._clocksel()]

    def _start_note(self, text, start, scene=None):
        """Live's log: which position a launch by hand used (launch-line style)."""
        where = ("from the clip's start", "in position on its scene's clock", "in position on its section's clock")[max(0, min(2, int(start)))]
        sel = "Sections page: section clock" if isinstance(scene, Section) else "clock selector %s" % CLOCKSEL_NAMES[self._clocksel()]
        page = PAGE_NAMES[self._page] if 0 <= self._page < len(PAGE_NAMES) else "?"
        self.log_message(LOG_PREFIX + "E16 %s: %s (%s), %s page, song %.2f"
                         % (text, where, sel, page, float(getattr(self.song(), "current_song_time", 0.0))))

    def _clock_join(self, slot):
        """(6 Dec) A clip launched by hand on the Grid that belongs to the running clock (its scene / section): into it."""
        if CLOCK_MODEL == "multi":
            return self._mc_join(slot)  # (13 Dec) its section's clock (started if none runs), unless Free / Clock: Own
        cur = self.__dict__.get("_clock")
        if cur is None or slot is None or not slot.has_clip:
            return
        try:
            scenes = list(self.song().scenes)
            row = next((k for k, sc in enumerate(scenes) if slot in list(sc.clip_slots)), None)
            if row is None:
                return
            if self._clock_key(scenes[row], cur["mode"]) != cur["key"]:
                return
            track = next((t for t in self.song().tracks if slot in list(t.clip_slots)), None)
            if track is None or self._track_free(track):
                return
        except Exception:
            return
        self._later(self._launch_landing_s(None) + PHRASE_ALIGN_AFTER_S, lambda: self._phrase_align([slot]), key=("phrase", "hand"))

    # ---------- (13 Dec, SeihQN: "clocks") CLOCK_MODEL = "multi": a clock per section and per scene
    # A clock starts the first time anything in it starts playing (a clip pushed on Scenes / Sections, a scene or section
    # launch, a pool pick / shuffle), where that start lands, from the top. Several run at once. It keeps running while any of
    # its clips plays (a clip launched on the Clips page or on a Clock: Own track doesn't count) and ends when none does.
    # Launches never reset it; only Push = Restart starts it again. The Start setting (stored "legato": 0 / 1 / 2) says how a
    # launch relates to a clock: Free = Live's launch quantization, from the top, never lined up, never clears a clock (a clock
    # it is the first of starts with it); Scene clock / Section clock = lines up on its scene's / section's clock (starts it
    # when it isn't running). The clock check only looks at clips launched ON a clock, each against its own clock
    # (remembered per playing clip: _mc_follow_d[track] = (slot number, clock key or None = free)).
    MC_KEEP_NAME = "_e16dj_clocks_keep"

    def _mc_clocks(self):
        """{clock key: {"key", "origin", "mode", "at", "tops", "first"}} - the running clocks."""
        clocks = self.__dict__.get("_mc_clocks_d")
        if clocks is None:
            clocks = self._mc_clocks_d = {}
            self._mc_follow_d = {}
            self._mc_follow_prev_d = {}  # (15 Dec) what a still-playing clip followed before a new launch on its track
            self._mc_restore()
        return clocks

    def _mc_follow(self):
        self._mc_clocks()
        return self._mc_follow_d

    def _mc_keep(self):
        """Over a script reload (this Live run only): the running clocks and which clock each playing clip follows."""
        if CLOCK_MODEL != "multi" or self.__dict__.get("_mc_clocks_d") is None:
            return
        try:
            import builtins
            tracks = self._scene_all_tracks()
            follow = []
            for track, (k, key) in list(self._mc_follow_d.items()):
                i = next((n for n, t in enumerate(tracks) if t == track), None)
                if i is not None:
                    follow.append((i, self._track_key(track), k, key))
            builtins.__dict__[self.MC_KEEP_NAME] = {"t": time.time(), "clocks": dict(self._mc_clocks_d), "follow": follow}
        except Exception as error:
            self.log_message(LOG_PREFIX + "clocks keep: %r" % (error,))

    def _mc_restore(self):
        try:
            import builtins
            keep = builtins.__dict__.pop(self.MC_KEEP_NAME, None)
        except Exception:
            keep = None
        if not keep or time.time() - float(keep.get("t", 0.0)) > 600.0:
            return
        try:
            tracks = self._scene_all_tracks()
            self._mc_clocks_d.update(keep.get("clocks") or {})
            for i, name, k, key in keep.get("follow") or []:
                if i < len(tracks) and self._track_key(tracks[i]) == name:
                    self._mc_follow_d[tracks[i]] = (k, key)
            if self._mc_clocks_d:
                self.log_message(LOG_PREFIX + "clocks kept over the reload: %s" % ", ".join(self._mc_name(k) for k in self._mc_clocks_d))
        except Exception as error:
            self.log_message(LOG_PREFIX + "clocks restore: %r" % (error,))

    def _mc_name(self, key):
        """A clock's name for the log: "section Intro", "scene Drop"."""
        try:
            if key[0] == "section":
                sec = next((x for x in self._sections() if x.ident == key[1]), None)
                return "section %s" % (sec.name if sec is not None else str(key[1]).split("|")[0])
            if isinstance(key[1], tuple):
                sec = next((x for x in self._sections() if x.first == key[1][1]), None)
                return "scene clock of section %s" % (sec.name if sec is not None else key[1][1] + 1)
            return "scene %s" % ((getattr(list(self.song().scenes)[key[1]], "name", "") or "").strip() or key[1] + 1)
        except Exception:
            return str(key)

    def _mc_rows(self, key):
        """The scene rows a clock covers (a section: all its scenes)."""
        try:
            if key[0] == "section":
                secs = self._sections()
                sec = next((x for x in secs if x.ident == key[1] and x.first == key[2]), None) \
                    or next((x for x in secs if x.ident == key[1]), None)
                return list(range(sec.first, sec.last + 1)) if sec is not None else []
            if isinstance(key[1], tuple):
                sec = next((x for x in self._sections() if x.first == key[1][1]), None)
                return list(range(sec.first, sec.last + 1)) if sec is not None else []
            return [key[1]] if key[1] >= 0 else []
        except Exception:
            return []

    def _mc_get(self, key):
        """The running clock with this key, or None (dropped when the song went back before its start)."""
        if key is None:
            return None
        clocks = self._mc_clocks()
        cur = clocks.get(key)
        if cur is None:
            return None
        try:
            start = min(float(cur["origin"]), float(cur.get("at", cur["origin"])))
            now = float(self.song().current_song_time)
            if now < start - 0.5:
                clocks.pop(key, None)
                self.log_message(LOG_PREFIX + "clock %s dropped: the song went back before its start (%.1f < %.1f)"
                                 % (self._mc_name(key), now, float(cur["origin"])))
                return None
        except Exception:
            pass
        return cur

    def _mc_alive(self, key, cur):
        """Does anything of this clock play (or wait to start)? Clips page launches and Clock: Own tracks don't count."""
        try:
            if float(self.song().current_song_time) < float(cur.get("origin") or 0.0) + 1.0:
                return True  # its launch hasn't landed yet
        except Exception:
            pass
        rows = self._mc_rows(key)
        if not rows:
            return False
        for track in self._scene_all_tracks():
            try:
                k = track.playing_slot_index
                f = getattr(track, "fired_slot_index", -1)  # a clip of it waiting to start
                hit = k if (k is not None and k in rows and slot_playing(track.clip_slots[k])) else \
                    f if (f is not None and f in rows) else None
                if hit is None or getattr(track, "is_foldable", False) or self._track_free(track) or self._tc_is_own(track, hit):
                    continue
                return True
            except Exception:
                pass
        return False

    def _mc_prune(self):
        """Clocks whose clips have all stopped end."""
        clocks = self._mc_clocks()
        for key in list(clocks):
            cur = self._mc_get(key)
            if cur is not None and not self._mc_alive(key, cur):
                clocks.pop(key, None)
                self.log_message(LOG_PREFIX + "clock %s ends (nothing of it plays)" % self._mc_name(key))

    def _mc_landing(self, quant):
        song = self.song()
        try:
            return float(song.current_song_time) + self._launch_landing_s(quant) * float(song.tempo) / 60.0
        except Exception:
            return float(getattr(song, "current_song_time", 0.0) or 0.0)

    def _mc_start(self, key, mode, origin, first, why=None):
        """A clock starts (or starts again: Restart) at `origin`."""
        try:
            at = float(self.song().current_song_time)
        except Exception:
            at = float(origin)
        cur = {"key": key, "origin": float(origin), "mode": mode, "at": at, "tops": [], "first": first}
        self._mc_clocks()[key] = cur
        self.log_message(LOG_PREFIX + "clock %s starts at beat %.2f (first: %s)%s"
                         % (self._mc_name(key), float(origin), first, " - %s" % why if why else ""))
        return cur

    def _mc_infer(self, scene, mode, pairs=None, share=False, first=""):
        """A clock read from playing clips (pairs given: only those; else every playing clip of its rows)."""
        out = []
        if not self._clock_infer(scene, mode, None, pairs=pairs, share=share, _out=out) or not out:
            return None
        cur = out[0]
        try:
            cur["at"] = float(self.song().current_song_time)
        except Exception:
            cur["at"] = cur["origin"]
        cur["first"] = first
        self._mc_clocks()[cur["key"]] = cur
        return cur

    def _mc_where(self, slot, tracks=None, scenes=None):
        """(track index, row) of a clip slot, or (None, None)."""
        tracks = self._scene_all_tracks() if tracks is None else tracks
        for i, track in enumerate(tracks):
            try:
                slots_ = list(track.clip_slots)
            except Exception:
                continue
            for k, x in enumerate(slots_):
                if x is slot:
                    return i, k
        for i, track in enumerate(tracks):
            try:
                for k, x in enumerate(track.clip_slots):
                    if x == slot:
                        return i, k
            except Exception:
                pass
        return None, None

    def _mc_locate(self, scene, slot, tracks):
        """(track index, row) of a slot launched with this scene / section - found in its own rows first (cheap)."""
        try:
            mine = list(scene.clip_slots)
            i = next((n for n, x in enumerate(mine) if x is slot), None)
            if i is None:
                i = next((n for n, x in enumerate(mine) if x == slot), None)
            if i is not None and i < len(tracks):
                if isinstance(scene, Section):
                    for r in range(scene.first, scene.last + 1):
                        if tracks[i].clip_slots[r] == slot:
                            return i, r
                else:
                    pos = self._scene_pos(scene)
                    if pos >= 0:
                        return i, pos
        except Exception:
            pass
        return self._mc_where(slot, tracks)

    def _clock_staying(self, scene, cfg):
        """(13 Dec, from the clockkeep patch) The clips that keep playing through this full launch (not replaced or stopped
        by it): [(track index, slot)]. Clock: Own tracks and Clips page launches keep their own timing and are left out."""
        out = []
        try:
            tracks = self._scene_all_tracks()
            scope = self._scene_scope(scene)
            slots_ = list(scene.clip_slots)
            for i, track in enumerate(tracks):
                if getattr(track, "is_foldable", False) or (scope is not None and i not in scope):
                    continue
                k = getattr(track, "playing_slot_index", -1)
                if k is None or k < 0 or self._track_free(track) or self._tc_is_own(track, k):
                    continue
                mine = slots_[i] if i < len(slots_) else None
                if mine is not None and mine.has_clip:
                    if not slot_playing(mine):
                        continue  # replaced by this launch
                else:
                    mode = self._scene_track_mode(cfg, track)
                    if mode == "Stop" or (mode == "Local" and mine is not None and getattr(mine, "has_stop_button", True)):
                        continue  # stops with this launch
                out.append((i, track.clip_slots[k]))
        except Exception as error:
            self.log_message(LOG_PREFIX + "clock staying clips: %r" % (error,))
        return out

    def _mc_besides(self, scene, skip_tracks):
        """The clips that keep playing beside a launch of only some tracks: [(track index, slot)]."""
        out = []
        try:
            tracks = self._scene_all_tracks()
            scope = self._scene_scope(scene)
            for i, track in enumerate(tracks):
                if i in skip_tracks or getattr(track, "is_foldable", False) or (scope is not None and i not in scope):
                    continue
                k = getattr(track, "playing_slot_index", -1)
                if k is None or k < 0 or self._track_free(track) or self._tc_is_own(track, k):
                    continue
                if slot_playing(track.clip_slots[k]):
                    out.append((i, track.clip_slots[k]))
        except Exception as error:
            self.log_message(LOG_PREFIX + "clock playing clips: %r" % (error,))
        return out

    def _mc_launch(self, scene, cfg, quant, slots, others):
        """A scene / section launch (or a pool pick, shuffle, Clip start Random): the clock it lines up on, read or started.
        -> {"key": the clock it follows (None: Free), "clock": that clock, "new": started fresh (its clips from the top)}"""
        clock = int(cfg["legato"])
        full = slots is None and others
        restart, inplace = bool(cfg.get("_restart")), bool(cfg.get("_inplace"))
        self._mc_prune()
        land = self._mc_landing(quant)
        what = (getattr(scene, "name", "") or "?").strip() or "?"
        if slots is not None:
            names = [sl.clip.name for sl in slots if getattr(sl, "has_clip", False)][:3]
            what = "%s (%s)" % (what, ", ".join(names) or "-")
        out = {"key": None, "clock": None, "new": False, "land": land, "what": what, "mode": clock, "restart": restart}
        if clock not in (1, 2):
            self.log_message(LOG_PREFIX + "%s free, not lined up%s" % (what, " (Restart)" if restart else ""))
            return out
        key = self._clock_key(scene, clock)
        out["key"] = key
        cur = self._mc_get(key)
        if inplace:
            if cur is None:
                cur = self._mc_infer(scene, clock, first="%s (restart in position)" % what)
            out["clock"] = cur
            if cur is not None:
                self.log_message(LOG_PREFIX + "%s back on %s (restart in position)" % (what, self._mc_name(key)))
            return out
        if cur is not None and not restart:
            out["clock"] = cur
            self.log_message(LOG_PREFIX + "%s lines up on %s (origin %.2f)" % (what, self._mc_name(key), float(cur["origin"])))
            return out
        why = "Restart" if restart else None
        if not restart and CLOCK_READ_PLAYING:
            if full:
                pairs = self._clock_staying(scene, cfg)
            else:
                tracks = self._scene_all_tracks()
                pairs = self._mc_besides(scene, set(self._mc_locate(scene, sl, tracks)[0] for sl in (slots or [])))
            if pairs:
                cur = self._mc_infer(scene, clock, pairs=pairs, share=True, first=what)
                if cur is not None:
                    out["clock"] = cur
                    self.log_message(LOG_PREFIX + "clock %s read from %d playing clips (origin %.2f) - %s lines up on it, nothing moved"
                                     % (self._mc_name(key), len(pairs), float(cur["origin"]), what))
                    return out
                why = "not read from the playing clips: %s" % (self.__dict__.get("_clock_infer_why") or "they don't agree")
            else:
                why = "nothing else plays"
        out["clock"] = self._mc_start(key, clock, land, what, why)
        out["new"] = True
        return out

    def _mc_others_follow(self, key, tracks_out):
        """Does a playing clip outside these tracks follow this clock?"""
        tracks = self._scene_all_tracks()
        for track, (k, key_) in list(self._mc_follow().items()):
            try:
                if key_ != key or getattr(track, "playing_slot_index", -1) != k:
                    continue
                i = next((n for n, t in enumerate(tracks) if t == track), None)
                if i is not None and i not in tracks_out:
                    return True
            except Exception:
                pass
        return False

    def _mc_after(self, scene, mc, slots):
        """After a launch: each launched clip remembers its clock (None = free); the clocks of its scene and section that
        don't run yet start with it (at the clock it lines up on, else where it lands). Push = Restart: those clocks start
        again too, when no clip outside this launch follows them."""
        try:
            tracks = self._scene_all_tracks()
            scenes = list(self.song().scenes)
            scope = self._scene_scope(scene)
            follow = self._mc_follow()
            key, cur = mc["key"], mc["clock"]
            origin = float(cur["origin"]) if cur is not None else float(mc["land"])
            launched, touched = [], []
            for slot in (list(slots) if slots is not None else list(scene.clip_slots)):
                if slot is None or not getattr(slot, "has_clip", False):
                    continue
                i, row = self._mc_locate(scene, slot, tracks)
                if i is None or row is None or getattr(tracks[i], "is_foldable", False) or (scope is not None and i not in scope):
                    continue
                launched.append(i)
                track = tracks[i]
                own = self._track_free(track)
                self._mc_follow_note(track, row)  # (15 Dec) the clip still playing keeps its clock mark until it stops
                follow[track] = (row, None if (own or key is None or cur is None) else key)
                self.__dict__.setdefault("_mc_land_d", {})[track] = (row, float(mc["land"]))  # (15 Dec, 2b) where it lands: the tile's "fw"
                if own:
                    continue  # Clock: Own: no clock starts with it
                for mode_ in (1, 2):
                    k_ = self._clock_key(scenes[row], mode_)
                    if k_ != key and not any(k_ == x[0] for x in touched):
                        touched.append((k_, mode_))
            if mc["mode"] not in (1, 2) and mc["restart"] and launched:
                k_ = self._clock_key(scene, 2 if isinstance(scene, Section) else 1)
                if not any(k_ == x[0] for x in touched):
                    touched.append((k_, 2 if isinstance(scene, Section) else 1))
            for k_, mode_ in touched:
                c_ = self._mc_get(k_)
                if c_ is None:
                    self._mc_start(k_, mode_, origin, mc["what"])
                elif mc["restart"] and not self._mc_others_follow(k_, set(launched)):
                    self._mc_start(k_, mode_, float(mc["land"]), mc["what"], "Restart")
        except Exception as error:
            self.log_message(LOG_PREFIX + "clocks after launch: %r" % (error,))

    def _mc_join(self, slot):
        """A single clip pushed on the Scenes page (or a group's row there): lines up on its section's clock if it runs, else
        starts it - unless its scene is Start = Free or its track Clock: Own (then: from the top on Live's quantization)."""
        if slot is None or not getattr(slot, "has_clip", False):
            return
        try:
            tracks = self._scene_all_tracks()
            scenes = list(self.song().scenes)
            i, row = self._mc_where(slot, tracks)
            if i is None or row is None or row >= len(scenes):
                return
            track, scene = tracks[i], scenes[row]
        except Exception:
            return
        follow = self._mc_follow()
        what = "%s (%s, one clip)" % (getattr(slot.clip, "name", "?"), getattr(track, "name", "?"))
        if self._track_free(track):
            self._mc_follow_note(track, row)  # (15 Dec) the clip still playing keeps its clock mark until it stops
            follow[track] = (row, None)
            self.log_message(LOG_PREFIX + "%s free, not lined up (Clock: Own)" % what)
            return
        self._mc_prune()
        land = self._mc_landing(None)
        try:
            start = self._start_of(scene) if CLOCK_SELECTOR else int(self._scene_cfg(scene).get("legato", 0) or 0)
        except Exception:
            start = 0
        if CLOCK_SELECTOR:
            self._start_note("launch %s" % what, start, scene)
        if start not in (1, 2):
            self._mc_follow_note(track, row)  # (15 Dec) the clip still playing keeps its clock mark until it stops
            follow[track] = (row, None)
            self.log_message(LOG_PREFIX + "%s free, not lined up" % what)
            origin = land
        else:
            mode = start if CLOCK_SELECTOR else 2  # (15 Dec) Scene: its scene's clock; Section: its section's (before: always the section's)
            key = self._clock_key(scene, mode)
            cur = self._mc_get(key)
            fresh = False
            if cur is None:
                why = None
                if CLOCK_READ_PLAYING:
                    pairs = self._mc_besides(scene, set([i]))
                    if pairs:
                        cur = self._mc_infer(scene, mode, pairs=pairs, share=True, first=what)
                        if cur is not None:
                            self.log_message(LOG_PREFIX + "clock %s read from %d playing clips (origin %.2f) - %s lines up on it, nothing moved"
                                             % (self._mc_name(key), len(pairs), float(cur["origin"]), what))
                        else:
                            why = "not read from the playing clips: %s" % (self.__dict__.get("_clock_infer_why") or "they don't agree")
                    else:
                        why = "nothing else plays"
                if cur is None:
                    cur = self._mc_start(key, mode, land, what, why)
                    fresh = True
            self._mc_follow_note(track, row)  # (15 Dec) the clip still playing keeps its clock mark until it stops
            follow[track] = (row, key)
            origin = float(cur["origin"])
            if not fresh:
                self.log_message(LOG_PREFIX + "%s lines up on %s (origin %.2f)" % (what, self._mc_name(key), origin))
                self._later(self._launch_landing_s(None) + PHRASE_ALIGN_AFTER_S,
                            lambda: self._phrase_align([slot], clock=key), key=("phrase", "hand", i))
        self.__dict__.setdefault("_mc_land_d", {})[track] = (row, float(land))  # (15 Dec, 2b) where it lands: the tile's "fw"
        for mode_ in (1, 2):
            k_ = self._clock_key(scene, mode_)
            if self._mc_get(k_) is None:
                self._mc_start(k_, mode_, origin, what)

    def _mc_check(self):
        """Every 4 bars: each clip launched on a clock against ITS clock. The safety net moves a clip only when it is whole
        beats off and read the same on the check before; when most of a clock's clips are the same whole beats off, the
        clock follows them instead. Free clips, Clock: Own tracks and Clips page launches are never moved."""
        song = self.song()
        if not song.is_playing:
            return
        now_t = time.time()
        if now_t - float(self.__dict__.get("_mc_prune_t", 0.0) or 0.0) >= 1.0:
            self._mc_prune_t = now_t
            self._mc_prune()
        t = float(song.current_song_time)
        bar = float(getattr(song, "signature_numerator", 4) or 4)
        mark = math.floor(t / (4 * bar))
        if mark == self.__dict__.get("_sync_mark"):
            return
        self._sync_mark = mark
        tracks = self._scene_all_tracks()
        scenes = list(song.scenes)
        follow = self._mc_follow()
        clocks = self._mc_clocks()
        # clips started without the script since the last check (a follow action, a launch in Live's own window): on a
        # clock of their row when other clips follow that clock, else left where Live started them
        seen = self.__dict__.get("_sync_seen")
        now_seen = {}
        for i, track in enumerate(tracks):
            try:
                k = track.playing_slot_index
                if k is None or k < 0 or getattr(track, "is_foldable", False):
                    continue
                now_seen[i] = k
                if seen is None or seen.get(i) == k or self._fired_by_us(track.clip_slots[k]):
                    continue
                f = follow.get(track)
                if f is not None and f[0] == k:
                    continue
                joined = None
                if not self._track_free(track) and not self._tc_is_own(track, k) and k < len(scenes):
                    for mode_ in (2, 1):
                        k_ = self._clock_key(scenes[k], mode_)
                        if k_ in clocks and any(t_ is not track and f_[1] == k_ and getattr(t_, "playing_slot_index", -1) == f_[0]
                                                for t_, f_ in list(follow.items())):
                            joined = k_
                            break
                follow[track] = (k, joined)
                self.log_message(LOG_PREFIX + "clock check: %s (%s) started outside the script - %s"
                                 % (track.name[:10], track.clip_slots[k].clip.name,
                                    "follows %s" % self._mc_name(joined) if joined is not None else "left as is"))
            except Exception:
                pass
        self._sync_seen = now_seen
        prev = self.__dict__.get("_sync_prev") or {}
        new_prev = {}
        for key in list(clocks):
            cur = self._mc_get(key)
            if cur is None or t < float(cur["origin"]):
                continue
            rel = t - float(cur["origin"])
            parts = []
            for i_, track in enumerate(tracks):
                try:
                    k = track.playing_slot_index
                    if k is None or k < 0 or getattr(track, "is_foldable", False):
                        continue
                    f = follow.get(track)
                    if f is None or f[0] != k or f[1] != key or self._track_free(track) or self._tc_is_own(track, k):
                        continue
                    clip = track.clip_slots[k].clip
                    length = self._loop_len(clip)
                    if length <= 0:
                        continue
                    start = float(clip.loop_start) if getattr(clip, "looping", True) else 0.0
                    now = float(clip.playing_position)
                    off = ((now - (start + rel % length) + length / 2.0) % length) - length / 2.0
                    us = (self.__dict__.get("_unsync") or {}).get(self._track_key(track)) or {}
                    off -= float(us.get("off", 0.0) or 0.0)  # Unsync's own offset is meant: not drift
                    parts.append((track.name[:10], off, length, i_, k))
                except Exception:
                    pass
            if not parts:
                continue
            fr = sorted(o - round(o) for n, o, L, i_, k in parts)
            mid = fr[len(fr) // 2]  # Live's reporting delay (the fraction part)
            wrap = lambda o, L: ((o - mid + L / 2.0) % L) - L / 2.0
            confirmed, waiting = [], []
            for n, o, L, i_, k in parts:
                d = wrap(o, L)
                if abs(d) < SYNC_NET_MIN:
                    continue
                new_prev[(i_, k)] = d
                p = prev.get((i_, k))
                (confirmed if p is not None and abs(p - d) < 0.25 else waiting).append((n, i_, k, d))
            name = self._mc_name(key)
            if any(abs(wrap(o, L)) >= PHRASE_TOLERANCE for n, o, L, i_, k in parts) or SCENE_DEBUG:
                self.log_message(LOG_PREFIX + "clock check %s at %.1f (clock %.1f, delay %+.2f): %s" % (
                    name, t, rel, mid, " | ".join("%s %+.2f" % (n, wrap(o, L)) for n, o, L, i_, k in parts)))
            if waiting:
                self.log_message(LOG_PREFIX + "clock check %s: off, waiting for the next check to confirm: %s"
                                 % (name, ", ".join("%s %+.2f" % (n, d) for n, i_, k, d in waiting)))
            if not confirmed:
                continue
            votes = {}
            for n, i_, k, d in confirmed:
                votes[round(d)] = votes.get(round(d), 0) + 1
            r, c = max(votes.items(), key=lambda kv: kv[1])
            if r and c >= 2 and c >= SYNC_CLOCK_SHARE * len(parts):
                cur["origin"] = float(cur["origin"]) - r
                for n, i_, k, d in confirmed:
                    new_prev.pop((i_, k), None)
                self.log_message(LOG_PREFIX + "clock check: clock %s follows its clips (%d of %d were %+d beats off) - no clip moved" % (name, c, len(parts), r))
                continue
            self.log_message(LOG_PREFIX + "clock check puts back on clock %s (confirmed twice): %s"
                             % (name, ", ".join("%s %+.2f" % (n, d) for n, i_, k, d in confirmed)))
            move = []
            for n, i_, k, d in confirmed:
                new_prev.pop((i_, k), None)
                us = (self.__dict__.get("_unsync") or {}).get(self._track_key(tracks[i_]))
                if us:
                    us["off"] = 0.0  # its Unsync starts again from the clock
                move.append(tracks[i_].clip_slots[k])
            self._phrase_align(move, whole=True, clock=key)
        self._sync_prev = new_prev

    def _phrase_align(self, slots, tries=0, whole=False, clock=None):
        """Each just-started clip jumps to where the phrase is: the longest playing clip's position, counted in the new
        clip's length (a clip longer than the phrase, or nothing playing: the song's position)."""
        song = self.song()
        if not song.is_playing:
            return
        rel = float(song.current_song_time)
        source = "song"
        rows_ = []
        if CLOCK_MODEL == "multi":  # (13 Dec) the clock these clips follow, given by the caller - never read from the song
            cur = self._mc_get(clock) if clock is not None else None
            if cur is None or cur.get("origin") is None or rel < float(cur["origin"]) - 0.5:
                if SCENE_DEBUG:
                    self.log_message(LOG_PREFIX + "phrase: no running clock (%s), %d clip(s) left as they are"
                                     % (self._mc_name(clock) if clock is not None else "-", len(slots)))
                return
            rel -= float(cur["origin"])
            source = "clock"
            rows_ = self._mc_rows(clock)
        else:
            cur = self._clock_valid()
            if cur is None and not self._local_hold():  # (6 Dec) no clock yet (just after a reload): read it from the playing section first, never the song
                try:
                    sec = self.__dict__.get("_auto_sec")
                    if sec is None:
                        sec = self._playing_section()
                    if sec is not None and self._clock_infer(sec, 2, skip=slots):
                        cur = self.__dict__.get("_clock")
                except Exception:
                    pass
            if cur is not None and cur.get("origin") is not None and rel >= cur["origin"] - 0.5:
                rel -= cur["origin"]  # (6 Dec) the scene's / section's own clock, not the song's bar 1
                source = "clock"
            else:  # (6 Dec) no clock to go by: leave the clips where they are - the song's grid is not the section's ("onto the song" moved 7 tracks)
                if SCENE_DEBUG:
                    self.log_message(LOG_PREFIX + "phrase: no clock, %d clip(s) left as they are" % len(slots))
                return

        def offset(clip):  # how far the clip is from the song grid (beats, + = ahead)
            length = self._loop_len(clip)
            if length <= 0:
                return None, None, None
            start = float(clip.loop_start) if getattr(clip, "looping", True) else float(getattr(clip, "start_marker", 0.0))
            now = float(clip.playing_position)
            return ((now - (start + rel % length) + length / 2.0) % length) - length / 2.0, start, length

        # (6 Dec) Relative alignment: Live reports clip positions delayed (~0.4 beat here) but moves them in real time, so a
        # jump to an absolute position computed from a measured delay lands early - and measuring again made the delay grow
        # (the kick moved back and forth, "the kick went up"). Now: the clips already playing on this clock are the
        # reference, measured at the same moment and in the same way (the delay cancels out); a clip moves only by how far
        # it is off from them, with Live's relative jump.
        tracks = self._scene_all_tracks()
        scenes_ = list(song.scenes)
        kept, launched = [], []
        for track in tracks:
            try:
                k = track.playing_slot_index
                if k is None or k < 0 or getattr(track, "is_foldable", False) or self._track_free(track) or self._tc_is_own(track, k):
                    continue
                if CLOCK_MODEL == "multi":
                    if k not in rows_:
                        continue  # (13 Dec) not in this clock's scene / section: no reference
                elif cur is not None and source == "clock" and (k >= len(scenes_) or self._clock_key(scenes_[k], cur["mode"]) != cur["key"]):
                    continue  # another section's clip: its own clock, not a reference
                slot = track.clip_slots[k]
                if not slot.has_clip:
                    continue
                o = offset(slot.clip)[0]
                if o is not None:
                    (launched if any(x == slot for x in slots) else kept).append(o)
            except Exception:
                pass
        # the anchor is the clock itself (it never moves); Live's reporting delay is a fraction of a beat, read from the
        # FRACTION part of the playing clips' offsets only - a clip whole beats off (Clip start Random, a stray swap) can't
        # shift it (6 Dec: a moving majority let the group wander, one track ended 5-6 beats away)
        last = float(self.__dict__.get("_phrase_lag", 0.0) or 0.0)
        src = kept if kept else (launched if len(launched) >= 2 else [])   # a clip alone never sets it from itself
        fr = [o - round(o) for o in src]
        if fr:
            ref = max(fr, key=lambda v: (sum(1 for o in fr if abs(o - v) < PHRASE_TOLERANCE), -abs(v - last)))  # most agree; a tie: nearest the last
            self._phrase_lag = ref  # remembered: how this Live reports a clip that is on the clock
        else:
            ref = last
        later = []
        for slot in slots:
            try:
                if not slot.has_clip:
                    continue
                if not slot_playing(slot):
                    if tries < 5 and (slot_triggered(slot) or not tries):
                        later.append(slot)  # (6 Dec) Live starts it a hair after our timer: look again (ARP stayed 3 beats off)
                    continue
                clip = slot.clip
                off, start, length = offset(clip)
                if off is None:
                    continue
                delta = ((off - ref + length / 2.0) % length) - length / 2.0  # how far it is off from the others
                if whole:
                    delta = float(round(delta))  # (8 Dec) the safety net: whole beats only, never a fraction from a late reading
                if abs(delta) < PHRASE_TOLERANCE:
                    continue
                now = float(clip.playing_position)
                moved = self.__dict__.setdefault("_align_moved", {})
                track_key = None
                try:
                    track_key = next((self._track_key(tr) for tr in tracks if any(x == slot for x in tr.clip_slots)), None)
                except Exception:
                    pass
                if track_key is not None and time.time() - moved.get(track_key, 0.0) < 1.0:
                    continue  # (6 Dec) just moved: Live may not have done it yet - never move twice (the moves piled up)
                self._align_quant_off(clip)  # (6 Dec) this clip's own Quantization None until Live has done the jump (it waited for the bar)
                step = -delta
                if now + step < start:  # (6 Dec) Live doesn't wrap a jump back past the loop start (a clip just started from
                    step += length       # the top stayed 3 beats ahead on one track) - go forward round the loop instead
                elif now + step >= start + length:
                    step -= length
                if hasattr(clip, "move_playing_pos"):
                    clip.move_playing_pos(step)  # relative: no absolute position, no delay to guess
                else:
                    clip.scrub(start + ((now - start - delta) % length))
                    clip.stop_scrub()
                if track_key is not None:
                    moved[track_key] = time.time()
                if SCENE_DEBUG:
                    self.log_message(LOG_PREFIX + "phrase %s: moved %+.2f beats onto the %s (delay %.2f, was at %.2f)" % (clip.name, step, source, ref, now))
                    self._mv("  %s lined up: %+.2f beats onto the %s" % (clip.name, step, source))  # (12 Dec) in the move log too
            except Exception as error:
                self.log_message(LOG_PREFIX + "phrase align: %r" % (error,))
        if later:
            if clock is None:
                self._later(0.1, lambda: self._phrase_align(later, tries + 1, whole))
            else:
                self._later(0.1, lambda: self._phrase_align(later, tries + 1, whole, clock=clock))

    def _align_quant_off(self, clip=None):
        """(6 Dec) While a clip jumps: its own launch Quantization None, back a moment later (a jump asked with Quantization
        on is done on the next bar - the script measured the old place meanwhile and asked again). Only that clip: your
        own launches keep Live's Quantization. A clip without its own setting: Live's global one, briefly."""
        if clip is not None and hasattr(clip, "launch_quantization"):
            try:
                keep = clip.launch_quantization
                if keep != 1:
                    clip.launch_quantization = 1  # None

                    def back_clip(c=clip, q=keep):
                        try:
                            c.launch_quantization = q
                        except Exception:
                            pass
                    self._later(0.3, back_clip)
                return
            except Exception:
                pass
        song = self.song()
        if self.__dict__.get("_align_q") is None:
            try:
                self._align_q = song.clip_trigger_quantization
                song.clip_trigger_quantization = 0
            except Exception:
                self._align_q = None
                return

        def back():
            q, self._align_q = self.__dict__.get("_align_q"), None
            if q is not None:
                try:
                    self.song().clip_trigger_quantization = q
                except Exception:
                    pass
        self._later(0.25, back, key="alignq")

    def _scene_quant_restore(self, value):
        try:
            user = self.__dict__.get("_quant_user")
            self.song().clip_trigger_quantization = user if user is not None else value
            self._quant_user = None
        except Exception:
            pass

    QUANT_BEATS = {0: 0.0, 6: 4.0 / 3, 7: 1.0, 8: 2.0 / 3, 9: 0.5, 10: 1.0 / 3, 11: 0.25, 12: 1.0 / 6, 13: 0.125}

    def _launch_landing_s(self, quant):
        """Seconds from now until a launch with this quantization starts (0: at once, or Live is stopped)."""
        song = self.song()
        try:
            if not song.is_playing:
                return 0.0
            if quant is None:
                quant = int(song.clip_trigger_quantization)
            num = float(getattr(song, "signature_numerator", 4) or 4)
            step = {1: 8 * num, 2: 4 * num, 3: 2 * num, 4: num, 5: num / 2.0}.get(quant, self.QUANT_BEATS.get(quant, 0.0))
            if step <= 0:
                return 0.0
            beat = float(song.current_song_time)
            d = self._bar_shift()  # (10 Dec) Live's bars start here (after time signature changes)
            bar = self._bar_length()
            n = step / bar if bar > 0 else 0
            if n >= 1 and abs(n - round(n)) < 1e-6:
                try:  # bars: Live counts them from its own bar 1 (2 / 4 / 8 bars land on its bar numbers)
                    since = (int(song.get_current_beats_song_time().bars) - 1) % int(round(n))
                except Exception:
                    since = int(math.floor((beat - d) / bar + 1e-9)) % int(round(n))
                pos = (beat - d) % bar
                return ((int(round(n)) - since) * bar - pos) * 60.0 / max(20.0, float(song.tempo))
            target = (math.floor((beat - d) / step + 1e-9) + 1) * step + d
            return (target - beat) * 60.0 / max(20.0, float(song.tempo))
        except Exception:
            return 0.0

    def _scene_wait_fire(self, scene, cfg, bars, slots, others, stops=None):
        """16 / 32 bars (Live stops at 8): the script waits until half a bar before, then launches on Live's
        1-bar timing, so it still lands exactly. Returns the seconds until it starts."""
        song = self.song()
        if not song.is_playing:
            self._scene_fire(scene, cfg, 4, slots, others, stops)
            return 0.0
        num = float(getattr(song, "signature_numerator", 4) or 4)
        spb = 60.0 / max(20.0, float(song.tempo))
        step = bars * num
        beat = float(song.current_song_time)
        d = self._bar_shift()  # (10 Dec) Live's bar lines after time signature changes
        target = (math.floor((beat - d) / step + 1e-9) + 1) * step + d
        early = target - num * 0.5
        if early - beat <= 0:
            self._scene_fire(scene, cfg, 4, slots, others, stops)
            return (target - beat) * spb
        self._scene_waits[scene] = target

        def go():
            if self._scene_waits.pop(scene, None) is None:
                return
            self._scene_fire(scene, cfg, 4, slots, others, stops)
            self._draw_labels()
        self._later((early - beat) * spb, go, key=("wait", scene))
        return (target - beat) * spb

    def _scene_fx_on_launch(self, scene, cfg, landing):
        """FX on launch: the scene's tracks' effects to their saved values or the starting point - on the push,
        gliding over the last beat before it starts, or as it starts."""
        what = self._scene_cfg_text("fx", cfg["fx"])
        if what == "Keep":
            return
        tracks = self._scene_clip_tracks(scene)
        start = what == "Start"
        main = getattr(self.song(), "master_track", None) if SCENE_FX_MAIN else None

        def reset(glide=True, beats=None):
            self._tracks_reset(tracks, start, volume=False, glide=glide, beats=beats)
            if main is not None:  # (2 Dec) the Main track's effects too: its rack's macros, and Pitch
                self._launch_main_rack(main, start, glide, beats)
                self._launch_pitch(start, beats if glide else 0)
        when = self._scene_cfg_text("fxt", cfg["fxt"])
        song = self.song()
        beat_s = 60.0 / max(20.0, float(getattr(song, "tempo", 120.0) or 120.0))
        k = cfg.get("fxl", 0)
        beats = GLIDE_BEATS[k] * (float(getattr(song, "signature_numerator", 4) or 4) if GLIDE_IN_BARS[k] else 1.0)  # the Glide setting
        if when == "Immediate":  # (1 Dec) at the push, in one step (the scene still starts on its Countdown)
            self._later_cancel(("sfx", scene))
            reset(glide=False)
        elif when == "Glide out":  # starts as the scene starts, glides on into it
            self._later(landing, lambda: reset(beats=beats), key=("sfx", scene))
        elif when == "Jump" or landing <= 0:  # one step as the scene starts (or at once when it starts at once)
            self._later(landing, lambda: reset(glide=False), key=("sfx", scene))
        else:  # Glide in: ends exactly as the scene starts; the scene's Timing is the master, so a glide longer than the time left is shortened
            length = min(beats, landing / beat_s)
            self._later(max(0.0, landing - beat_s * length),
                        lambda: reset(beats=max(0.05, length)), key=("sfx", scene))

    def _launch_main_rack(self, main, start, glide, beats):
        """(2 Dec) A launch's FX reset on Main: every macro of its rack to the start (white) / saved (amber) values."""
        try:
            rack = self._find_rack(main)
            snap = (self._start(main) or self._stored_snapshot(main)) if start else self._defaults_of(main)
            if rack is None or not snap or not snap[1]:
                return
            for param, value in zip(list(rack.parameters)[1:], snap[1]):
                target = max(param.min, min(param.max, float(value)))
                if abs(target - float(param.value)) <= 0.001 * max(1e-6, param.max - param.min):
                    continue
                if SCENE_DEBUG:
                    self.log_message(LOG_PREFIX + "fx dbg Main / %s: %.3f -> %.3f (%s)" % (getattr(param, "name", "?"), param.value, target,
                                                                              "start" if start else "saved"))
                if glide:
                    self._glide_one(param, target, beats)
                else:
                    param.value = target
        except Exception as error:
            self.log_message(LOG_PREFIX + "launch Main reset: %r" % (error,))

    def _launch_pitch(self, start, beats):
        """(2 Dec) A launch's FX reset on Main: Pitch back to its start / saved value (Speed = tempo: left alone)."""
        try:
            if self._mfx_value(MFX_PITCH) is None:
                return
            data = self._mfx_data()
            target = data["start"].get("pitch") if start else data["saved"].get("pitch", data["start"].get("pitch"))
            if target is not None and abs(float(target) - float(self._mfx_value(MFX_PITCH))) > 1e-6:
                self._mfx_glide(MFX_PITCH, float(target), beats=beats)
        except Exception as error:
            self.log_message(LOG_PREFIX + "launch pitch reset: %r" % (error,))

    def _tracks_reset(self, tracks, start, volume=True, glide=True, beats=None):
        """These tracks' strip values (macros, sends, volume) back to the starting point (white) or saved (amber)."""
        gravity = self.__dict__.get("_gravity")
        for t in tracks:
            if isinstance(gravity, dict):
                gravity.pop(t, None)
            for item, param in self._strip_value_cells(t, volume=volume):
                try:
                    value = self._strip_start_value(t, item, param) if start else self._strip_reset_target(t, item, param)
                    if value is None:
                        continue
                    if SCENE_DEBUG and abs(float(value) - float(param.value)) > 0.01 * max(1e-6, param.max - param.min):   # (1 Dec, temporary) what an FX reset moves
                        self.log_message(LOG_PREFIX + "fx dbg %s / %s: %.3f -> %.3f (%s, %s)" % (
                            getattr(t, "name", "?"), getattr(param, "name", "?"), param.value, value,
                            "start" if start else "saved", "jump" if not glide else "glide %s beats" % beats))
                    if glide:
                        self._glide_one(param, float(value), beats)
                    else:
                        param.value = max(param.min, min(param.max, float(value)))
                except Exception as error:
                    self.log_message(LOG_PREFIX + "scene reset: %r" % (error,))

    def _later(self, delay, fn, key=None):
        """Run fn after `delay` seconds (Live's timer; without it Live's ticks). A newer job with the same key replaces it."""
        jobs = self.__dict__.setdefault("_later_jobs", {})
        token = object()
        if key is not None:
            jobs[key] = token

        def run():
            if key is not None:
                if jobs.get(key) is not token:
                    return
                jobs.pop(key, None)
            with self.component_guard():
                try:
                    fn()
                except Exception as error:
                    self.log_message(LOG_PREFIX + "later: %r" % (error,))
        if delay <= 0:
            run()
            return
        try:
            timer = Live.Base.Timer(callback=run, interval=max(1, int(delay * 1000)), repeat=False)
            timers = self.__dict__.setdefault("_later_timers", [])
            timers.append(timer)  # keep it alive
            del timers[:-64]
            timer.start()
        except Exception:
            self.schedule_message(max(1, int(round(delay * 10))), run)

    def _later_cancel(self, key):
        self.__dict__.get("_later_jobs", {}).pop(key, None)

    # ------------------------------------------------------------------ scene launch settings on the 16 knobs (the "balloon")
    def _presets(self):
        """The set's 8 launch presets (None = a free slot)."""
        try:
            data = self.song().get_data(PRESET_KEY, None)
        except Exception:
            data = None
        if not isinstance(data, list) or len(data) != PRESET_SLOTS:
            data = PRESET_START
        out = []
        for p in data:
            if isinstance(p, dict):
                cfg = dict(SCENE_CFG_DEFAULT)
                if data is not PRESET_START:
                    p = dict(auto_upgrade(p), fxt=p.get("fxt", 0)) if "fxt" in p else auto_upgrade(p)
                cfg.update(dict((k, int(v)) for k, v in p.items() if k in SCENE_CFG_KEYS))
                if not PUSH_MERGE and cfg["again"] in (AGAIN_ONE, AGAIN_MIX):  # (15 Dec) saved under PUSH_MERGE: the old pair
                    cfg["layer"], cfg["again"] = (1 if cfg["again"] == AGAIN_ONE else 2), SCENE_CFG_DEFAULT["again"]
                if data is not PRESET_START and "fxt" in p:
                    cfg["fxt"] = int(fxt_upgrade(p)["fxt"])
                out.append(cfg)
            else:
                out.append(None)
        return out

    def _preset_name(self, p):
        """A preset's name from its settings (what differs from the defaults)."""
        if p is None:
            return "(free)"
        parts = []
        if p["layer"] and not PUSH_MERGE:  # (15 Dec) under PUSH_MERGE a preset's Clip start is ignored
            parts.append("Serial")
        D = SCENE_CFG_DEFAULT  # (4 Dec) named by what differs from the defaults
        if p["quant"] != D["quant"]:
            parts.append(self._scene_cfg_text("quant", p["quant"]).replace("1 beat", "beat"))
        if p["others"] != D["others"]:
            parts.append(self._scene_cfg_text("others", p["others"]))
        if p["legato"] != D["legato"] and not CLOCK_SELECTOR:  # (15 Dec) a stored Start is ignored under the clock selector
            parts.append((("Free", "Scene clock", "Section clock") if CLOCK_MODEL == "multi"
                          else ("Local clock", "Scene clock", "Section clock"))[p["legato"]])
        if p["again"] != D["again"]:
            parts.append(self._scene_cfg_text("again", p["again"]))
        if p["fx"] != D["fx"]:
            parts.append("FX " + self._scene_cfg_text("fx", p["fx"]).lower())
        if p["fxt"] != D["fxt"] and p["fx"]:
            parts.append(self._scene_cfg_text("fxt", p["fxt"]))
        return " · ".join(parts) if parts else "Default"

    def _preset_for(self, p, scene):
        """(13 Dec) A preset as it acts on this scene / section: Default and the built-ins follow its kind's defaults
        (preset_for_kind); a user-saved preset as stored."""
        return preset_for_kind(p, scene)

    def _preset_match(self, cfg, scene=None):
        for i, p in enumerate(self._presets()):
            if p is not None:
                p = self._preset_for(p, scene) if scene is not None else p
                if all(p[k] == cfg[k] for k in SCENE_CFG_KEYS if not (CLOCK_SELECTOR and k == "legato") and not (PUSH_MERGE and k == "layer")):
                    return i
        return -1

    def _sb_scene(self):
        """The open scene, if it still exists (else the settings close)."""
        if self._sb is None:
            return None
        scene = self._sb.get("scene")
        try:
            if scene in (self._sections() if isinstance(scene, Section) else list(self.song().scenes)):
                return scene
        except Exception:
            pass
        self._sb = None
        return None

    def _sb_open(self, scene):
        self._sb_nav = None
        if scene is None or self._page not in SB_PAGES:
            return
        tracks = list(self.song().visible_tracks)
        self._sb = {"scene": scene, "t0": max(0, min(self._clip_track_offset, max(0, len(tracks) - 4)))}  # row 3: the map's tracks
        self._sb["pick"] = max(0, self._preset_match(self._scene_cfg(scene), scene))  # the presets: start at the one it matches
        self._sb_last = {}
        self._sb_arm = {}
        self._sb_labels_sent = None
        self.show_message(MSG_PREFIX + "%s - settings" % ((scene.name or "").strip() or "scene"))
        self._mixov_on = self._page == PAGE_SECTIONS  # (4 Dec) Sections: the Mixer opens over the navigator with the settings
        self._sb_refresh()

    def _sb_nav_set(self, on):
        """(5 Dec) Grid / Scenes with the settings open: a tap on the navigator = the controller back on the page's own knobs, the settings
        stay on the tablet (kept aside); a tap on the settings = the knobs back to them."""
        if on and self._sb is not None and self._page in SB_PAGES and self._page != PAGE_SECTIONS:
            self._sb_nav, self._sb = self._sb, None
            self._sb_arm, self._sb_labels_sent = {}, None
            self._ctl.screen_stale()
            self._redraw()
            self.show_message(MSG_PREFIX + "back on the page - tap the settings to go back to them")
        elif not on and self.__dict__.get("_sb_nav") is not None and self._page in SB_PAGES:
            self._sb, self._sb_nav = self._sb_nav, None
            self._sb_labels_sent = None
            self._ctl.screen_stale(full=False)
            self._redraw()

    def _sb_close(self):
        self._sb_nav = None  # (5 Dec) closing while the knobs were back on the page
        if self.__dict__.get("_mixov_from") is not None and self._page in MIXOV_PAGES:  # (4 Dec) closing while the knobs are on the panel: back first
            self._mixov_set(False)
        self._mixov_on = False
        if self._sb is None:
            return
        self._sb = None
        self._sb_arm = {}
        self._ctl.screen_stale()
        self._sb_labels_sent = None
        if self._page in SB_PAGES:
            self._redraw()

    def _sb_refresh(self):
        self._ring_cache = {}
        self._draw_all()
        self._draw_labels()

    def _sb_track(self, index):
        if self._sb is None or self._sb_what(index) != "trk":
            return None
        tracks = list(self.song().visible_tracks)
        i = self._sb["t0"] + index - SB_TRK0
        return tracks[i] if 0 <= i < len(tracks) else None

    def _sb_title(self):
        scene = self._sb_scene()
        name = (getattr(scene, "name", "") or "").strip() or "scene"
        return ("SET " + name)[:TITLE_CHARS]

    def _sb_labels(self):
        scene = self._sb_scene()
        labels = [""] * NUM_KNOBS
        if scene is None:
            return labels
        cfg = self._scene_cfg(scene)
        short = lambda text: SCENE_CFG_SHORT.get(text, text)[:LABEL_CHARS]
        for index in SB_LAYOUT:
            what = self._sb_what(index)
            if what in SCENE_CFG_KEYS:
                labels[index] = short(self._scene_cfg_text(what, cfg[what]))
                if what == "again" and CLOCK_SELECTOR and int(cfg[what]) == 1:
                    labels[index] = "BkCk" if self._start_of(scene, cfg) else "Cary"  # (15 Dec) Back on the clock / Carries on
            elif what == "trk":
                track = self._sb_track(index)
                if track is not None:
                    labels[index] = short(SCENE_TRK_OPTIONS[cfg["trk"].get(self._track_key(track), 0)])
            elif what == "reset":
                labels[index] = ("RsSt", "RsPl", "RsPM", "RsBo", "RsAl", "RsMS")[self._rscope()]
            elif what == "preset":
                labels[index] = "P%d" % (self._sb.get("pick", 0) + 1)
            elif what == "fire":
                if PUSH_MERGE:  # (15 Dec, SeihQN) knob 16 = the scene itself: its name, as on the Scenes page (no Countdown)
                    name = (scene.name or "").strip()
                    labels[index] = param_label(name) if name else "Fire"
                else:
                    labels[index] = "Fire"
        return labels

    def _sb_ring(self, index):
        scene = self._sb_scene()
        what = self._sb_what(index)
        if scene is None or what is None:
            return (index, RGB_DARK, 0, False)
        cfg = self._scene_cfg(scene)
        pending = self._scene_pending.get(scene, {})
        if what == "fire":
            return (index, self._scene_color(scene), 16383, False)
        if what == "reset":
            return (index, (60, 60, 60), 16383, False)
        if what == "preset":
            return (index, (90, 70, 127), max(ONE_LED, int(self._sb.get("pick", 0) / float(PRESET_SLOTS - 1) * 16383)), False)
        if what == "trk":
            track = self._sb_track(index)
            if track is None:
                return (index, RGB_DARK, 0, False)
            value = cfg["trk"].get(self._track_key(track), 0)
            color = live_color_to_ring(getattr(track, "color", 0x7F7F7F), 1.0 if value else SCENE_DIM)
            return (index, color, max(ONE_LED, int(value / 2.0 * 16383)), False)
        if what in CHANCE_OF and self._held[index] and self._turned_held[index]:
            what = CHANCE_OF[what]  # (4 Dec) push + turn: the ring shows the chance
        count = self._scene_cfg_count(what)
        color = (127, 80, 0) if what in pending else (80, 80, 90)  # amber: not saved yet
        amount = lambda v: max(ONE_LED, int(v / float(max(1, count - 1)) * 16383))
        ie = self._in_effect(scene, what, cfg)
        if ie is not None and self._ctl.has("ring_overlays"):
            # (10 Dec, SeihQN) the arc = what is in effect; one LED at the next launch's choice blinks white on the beat
            p = max(1, (amount(cfg[what]) * 16 + 8191) // 16383) - 1  # the arc's last LED for that choice (as the E16 rounds)
            led = (p - int(self._setup.get("ring_turn", 0))) % 16
            rgb = IN_EFFECT_MARK[0 if self.__dict__.get("_mark_on", False) or not self.song().is_playing else 1]
            return (index, color, amount(ie), False, (((led,), rgb),))
        return (index, color, amount(cfg[what]), False)

    def _sb_pressed(self, index):
        """A push on a settings knob: held for the long-push time = save (not the reset)."""
        what = self._sb_what(index)
        if what is None or what == "reset" or (what == "trk" and self._sb_track(index) is None):
            return
        self._save_armed[index] = True
        token = self._hold_tokens.get(index, 0) + 1
        self._hold_tokens[index] = token
        ticks = max(1, int(round(self._setup["hold"] / 100.0)))
        self.schedule_message(ticks, Notify(self._sb_hold_check, index, token))

    def _sb_hold_check(self, index, token):
        if token != self._hold_tokens.get(index) or not self._held[index] or self._combo_used[index] or self._turned_held[index]:
            return
        scene = self._sb_scene()
        what = self._sb_what(index)
        if scene is None or what is None:
            return
        if what == "preset":  # long push: this scene's settings into the picked preset
            presets = self._presets()
            cfg = self._scene_cfg(scene)
            skip = ("layer",) if PUSH_MERGE else ()  # (15 Dec) a preset's Clip start is ignored
            if all(cfg[k] == v for k, v in kind_defaults(scene).items() if k in SCENE_CFG_KEYS and k not in skip):
                cfg = dict(SCENE_CFG_DEFAULT)  # (13 Dec) its kind's defaults: saved as Default (the defaults of what you edit)
            else:
                for b in PRESET_START[1:]:  # (13 Dec, SeihQN) a built-in as it acts on this kind: saved as that built-in (follows the kind)
                    if isinstance(b, dict) and all(cfg[k] == v for k, v in preset_for_kind(dict(SCENE_CFG_DEFAULT, **b), scene).items() if k in SCENE_CFG_KEYS and k not in skip):
                        cfg = dict(SCENE_CFG_DEFAULT, **b)
                        break
            presets[self._sb.get("pick", 0)] = dict((k, cfg[k]) for k in SCENE_CFG_KEYS)
            presets = [dict(p, v=SCENE_DATA_V) if isinstance(p, dict) else p for p in presets]
            try:
                self.song().set_data(PRESET_KEY, presets)
                ok = True
            except Exception as error:
                self.log_message(LOG_PREFIX + "preset save: %r" % (error,))
                ok = False
            if ok:
                self._combo_used[index] = True
                self._default_saved = (index, self._page, time.time() + 1.5)
                self.show_message(MSG_PREFIX + "preset %d = %s" % (self._sb.get("pick", 0) + 1, self._preset_name(presets[self._sb.get("pick", 0)])))
                self._sb_refresh()
            return
        if what == "fire":
            ok = self._scene_cfg_save(scene)  # the scene itself: all its settings
        elif what == "trk":
            ok = self._scene_cfg_save(scene, "trk", self._sb_track(index))
        else:
            ok = self._scene_cfg_save(scene, what)
            if ok and what in CHANCE_OF:
                ok = self._scene_cfg_save(scene, CHANCE_OF[what])  # (4 Dec) the tile = its timing + its chance
        if not ok:
            return
        self._combo_used[index] = True  # the release does nothing else
        self._default_saved = (index, self._page, time.time() + 1.5)
        self.show_message(MSG_PREFIX + "scene %s - %s saved" % (scene.name, "settings" if what == "fire" else
                                                          SCENE_CFG_NAMES.get(what, getattr(self._sb_track(index), "name", ""))))
        self._sb_refresh()

    def _sb_release(self, index, turned_held):
        scene = self._sb_scene()
        if scene is None:
            self._sb_close()
            return
        what = self._sb_what(index)
        arm = self._sb_arm.pop(index, 0)
        if what is None:
            return
        if turned_held:
            if what == "fire" and arm > 0:
                self._sb_close()  # push + turn right on the scene itself, let go: closed
            else:
                self._sb_refresh()
            return
        now = time.time()
        last = self._sb_last.get(index)
        double = last is not None and now - last < self._setup["double"] / 1000.0
        self._sb_last[index] = None if double else now
        if what == "fire":
            self._scene_tap(SB_FIRE, scene)
        elif what == "preset":
            if double:
                return  # a double push does nothing here
            p = self._presets()[self._sb.get("pick", 0)]
            if p is None:
                return
            name = self._preset_name(p)
            p = self._preset_for(p, scene)  # (13 Dec) Default: the scene defaults on a scene, the section defaults on a section
            for key in SCENE_CFG_KEYS:
                if CLOCK_SELECTOR and key == "legato":
                    continue  # (15 Dec) a preset's Start is ignored: the clock selector decides
                if PUSH_MERGE and key == "layer":
                    continue  # (15 Dec) a preset's Clip start is ignored: Push decides
                self._scene_cfg_set(scene, key, p[key])  # all its settings at once (they stay, like any knob)
            self.show_message(MSG_PREFIX + "%s - preset %s" % (scene.name, name))
        elif what == "reset":   # push = its scope back to the defaults, on its Countdown / FX timing; (8 Dec) double push = the next FX timing
            old = self.__dict__.get("_sbr_pending")
            if double:
                if old:
                    old["cancel"] = True  # the first push was the start of a double push: no reset
                    self._sbr_pending = None
                data = self._rcd_data()
                data["fxt_sbreset"] = (self._reset_fxt("sbreset") + 1) % len(RESET_FXT)
                try:
                    self.song().set_data(RESET_CD_KEY, data)
                except Exception as error:
                    self.log_message(LOG_PREFIX + "reset FX timing: %r" % (error,))
                self._rcd_cache = (dict(data), time.time())
                self.show_message(MSG_PREFIX + "Reset all FX timing: %s" % RESET_FXT[data["fxt_sbreset"]])
            else:
                self._sbr_queue(scene)
        elif what == "trk":
            track = self._sb_track(index)
            if track is None:
                return
            value = self._scene_cfg_saved(scene)["trk"].get(self._track_key(track), 0) if double else 0
            self._scene_cfg_set(scene, "trk", value, track)  # push: as Others; double push: the saved choice
        else:
            for key in (what, CHANCE_OF.get(what)):  # (4 Dec) a timing tile: its chance too
                if key:
                    value = self._scene_cfg_saved(scene)[key] if double else scene_default(scene, key)
                    self._scene_cfg_set(scene, key, value)  # push: the default (white); double push: the saved one (amber)
        if what != "fire":
            self._push_flash = (index, self._page, "dbl" if double else "push", now)
        self._sb_refresh()

    def _sb_turn(self, index, value):
        scene = self._sb_scene()
        what = self._sb_what(index)
        if scene is None or what is None:
            return
        if self._held[index]:
            self._turned_held[index] = True  # turned while pressed: the release doesn't push
            if what == "fire":
                d = 1 if value < 64 else -1
                self._sb_arm[index] = max(0, self._sb_arm.get(index, 0) + d)  # right = close when let go
                self._sb_refresh()
                return
        if what == "fire" and PUSH_MERGE:
            return  # (15 Dec, SeihQN) a turn on knob 16 does nothing: the Countdown is knob 12's (push + turn above still closes)
        if what == "reset":  # turn = its Countdown; (8 Dec, SeihQN) push + turn = the scope, double push = the FX timing
            if self._held[index]:
                n = 1 if value < 64 else -1
                acc = self.__dict__.get("_rscope_acc", 0)
                acc = (acc if acc * n > 0 else 0) + n
                if abs(acc) >= max(1, self._scroll_steps()) * 2:
                    acc = 0
                    self._rscope_step(n)
                self._rscope_acc = acc
            else:
                self._reset_cd_turn(index, value, key="sbreset")
            self._sb_refresh()
            return
        cont = CHANCE_OF.get(what) if self._held[index] else (what if what in CONT_MAX else None)
        if cont:  # (4 Dec) a continuous setting: the chance (push + turn on a timing tile) or FX depth
            d = self._cont_step(index, value)
            cfg = self._scene_cfg(scene)
            self._scene_cfg_set(scene, cont, cfg[cont] + d)
            self.show_message(MSG_PREFIX + "%s - %s: %s" % (scene.name, SCENE_CFG_NAMES[cont], self._scene_cfg(scene)[cont]))
            self._sb_refresh()
            return
        d = self._sb_step(index, value)
        if not d:
            return
        if what == "preset":
            self._sb["pick"] = max(0, min(PRESET_SLOTS - 1, self._sb.get("pick", 0) + d))
            self.show_message(MSG_PREFIX + "preset %d: %s" % (self._sb["pick"] + 1, self._preset_name(self._presets()[self._sb["pick"]])))
            self._sb_refresh()
            return
        cfg = self._scene_cfg(scene)
        if what == "trk":
            track = self._sb_track(index)
            if track is None:
                return
            value = max(0, min(len(SCENE_TRK_OPTIONS) - 1, cfg["trk"].get(self._track_key(track), 0) + d))
            self._scene_cfg_set(scene, "trk", value, track)
            self.show_message(MSG_PREFIX + "%s - %s: %s" % (scene.name, track.name, SCENE_TRK_OPTIONS[value]))
        else:
            key = "quant" if what == "fire" else what
            self._scene_cfg_set(scene, key, cfg[key] + d)
            self.show_message(MSG_PREFIX + "%s - %s: %s" % (scene.name, SCENE_CFG_NAMES[key],
                                                    self._scene_cfg_text(key, self._scene_cfg(scene)[key])))
        self._sb_refresh()

    def _sb_reset_queue(self, scene, double):
        """(Not used since 1 Dec: knob 15 now resets the launch settings.) The scene's tracks back to the start
        (push, white) or saved (double push, amber), on the reset grid point."""
        entry = self._sb_rs
        if double and entry is not None and entry["scene"] == scene:
            entry["kind"] = "amber"
            return
        entry = {"kind": "white", "scene": scene}
        self._sb_rs = entry
        self._later(self._grid_landing("rsGrid", self._setup["double"] / 1000.0), lambda: self._sb_reset_land(entry), key="sbrs")

    def _sb_reset_land(self, entry):
        if self._sb_rs is not entry:
            return
        self._sb_rs = None
        amber = entry["kind"] == "amber"
        self._tracks_reset(self._scene_clip_tracks(entry["scene"]), start=not amber)
        self._push_flash = (SB_RESET, self._page, "dbl" if amber else "push", time.time())
        self.show_message(MSG_PREFIX + "scene %s tracks back to %s" % (entry["scene"].name, "their saved values" if amber else "the starting point"))
        if self._sb is not None:
            self._sb_refresh()

    def _sb_state(self):
        """The tablet: the open scene's settings, laid out like the knobs."""
        scene = self._sb_scene()
        if scene is None:
            return None
        song = self.song()
        cfg, saved = self._scene_cfg(scene), self._scene_cfg_saved(scene)
        pending = self._scene_pending.get(scene, {})
        flash = self.__dict__.get("_push_flash")
        now = time.time()
        tiles = []
        for index in range(NUM_KNOBS):
            what = self._sb_what(index)
            t = None
            if what in CONT_MAX:  # (4 Dec) FX depth: a smooth ring; (5 Dec) Unsync too, with its chance
                t = {"k": what, "n": SCENE_CFG_NAMES[what], "v": str(cfg[what]), "cont": 1, "max": CONT_MAX[what], "on": cfg[what],
                     "dv": scene_default(scene, what), "sv": saved[what], "dl": 0}
                if what in pending:
                    t["pend"] = 1
                if what in CHANCE_OF:
                    ck = CHANCE_OF[what]
                    t.update({"ch": cfg[ck], "chd": SCENE_CFG_DEFAULT[ck], "chs": saved[ck],
                              "chv": 1 if self._held[index] and self._turned_held[index] else 0, "chp": 1 if ck in pending else 0})
            elif what in SCENE_CFG_KEYS:
                options = SCENE_CFG_OPTIONS[what]
                t = {"k": what, "n": SCENE_CFG_NAMES[what], "v": options[cfg[what]], "seg": len(options), "on": cfg[what],
                     "dv": scene_default(scene, what), "sv": saved[what],
                     "dl": 1 if options[scene_default(scene, what)] in LIVE_DEFAULTS else 0}  # (4 Dec) filled white dot = Live's own, open ring = the script's
                if what in pending:
                    t["pend"] = 1
                ie = self._in_effect(scene, what, cfg)
                if ie is not None:
                    t["ie"] = ie  # (10 Dec) lit = in effect; the ring's tick (blinking) = the choice for the next launch
                if what == "again":
                    t["clk"] = self._start_of(scene, cfg)  # (10 Dec, SeihQN) Restart in position: its words follow the Clock; (15 Dec) the selector
                if what in CHANCE_OF:  # (4 Dec) its chance: coin + number left; the ring shows it while push + turn
                    ck = CHANCE_OF[what]
                    t.update({"ch": cfg[ck], "chd": SCENE_CFG_DEFAULT[ck], "chs": saved[ck],
                              "chv": 1 if self._held[index] and self._turned_held[index] else 0, "chp": 1 if ck in pending else 0})
            elif what == "trk":
                track = self._sb_track(index)
                if track is not None:
                    name = self._track_key(track)
                    value, sv = cfg["trk"].get(name, 0), saved["trk"].get(name, 0)
                    t = {"k": "trk", "n": track.name, "c": getattr(track, "color", None), "v": SCENE_TRK_OPTIONS[value],
                         "seg": 3, "on": value, "dv": 0, "sv": sv,
                         "eff": self._scene_track_mode(cfg, track)}  # what it does (as Others: Others' choice, or its group's)
                    if value != sv:
                        t["pend"] = 1
                    if getattr(track, "is_foldable", False):
                        t["grp"] = 1
            elif what == "preset":
                presets = self._presets()
                t = {"k": "preset", "n": "Preset", "names": [self._preset_name(p) for p in presets],
                     "free": [1 if p is None else 0 for p in presets], "pick": self._sb.get("pick", 0), "act": self._preset_match(cfg, scene)}
            elif what == "reset":
                saved = self._scene_cfg_saved(scene)
                t = dict(self._rcd_fields("sbreset"), k="reset", sc=self._rscope())  # (5 Dec) Countdown ring, FX timing left, scope right
                if self.__dict__.get("_sbr_pending"):
                    t["rq"] = 1  # waiting for its countdown: blinks   # (1 Dec) amber only when saved settings differ
            elif what == "fire":
                kind = self._scene_push_kind(scene)
                t = {"k": "fire", "n": "Timing", "c": scene.color if getattr(scene, "color_index", 0) is not None else None,
                     "on": cfg["quant"], "seg": len(SCENE_QUANTS), "dv": SCENE_CFG_DEFAULT["quant"], "sv": saved["quant"], "dl": 1,  # (5 Dec) its Countdown ring, segmented like the setting
                     "v": self._scene_cfg_text("quant", cfg["quant"]), "p": kind[0] if kind else "launch",
                     "ser": 0,
                     "play": 1 if self._scene_playing(scene) else 0,
                     "fired": 1 if getattr(scene, "is_triggered", False) else 0}
                t.update(self._push_look(scene, cfg))  # (15 Dec) the push symbol, as on the scene tile
                if scene in self._scene_waits:
                    t["q"] = 1
                if PUSH_MERGE:  # (15 Dec, SeihQN) knob 16 = the scene itself: its name, a plain ring in its colour, no Countdown
                    for key in ("seg", "on", "dv", "sv", "dl", "v"):
                        t.pop(key, None)
                    t["n"] = (scene.name or "").strip() or "Scene %d" % (self._scene_pos(scene) + 1)
                    t["nm"] = 1  # the title is the scene's name
                elif "quant" in pending:
                    t["pend"] = 1
                if self._sb_arm.get(index, 0) > 0 and self._held[index]:
                    t["arm"] = 1
            if t is not None:
                self._hold_marks(t, index)
                if flash and flash[0] == index and flash[1] == self._page and now - flash[3] < PUSH_FLASH_S:
                    t["fl"] = flash[2]
            tiles.append(t)
        row = -1
        if self._page in CLIP_PAGES:
            for r in range(self._rows_n()):
                kind, value = self._row_entry(r)
                if kind == "scene" and self._row_scene(value) == scene:
                    row = r
        return {"n": (scene.name or "").strip() or "Scene %d" % (self._scene_pos(scene) + 1),
                "c": scene.color if getattr(scene, "color_index", 0) is not None else None,
                "row": row, "t0": self._sb["t0"], "tn": len(song.visible_tracks), "tiles": tiles}

    def _sb_tablet(self, params):
        """The tablet (navigation only): a double tap on a scene tile opens / closes its settings; row 3 moves."""
        a = params.get("a", "")
        if a == "open" and self._page in SB_PAGES:
            try:
                if self._page == PAGE_SCENES:
                    target = self._scene_at(int(params.get("i", "-1")))
                    kind = "scene" if target is not None else None
                else:
                    kind, target = self._clip_target(int(params.get("i", "-1")))
            except Exception:
                kind, target = None, None
            if kind == "scene":
                if self._sb is not None and self._sb.get("scene") == target:
                    self._sb_close()
                else:
                    self._sb_open(target)
        elif a == "close":
            self._sb_close()
        elif a == "t" and self._sb is not None:
            count = len(self.song().visible_tracks)
            self._sb["t0"] = max(0, min(int(params.get("t", "0")), max(0, count - 4)))
            self._sb_refresh()

    def _scene_hold_check(self, index, token):
        """A scene knob held for the long-push time: its current settings become its saved ones."""
        if token != self._hold_tokens.get(index) or not self._held[index] or self._combo_used[index] or self._turned_held[index]:
            return
        scene = self._scene_knob(index)
        if SCENE_SWAP and scene is not None and not isinstance(scene, Section):
            try:  # (15 Dec, 2c) what was saved before: a push on another scene while this one is still held (the A / B swap) undoes it
                undo = (token, scene, self._scene_store_get(scene, SCENECFG_KEY), dict(self._scene_pending.get(scene) or {}))
            except Exception:
                undo = None
            self.__dict__.setdefault("_swap_save_undo", {})[index] = undo
        if scene is None or not self._scene_cfg_store(scene, self._scene_cfg(scene)):
            return
        self._scene_pending.pop(scene, None)
        self._scene_pending_store(scene)
        self._combo_used[index] = True  # the release won't fire it
        self._default_saved = (index, self._page, time.time() + 1.5)
        self.show_message(MSG_PREFIX + "scene %s settings saved" % scene.name)
        self._draw_labels()

    def _ie_key(self, scene):
        return ("sec", scene.first, scene.ident) if isinstance(scene, Section) else scene

    def _in_effect(self, scene, key, cfg):
        """(10 Dec, SeihQN) A Start setting changed while the scene plays acts at its next launch: the value it launched
        with is still in effect. None = nothing differs (not playing, not launched by the script, or the same)."""
        if key not in START_KEYS:
            return None
        try:
            ie = (self.__dict__.get("_scene_ie") or {}).get(self._ie_key(scene))
            if ie is None or ie.get(key) is None or ie[key] == cfg.get(key) or not self._scene_playing(scene):
                return None
            return int(ie[key])
        except Exception:
            return None

    def _scene_playing(self, scene):
        """A scene is 'playing' (green) whenever any of its clips plays."""
        return any(slot_playing(s) for s in scene.clip_slots if s.has_clip)

    def _sb_what(self, index):
        """The setting on a 4x4 knob; (3 Dec) Shuffle and Chance only for a section (a scene has one clip per track)."""
        what = SB_LAYOUT.get(index)
        if what == "legato" and CLOCK_SELECTOR:
            return None  # (15 Dec) the Start tile is gone: the clock selector is the only place (its place stays empty)
        if what == "layer" and PUSH_MERGE:
            return None  # (15 Dec) the Clip start tile is gone: Push (knob 15) holds One per push / Adds, swaps, removes
        if what == "shuf" and self._sb is not None and not isinstance(self._sb.get("scene"), Section):
            return None
        return what

    # ---------- (3 Dec) while a section / scene plays: Shuffle, Evolve, FX drift
    def _clip_shift(self, clip, delta):
        """(5 Dec) Move a playing clip by delta beats (a jump at once, not on Live's grid)."""
        length = self._loop_len(clip)
        if length <= 0:
            return
        start = float(clip.loop_start) if getattr(clip, "looping", True) else float(getattr(clip, "start_marker", 0.0))
        target = start + ((float(clip.playing_position) - start + delta) % length)
        song = self.song()
        before = song.clip_trigger_quantization
        try:
            song.clip_trigger_quantization = 0
            clip.scrub(target)
            clip.stop_scrub()
        finally:
            song.clip_trigger_quantization = before

    def _auto_unsync(self, scene, cfg):
        """(5 Dec) Unsync: each chosen track (Unsync chance) drifts towards its own random offset within the amount (ms),
        a step per bar, reaching it after UNSYNC_BARS; tracks no longer chosen come back. MIDI clips too (their notes restart)."""
        song = self.song()
        tempo = float(getattr(song, "tempo", 120.0) or 120.0)
        amount = max(0, min(CONT_MAX["unsync"], int(cfg.get("unsync", 0)))) / 1000.0 * tempo / 60.0  # in beats
        chance = max(0, min(100, int(cfg.get("uchance", 100))))
        state = self.__dict__.setdefault("_unsync", {})
        step = max(amount / float(UNSYNC_BARS), 0.004)
        for track in self._scene_all_tracks():
            try:
                k = track.playing_slot_index
                if k is None or k < 0 or getattr(track, "is_foldable", False) or not track.clip_slots[k].has_clip:
                    continue
                key = self._track_key(track)
                e = state.setdefault(key, {"u": random.uniform(-1.0, 1.0), "r": random.uniform(0, 100), "off": 0.0})
                target = e["u"] * amount if e["r"] < chance else 0.0
                new = e["off"] + max(-step, min(step, target - e["off"]))
                if abs(new - e["off"]) > 1e-4:
                    self._clip_shift(track.clip_slots[k].clip, new - e["off"])
                    e["off"] = new
            except Exception as error:
                self.log_message(LOG_PREFIX + "unsync: %r" % (error,))

    def _unsync_back(self):
        """(5 Dec) Unsync back to 0 (or a launch): every drifted clip moves back by its own offset - all in step again."""
        state = self.__dict__.get("_unsync") or {}
        self._unsync = {}
        if not state:
            return
        for track in self._scene_all_tracks():
            e = state.get(self._track_key(track))
            if not e or abs(e.get("off", 0.0)) < 1e-4:
                continue
            try:
                k = track.playing_slot_index
                if k is not None and k >= 0 and track.clip_slots[k].has_clip:
                    self._clip_shift(track.clip_slots[k].clip, -e["off"])
            except Exception as error:
                self.log_message(LOG_PREFIX + "unsync back: %r" % (error,))

    def _playing_section(self):
        """(6 Dec) The section with the most playing clips (None: nothing plays)."""
        best, sec = 0, None
        for section in self._sections():
            try:
                n = sum(1 for sl in section.clip_slots if sl.has_clip and slot_playing(sl))
            except Exception:
                n = 0
            if n > best:
                best, sec = n, section
        return sec

    def _auto_start(self, scene):
        self._auto_sec = scene
        self._auto_state = {}
        self._auto_miss = 0

    def _auto_interval(self, key, value):
        bpb = float(getattr(self.song(), "signature_numerator", 4) or 4)
        text = SCENE_CFG_OPTIONS[key][max(0, min(len(SCENE_CFG_OPTIONS[key]) - 1, int(value)))]
        if text == "Off":
            return None
        if text == "Random":  # (4 Dec) one of the ring's own timings
            text = random.choice([x for x in AUTO_TIMES if x not in ("Off", "Random")])
        if text == "1 beat":
            return 1.0
        if text == "1/2 bar":
            return bpb / 2.0
        return int(text.split()[0]) * bpb

    def _auto_tick(self):
        scene = self.__dict__.get("_auto_sec")
        if scene is None and not self.__dict__.get("_auto_user") and time.time() - self.__dict__.get("_auto_find_t", 0) > 2.0:
            # (10 Dec, SeihQN: "why does Pad start just now?") only right after a script reload, before anything is launched:
            # later, a scene from the Scenes page whose clips sit in a section's rows made that section's Track shuffle add tracks
            self._auto_find_t = time.time()  # (6 Dec) after a script reload the playing section is forgotten: find it again
            try:
                if self.song().is_playing:
                    sec = self._playing_section()
                    if sec is not None:
                        self._auto_start(sec)
                        scene = sec
                        self.log_message(LOG_PREFIX + "shuffles: picked up the playing section %s" % sec.name)
            except Exception:
                pass
        if scene is None:
            return
        song = self.song()
        try:
            if not song.is_playing:
                return
            if not self._scene_playing(scene):
                self._auto_miss = self.__dict__.get("_auto_miss", 0) + 1
                if self._auto_miss > 60:  # (a few seconds without it playing: stopped)
                    self._auto_sec = None
                return
            self._auto_miss = 0
            cfg = self._scene_cfg(scene)
            t = float(song.current_song_time)
            state = self.__dict__.setdefault("_auto_state", {})
            section = isinstance(scene, Section)
            for key, act in (("shuf", self._auto_shuffle), ("evolve", self._auto_evolve)):
                if not cfg.get(key) or (key == "shuf" and not section):
                    state.pop(key, None)
                    continue
                nxt = state.get(key)
                if state.get(key + "_v") != cfg[key]:  # (6 Dec) the timing changed while it plays: the new grid at once
                    state[key + "_v"], nxt = cfg[key], None
                if nxt is None or t > nxt + 0.5:  # (re)start on the grid
                    step = self._auto_interval(key, cfg[key])
                    nxt = (math.floor(t / step + 1e-6) + 1) * step
                    state[key] = nxt
                if t >= nxt - AUTO_LEAD:
                    state[key] = nxt + self._auto_interval(key, cfg[key])  # (first: the next point - never twice for one)
                    if self.__dict__.setdefault("_auto_done", {}).get(key) != nxt:
                        self._auto_done[key] = nxt
                        self.schedule_message(1, Notify(self._auto_run, act, scene))  # (deferred: not inside Live's callback)
            if cfg.get("unsync"):  # (5 Dec) Unsync: every bar the chosen tracks drift a step further apart
                bpb = float(getattr(song, "signature_numerator", 4) or 4)
                nxt = state.get("unsync")
                if nxt is None or t > nxt + 0.5:
                    nxt = (math.floor(t / bpb + 1e-6) + 1) * bpb
                    state["unsync"] = nxt
                if t >= nxt - 0.05:
                    state["unsync"] = nxt + bpb
                    if self.__dict__.setdefault("_auto_done", {}).get("unsync") != nxt:
                        self._auto_done["unsync"] = nxt
                        self.schedule_message(1, Notify(self._auto_run, self._auto_unsync, scene))
            elif state.pop("unsync", None) is not None or self.__dict__.get("_unsync"):  # back to 0: all back in step
                self.schedule_message(1, Notify(self._unsync_back))
            if cfg.get("drift"):  # (4 Dec) at its own timing (was: every bar)
                bpb = float(getattr(song, "signature_numerator", 4) or 4)
                nxt = state.get("drift")
                if state.get("drift_v") != cfg["drift"]:  # (6 Dec) the timing changed: the new grid at once
                    state["drift_v"], nxt = cfg["drift"], None
                if nxt is None or t > nxt + 0.5:
                    step = self._auto_interval("drift", cfg["drift"])
                    nxt = (math.floor(t / step + 1e-6) + 1) * step
                    state["drift"] = nxt
                if t >= nxt - 0.05:
                    step = self._auto_interval("drift", cfg["drift"])
                    state["drift"] = nxt + step
                    if self.__dict__.setdefault("_auto_done", {}).get("drift") != nxt:
                        self._auto_done["drift"] = nxt
                        self.schedule_message(1, Notify(self._auto_run, self._auto_drift, scene, nxt, bpb, step))
            elif state.pop("drift", None) is not None:  # (4 Dec) FX drift switched off: the effects glide back to their start over a bar
                bpb = float(getattr(song, "signature_numerator", 4) or 4)
                back = self.__dict__.pop("_drift_back_beats", None)  # (5 Dec) Reset all's FX timing: glide over its countdown / jump
                self.schedule_message(1, Notify(self._auto_run, self._auto_drift, scene, None, bpb, bpb if back is None else max(0.0, back), True))
        except Exception as error:
            if not self.__dict__.get("_auto_err"):
                self._auto_err = True
                self.log_message(LOG_PREFIX + "auto: %r" % (error,))

    def _auto_run(self, act, scene, *extra):
        """(3 Dec) One automatic change, on the tick after the song-time callback (Live allows changes there)."""
        try:
            if scene is not self.__dict__.get("_auto_sec") and scene != self.__dict__.get("_auto_sec"):
                return
            act(scene, self._scene_cfg(scene), *extra)
        except Exception as error:
            self.log_message(LOG_PREFIX + "auto change: %r" % (error,))

    def _auto_shuffle(self, section, cfg):
        """Shuffle: each playing pool with more clips may swap to another (Chance); your own pick waiting is left alone."""
        chance = max(0, min(100, int(cfg.get("chance", 50))))  # (4 Dec) continuous %
        tracks = self._scene_all_tracks()
        changed = []
        for i in range(len(tracks)):
            if getattr(tracks[i], "is_foldable", False) or i in section.fresh:
                continue
            pool = section.pool(i)
            if len(pool) < 2:
                continue
            cur = section.slot(i)
            if not (slot_playing(cur) or slot_triggered(cur)) or random.uniform(0, 100) >= chance:
                continue
            new = random.choice([x for x in pool if x != cur])
            section.picks[i] = new
            section.fresh.add(i)
            changed.append(new)
        if changed:
            self._scene_fire(section, dict(cfg, legato=2) if CLOCK_SELECTOR else cfg, AUTO_QUANT, changed, others=False)  # (15 Dec) automatic: section clock
            if SCENE_DEBUG:
                self.log_message(LOG_PREFIX + "shuffle %s: %s" % (section.name, ", ".join(x.clip.name for x in changed)))

    def _auto_evolve(self, scene, cfg):
        """Evolve: one move as Clip start Random does (add / swap / remove; one always keeps playing)."""
        if random.uniform(0, 100) >= max(0, min(100, int(cfg.get("tchance", 100)))):
            return  # (4 Dec) Track chance: this point is skipped
        start, stop, first = self._scene_random_pick(scene)
        if start or stop:
            self._scene_fire(scene, dict(cfg, legato=2) if CLOCK_SELECTOR else cfg, AUTO_QUANT, start, others=False, stops=stop)  # (15 Dec) automatic: section clock
            if SCENE_DEBUG:
                self.log_message(LOG_PREFIX + "evolve %s: +%s -%s" % (scene.name, [x.clip.name for x in start], [x.clip.name for x in stop]))

    def _auto_drift(self, scene, cfg, point, bpb, step=None, back=False):
        """FX drift: at its timing (4 Dec; was every bar) the playing tracks' sends and macros glide to a new spot near
        their starting point - FX depth = how far, FX chance = the share that moves (not Filter: centre-open, up =
        high-pass); the phrase's last bar glides them all back."""
        amount = max(0, min(CONT_MAX["depth"], int(cfg.get("depth", 14)))) / 100.0  # (4 Dec) FX depth
        chance = max(0, min(100, int(cfg.get("dchance", 100))))  # (4 Dec) FX chance: the share of knobs that move
        glide = bpb if step is None else step  # (5 Dec) 0 = a jump (Reset all, FX timing Jump / Immediate)
        ref, ref_len = self._phrase_ref([])
        phrase = ref_len if ref_len >= bpb else 4 * bpb
        last = back or (point % phrase) >= phrase - bpb - 1e-6  # (4 Dec) back: drift switched off
        tracks = self._scene_all_tracks()
        slots = scene.clip_slots
        touched = self.__dict__.setdefault("_drift_touched", {})  # (6 Dec) every track drift has moved, to bring all of them back
        for i, track in enumerate(tracks):
            playing = i < len(slots) and not getattr(track, "is_foldable", False) and slots[i].has_clip and slot_playing(slots[i])
            if not playing and not (last and self._track_key(track) in touched):
                continue  # (6 Dec) the way back also visits tracks whose clip was swapped / taken out since
            if not last:
                touched[self._track_key(track)] = 1
            washp = None
            if self.__dict__.get("_frz_base") and self.__dict__.get("_frz_wn") is not None:
                try:
                    washp = list(track.mixer_device.sends)[self._frz_wn]
                except Exception:
                    washp = None
            for item, param in self._strip_value_cells(track, volume=False):
                try:
                    if getattr(param, "is_quantized", False) or "filter" in (getattr(param, "name", "") or "").lower():
                        continue
                    if washp is not None and param == washp:
                        continue  # (6 Dec) the Freeze wash has this send
                    if not last and random.uniform(0, 100) >= chance:
                        continue  # (4 Dec) this knob stays this time
                    start = self._strip_start_value(track, item, param)
                    if start is None:
                        continue
                    span = float(param.max - param.min)
                    target = float(start) if last else max(param.min, min(param.max, float(start) + random.uniform(-amount, amount) * span))
                    self._glide_one(param, target, beats=(glide if back else min(glide, bpb)) if last else glide)
                except Exception:
                    pass
        if back:
            touched.clear()  # all of them are on their way back

    def _scene_launched(self, scene):
        """Remember the scene launched last (from the controller or with the mouse in Live)."""
        if scene is not None:
            self._auto_user = True  # (10 Dec) launched by hand: the shuffles follow launches from now on, no picking up
        if scene is not None and scene != self.__dict__.get("_auto_sec"):
            self._auto_start(scene)  # (3 Dec) its Shuffle / Evolve / FX drift run while it plays (its own changes don't restart the clock)
        if scene is not None and scene != self._last_scene:
            self._last_scene = scene
            if self._page in (PAGE_SCENES,) + CLIP_PAGES:
                self._draw_all()

    def _on_scene_triggered(self, scene):
        try:
            if scene.is_triggered:
                self._scene_launched(scene)
                ev = self.__dict__.get("_city_ev")  # (5 Dec) the city view cuts on the next downbeat
                if ev is not None:
                    ev["scene"] += 1
                    try:
                        ev["sn"] = list(self.song().scenes).index(scene)
                    except Exception:
                        ev["sn"] = -1
        except Exception:
            pass

    def _scene_color(self, scene):
        clips = [s for s in scene.clip_slots if s.has_clip]
        if getattr(scene, "is_triggered", False) or any(slot_triggered(s) for s in clips):
            return self._waiting_color(live_color_to_ring(scene.color)) if RING_OWNER_COLOURS else RING_TRIGGERED
        if self._scene_playing(scene):
            return live_color_to_ring(scene.color) if RING_OWNER_COLOURS else RING_PLAYING
        selected = scene == self.song().view.selected_scene
        return live_color_to_ring(scene.color, 1.0 if selected else SCENE_DIM)

    def _scene_labels(self):
        labels = []
        for index in range(NUM_KNOBS):
            if index == PAGE_KEY:
                labels.append("STOP")
                continue
            scene = self._scene_at(index)
            if scene is None:
                labels.append("")
                continue
            name = (scene.name or "").strip()
            labels.append(param_label(name) if name else str(self._scene_offset + index + 1))
        return labels

    def _scenes_title(self):
        count = len(self.song().scenes)
        if not count:
            return "NO SCENES"
        first = self._scene_offset + 1
        last = min(self._scene_offset + self._spp(), count)
        return "SCENES %d-%d/%d" % (first, last, count)

    def _stop_all_clips(self):
        self._mv("stop all")  # (11 Dec) the move log
        self.__dict__.get("_play_jobs", {}).clear()  # (11 Dec) play modes: nothing comes back after Stop all
        return self._stop_all_body()

    def _stop_all_body(self):
        """Live's Stop All Clips (lands on Live's quantization, like its own button); the tablet's Stop all blinks."""
        if SCENE_SWAP:
            self._swap_end("Stop all", cancel=False)  # (15 Dec, 2c)
        self.song().stop_all_clips()
        self._stop_pending = time.time() + STOP_SHOW_S  # the tablet's Stop all blinks until everything has stopped
        self.show_message(MSG_PREFIX + "stop all clips")

    def _scene_push(self, index):
        if index == PAGE_KEY:
            self._stop_all_clips()
            return
        scene = self._scene_at(index)
        if scene is not None:
            self._scene_tap(index, scene)

    def _on_encoder_value(self, index, value):
        """Raw turns of unmapped knobs: knob 16 scrolls the scenes page; on the
        clips page knob 13 scrolls scenes and knob 16 scrolls tracks."""
        self._city_note_turn(index, ((value - 128) if value >= 64 else value) / 127.0)  # (5 Dec) city view
        if RING_LANGUAGE and not self._shift_held and not self._held[index] and self._sb is None \
                and (self._page in CLIP_PAGES or self._page == PAGE_TRACK_CLIPS) and self._mrow_role(index) is None:
            self._rl_turn_note(index)  # (15 Dec, 1) a red / blue ring shows its trim ring for a moment
        role = None if self._shift_held else self._mrow_role(index)
        if role is not None:  # (11 Dec) the Main row (Shift + turn on knobs 15 / 16 still scrolls)
            if role in MROW_MACROS:
                return  # mapped: Live moves the parameter itself
            if role == "freeze":
                self._frz_turn(index, value)
                return
            keep = self._mrow_enter()
            try:
                if role in ("speed", "pitch"):
                    self._mfx_turn(index, value)
                elif role == "vol":
                    self._mvol_turn(index, value)
                else:
                    self._reset_cd_turn(index, value)  # Reset: turn = Countdown, push + turn = FX timing
            finally:
                self._mrow_exit(keep)
            return
        if self._page == PAGE_FILM and not self._shift_held:
            self._film_turn(index, value)  # (7 Dec) the film page
            return
        if self._sb is not None and self._page in SB_PAGES and not self._shift_held:
            self._sb_turn(index, value)  # the scene launch settings
            return
        if self._page == PAGE_MASTER and index == FX_VOLUME_KNOB and not self._shift_held:
            self._mvol_turn(index, value)  # (11 Dec) Main Volume: turned by the script, never above 0 dB
            return
        if self._page == PAGE_MASTER and self._is_frz(index) and not self._shift_held:
            self._frz_turn(index, value)  # (5 Dec) turn = amount, push + turn = Countdown
            return
        if self._page == PAGE_MASTER and index in (MFX_SPEED, MFX_PITCH) and not self._shift_held:
            self._mfx_turn(index, value)
            return
        if self._page in (PAGE_FX, PAGE_MASTER) and index == self._reset_push() and not self._shift_held:
            self._reset_cd_turn(index, value)  # turn = Countdown, push + turn = FX timing
            return
        if self._page == PAGE_MIXER and self._held[index] and not self._shift_held \
                and self._mix_slots.get(index) is not None:
            self._mixer_solo_turn(index, value)
            return
        if not self._shift_held and self._page in (PAGE_FX, PAGE_MASTER) and index == self._var_knob() and self._var_mode():
            self._var_turn(index, value)  # the variation selector (Track FX knob 12, Master FX knob 15)
            return
        if not self._shift_held and self._page == PAGE_STRIPS:
            track, item, token = self._strip_cell(index)
            if token == "g_all":  # (1 Dec) the corner: turn = Countdown, push + turn = FX timing
                self._reset_cd_turn(index, value, "strips")
                return
            if token == "rs":  # (1 Dec) the Reset row: per track
                self._reset_cd_turn(index, value)
                return
            if token in ("g_trk", "g_fn", "g_row", "g_col"):
                if self._held[index]:  # push + turn: RANDOM (the release then does nothing)
                    self._turned_held[index] = True
                    self._strip_group_random(index, track, item, token, value)
                    return
                if token in ("g_row", "g_col"):
                    self._corner_turn(token, value)  # (3 Dec) the corner: GRAVITY / all sends + macros on every track
                    return
                self._strip_group_turn(track, item, token, value)
                return
        if self._shift_held:
            self._shift_turn_at = time.time()  # turning with Shift: the tablet hides its overlay for a moment
        if self._shift_held and index == KNOB_MODE_KNOB and (self._page in CLIP_PAGES or self._page == PAGE_TRACK_CLIPS):
            self._shift_used = True
            self._knob_mode_turn(value)
            return
        if self._page in (PAGE_SCENES,) + CLIP_PAGES:
            if not self._shift_held and self._scene_knob(index) is not None:
                if self._held[index]:
                    self._turned_held[index] = True  # push + turn: never a launch
                    if self._page in SB_PAGES:  # right = its launch settings open when you let go, left = not
                        d = 1 if value < 64 else -1
                        self._sb_arm[index] = max(0, self._sb_arm.get(index, 0) + d)
                    return
                self._scene_cfg_turn(index, value)  # turn = Timing
                return
        if self._page == PAGE_SECTIONS and not self._shift_held and self._held[index] \
                and self._clip_target(index)[0] == "slot":
            self._turned_held[index] = True  # push + turn on a pool: pick its next / previous clip (never a launch)
            self._sec_pick_turn(index, value)
            return
        if index in (NAV_LR_KNOB, NAV_UD_KNOB):
            if self._shift_held:
                self._shift_used = True
                self._nav_shifted(index, value)
                return
            # without Shift they are normal controls: mapped knobs move their parameter by themselves
            if self._page in CLIP_PAGES:
                self._clip_volume_turn(index, value)
            elif self._page == PAGE_TRACK_CLIPS and index < self._tc_n():
                self._tc_volume_turn(index, value)
            return
        if self._page == PAGE_TRACK_CLIPS:
            if index < self._tc_n():
                self._tc_volume_turn(index, value)  # any clip knob: the track's volume
            else:
                self._tc_scroll(index, value)
            return
        if self._page in (PAGE_MIXER, PAGE_DEVICE):
            self._nav_turn(index, value)
            return
        if self._page not in CLIP_PAGES and index not in (NAV_LR_KNOB, NAV_UD_KNOB):
            return  # other pages: only the navigation knobs are read raw
        if self._page in CLIP_PAGES:
            if index in self._clip_scroll_acc:
                self._clip_scroll(index, value)
            else:
                self._clip_volume_turn(index, value)
            return
        if self._page == PAGE_FX:
            self._fx_scroll(index, value)
            return
        if self._page == PAGE_STRIPS:
            self._strip_scroll(index, value)
            return
        if self._page != PAGE_SCENES or index != SCROLL_KNOB:
            return
        self._scene_scroll(value)

    def _scene_scroll(self, value):
        d = 1 if value < 64 else -1
        self._scroll_acc = (self._scroll_acc if self._scroll_acc * d > 0 else 0) + d  # reversing starts fresh
        if abs(self._scroll_acc) < self._scroll_steps():
            return
        step = 1 if self._scroll_acc > 0 else -1
        self._scroll_acc = 0
        count = len(self.song().scenes)
        new_offset = self._scene_offset + step * self._spp()
        if 0 <= new_offset < count:
            self._scene_offset = new_offset
            self._refresh_scenes()

    # ------------------------------------------------------------------ phone page (web server, polled)

    def _phone_screen_set(self, titles, cells, numbers, cell_numbers, title_mask, cells_mask, lines_mask, centered):
        """What the E16 screen shows on pages 2 and 8 (full names, before any rolling)."""
        self._phone_screen = {"page": self._page, "titles": [str(t or "") for t in titles],
                              "cells": [str(c or "") for c in cells], "numbers": list(numbers or [0] * 4),
                              "cell_numbers": list(cell_numbers or [0] * NUM_KNOBS), "title_mask": title_mask,
                              "cells_mask": cells_mask, "lines_mask": lines_mask, "centered": centered}
        self._phone_version += 1

    def _phone_set(self, title, labels):
        state = self._phone_state
        labels = [str(x or "") for x in list(labels)[:NUM_KNOBS]] + [""] * (NUM_KNOBS - len(labels))
        if state["title"] != title or state["labels"] != labels:
            state["title"], state["labels"] = str(title or ""), labels
            self._phone_version += 1

    @staticmethod
    def _phone_lan_address():
        """This Mac's address on the local network (no packet is sent)."""
        probe = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            probe.connect(("10.255.255.255", 1))
            return probe.getsockname()[0]
        except Exception:
            return socket.gethostname()
        finally:
            probe.close()

    def _net_info(self):
        """(8 Dec) The Mac's Wi-Fi network name and address, for the tablet's Connection section (looked up at most
        every 20 s: it starts small macOS tools)."""
        now = time.time()
        cached = self.__dict__.get("_net_info_c")
        if cached and now - cached[1] < 20.0:
            return cached[0]
        ssid, state = "", "off"
        try:
            import subprocess
            out = subprocess.run(["/usr/sbin/ipconfig", "getsummary", "en0"], capture_output=True, text=True, timeout=1).stdout
            m = re.search(r"^\s*SSID\s*:\s*(.+?)\s*$", out, re.M)
            if m:
                ssid = m.group(1)
            if not ssid:
                out = subprocess.run(["/usr/sbin/networksetup", "-getairportnetwork", "en0"], capture_output=True, text=True, timeout=1).stdout
                m = re.search(r"Current Wi-Fi Network:\s*(.+?)\s*$", out, re.M)
                if m:
                    ssid = m.group(1)
        except Exception:
            pass
        if ssid and "redacted" in ssid.lower():
            ssid, state = "", "hidden"  # (newer macOS hides the name from programs without location access)
        elif ssid:
            state = "on"
        info = {"ssid": ssid, "wifi": state, "ip": self._phone_lan_address(), "all": self._phone_all_addresses(),
                "port": PHONE_PORT}
        self._net_info_c = (info, now)
        return info

    @staticmethod
    def _phone_all_addresses():
        """Every network address this Mac has right now (Wi-Fi, iPhone hotspot, Ethernet...), from ifconfig."""
        try:
            import subprocess
            out = subprocess.run(["/sbin/ifconfig"], capture_output=True, text=True, timeout=1).stdout
            found = re.findall(r"\binet (\d+\.\d+\.\d+\.\d+)", out)
            return [a for a in found if not a.startswith("127.") and not a.startswith("169.254.")]
        except Exception:
            return []

    def _phone_start(self):
        if not PHONE_ENABLED or self._phone_server is not None:
            return
        # a fixed code: made once, then kept in tablet_code.txt next to this script, so the tablet's
        # bookmark keeps working even when the Mac's network name changes (others can't guess it)
        self._phone_code = self._stable_phone_code()
        try:
            server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server.bind(("0.0.0.0", PHONE_PORT))
            server.listen(PHONE_MAX_CLIENTS)
            server.setblocking(False)
            self._phone_server = server
            self._phone_url = "http://%s:%d/%s" % (self._phone_lan_address(), PHONE_PORT, self._phone_code)
            self.log_message(LOG_PREFIX + "phone page at %s" % self._phone_url)
            self._phone_show_link()
        except Exception as error:
            self._phone_server = None
            self.log_message(LOG_PREFIX + "phone page could not start: %r" % (error,))

    @staticmethod
    def _stable_phone_code():
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tablet_code.txt")
        try:
            with open(path) as handle:
                code = handle.read().strip()
            if re.match(r"^[0-9a-f]{8}$", code):
                return code
        except Exception:
            pass
        code = hashlib.sha256(os.urandom(32)).hexdigest()[:8]  # (release) the first time: a random code, kept in tablet_code.txt
        try:
            with open(path, "w") as handle:
                handle.write(code + "\n")
        except Exception:
            pass
        return code

    def _phone_show_link(self):
        """Keep the link in Live's status bar for PHONE_LINK_S (other messages overwrite it):
        the tick shows it again every second (see _phone_poll)."""
        self._phone_link_until = time.time() + PHONE_LINK_S
        self._phone_link_shown = 0.0

    def _phone_window(self):
        """The part of the session the controller shows now: (first track, count, first scene, count) or None."""
        tracks = list(self.song().visible_tracks)
        if self._page in CLIP_PAGES:
            scenes = [v for k, v in (self._row_entry(r) for r in range(self._rows_n())) if k == "scene"]
            width = len(self._clip_tracks())
            if scenes and width:
                return [self._clip_track_offset, width, scenes[0], len(scenes)]
            return [self._clip_track_offset, width, 0, 0] if width else None
        if self._page == PAGE_TRACK_CLIPS and self._tc_track in tracks:
            shown = [i for i in (self._tc_slot_index(k) for k in range(self._tc_n())) if i is not None]
            if shown:
                return [self._tc_t0, len(self._tc_shown_tracks()), min(shown), max(shown) - min(shown) + 1]
        return None

    def _phone_rows(self):
        """Clip pages: [0, the controller's top scene, rows shown, [], number of scenes]. The shape
        once held mixer rows above or below the scenes; the tablet still reads it this way."""
        if self._page not in CLIP_PAGES:
            return None
        return [0, self._clip_scene_offset, self._frame_h(), [], self._row_count()]

    def _phone_session(self, full):
        """The session for the phone: with full, names / colours / which slots hold clips
        (asked for every few seconds); else only what plays (asked for often, cheap)."""
        song = self.song()
        tracks = list(song.visible_tracks)
        out = {"page": self._page, "window": self._phone_window(), "rows": self._phone_rows(), "playing": song.is_playing,
               "tempo": song.tempo, "beat": song.current_song_time, "tracks": [],
               "empty_light": self._setup["empty_light"]}
        smap = None
        if self._page == PAGE_SECTIONS:  # (2 Dec) rows are sections: what plays, as section numbers; the tablet collapses its map
            smap = self._sec_scene_map()
            out["secs"] = [[s.first, s.last, s.name] for s in self._sections()]
        numbers = []
        if full:  # (13 Dec, SeihQN) Live's own track number (song.tracks + 1): a folded group's hidden tracks keep theirs, so there are gaps
            try:  # (visible_tracks is song.tracks in order, without the folded ones; Live's objects compare with ==, not by identity)
                every, j = list(song.tracks), 0
                for track in tracks:
                    while j < len(every) and not every[j] == track:
                        j += 1
                    numbers.append(j + 1 if j < len(every) else None)
                    j = j + 1 if j < len(every) else 0
            except Exception:
                numbers = []
        ginfo = self._grp_info(tracks) if full else None  # (13 Dec) groups: columns, brackets, fold marks, outlined cells
        for v, track in enumerate(tracks):
            entry = {}
            if ginfo is not None:
                entry.update(ginfo[v])
            try:
                if v < len(numbers) and numbers[v] is not None:
                    entry["num"] = numbers[v]
                entry["play"] = track.playing_slot_index
                entry["fired"] = getattr(track, "fired_slot_index", -1)
                if CLOCK_MARKS and entry["play"] is not None and entry["play"] >= 0 and self._ck_of(track, entry["play"]) is not None:
                    entry["ck"] = 1  # (15 Dec, 2b) its playing clip follows a clock: a small dot in its cell on the map
                if smap is not None:
                    entry["play"] = smap.get(entry["play"], -1)
                    entry["fired"] = smap.get(entry["fired"], -1)
                if self._is_grp(track):  # (13 Dec) a group column: the rows its members play / wait in (folded members too)
                    pr, fr = set(), set()
                    for i_, leaf in self._grp_leaves(track):
                        k_ = getattr(leaf, "playing_slot_index", -1)
                        f_ = getattr(leaf, "fired_slot_index", -1)
                        if k_ is not None and k_ >= 0:
                            pr.add(smap.get(k_, -1) if smap is not None else k_)
                        if f_ is not None and f_ >= 0:
                            fr.add(smap.get(f_, -1) if smap is not None else f_)
                    entry["gpr"], entry["gfr"] = sorted(pr), sorted(fr)
                entry["mute"] = bool(track.mute)
                entry["solo"] = bool(track.solo)
                if full:
                    entry["name"] = track.name
                    entry["color"] = track.color
                    try:  # audio or MIDI track (a group track has neither input)
                        entry["kind"] = "midi" if track.has_midi_input else "audio" if track.has_audio_input else "group"
                    except Exception:
                        pass
                    clips = []
                    for slot in track.clip_slots:
                        if slot.has_clip:
                            clips.append([slot.clip.name, slot.clip.color])
                        else:
                            clips.append(None if slot.has_stop_button else 0)  # None: ■ stop, 0: nothing
                    entry["clips"] = clips
            except Exception:
                pass
            out["tracks"].append(entry)
        if full:
            try:  # the Main (master) track: its name and colour, for the Main FX page (27 Nov)
                main = song.master_track
                out["main"] = {"name": main.name, "color": main.color}
            except Exception:
                pass
        if full:
            scenes = []
            for scene in song.scenes:
                try:
                    color = scene.color if getattr(scene, "color_index", None) is not None else None
                    scenes.append([scene.name, color])
                except Exception:
                    scenes.append(["", None])
            out["scenes"] = scenes
            out["songs"] = [dict(x) for x in self._songs()]  # (12 Dec) stacked songs ([] without SONG groups / markers)
        return out

    # ------------------------------------------------------------------ tablet ("deck") page

    @staticmethod
    def _param_text(param):
        try:
            return str(param.str_for_value(param.value))
        except Exception:
            pass
        try:
            return "%.2f" % param.value
        except Exception:
            return ""

    @staticmethod
    def _fraction(param):
        try:
            span = param.max - param.min
            return round((param.value - param.min) / span, 3) if span else 0.0
        except Exception:
            return None

    def _slot_progress(self, slot):
        """A playing clip: (how far through its loop 0-1, 'n bars' / 'n beats' left)."""
        try:
            clip = slot.clip
            pos = clip.playing_position
            if getattr(clip, "looping", True):
                start, end = clip.loop_start, clip.loop_end
            else:
                start, end = clip.start_marker, clip.end_marker
            length = end - start
            if length <= 0:
                return None, ""
            if CLOCK_MARKS and getattr(clip, "looping", True):
                # (15 Dec, 2b) its place in the loop, also before the loop region: 307 of the 384 clips in SeihQN's set have their
                # start marker away from the loop start (e.g. a clip starting at bar 1 that loops bars 3-5) - Live then plays the part before the
                # loop first and reports positions below loop_start, which the clamp below showed as an empty tile until the clip
                # looped round ("no fill until its next loop"); it is the phase the clocks and the line-up count in
                frac = ((pos - start) % length) / length
                left = (1.0 - frac) * length
            else:
                frac = max(0.0, min(1.0, (pos - start) / length))
                left = max(0.0, end - pos)
            bar = max(1, int(getattr(self.song(), "signature_numerator", 4)))
            if left >= bar:
                return round(frac, 3), "%d bars" % int(math.ceil(left / bar - 1e-6))
            return round(frac, 3), "%d beats" % int(math.ceil(left - 1e-6))
        except Exception:
            return None, ""

    def _clip_length_text(self, clip):
        """A clip's loop length: '8 bars', '1.5 bars', '3 beats'."""
        try:
            if getattr(clip, "looping", True):
                length = clip.loop_end - clip.loop_start
            else:
                length = clip.end_marker - clip.start_marker
            bar = max(1, int(getattr(self.song(), "signature_numerator", 4)))
            if length <= 0:
                return ""
            if length < bar:
                return "%g beats" % round(length, 2)
            bars = length / bar
            return ("%d bars" if abs(bars - round(bars)) < 1e-6 else "%.1f bars") % (round(bars) if abs(bars - round(bars)) < 1e-6 else bars)
        except Exception:
            return ""

    # ---------- (15 Dec, SeihQN, next build 2b) seeing the clock on the tiles
    def _mc_follow_note(self, track, row):
        """(15 Dec) Before a new launch on this track is recorded: what its playing clip followed (for _ck_of while the new
        clip waits)."""
        try:
            old = self._mc_follow().get(track)
            prev = self.__dict__.setdefault("_mc_follow_prev_d", {})
            if old is not None and old[0] != row:
                prev[track] = old
            elif old is None:
                prev.pop(track, None)
        except Exception:
            pass

    def _ck_of(self, track, row):
        """The clock (its dict) the clip in `row` of this track follows, or None: loose (selector Off, Start = Free, Clock: Own,
        a Clips page launch) or no clock running. Read from the multi-clock model's record of each launch."""
        if CLOCK_MODEL != "multi" or track is None or row is None or row < 0:
            return None
        try:
            entry = self._mc_follow().get(track)
            if entry and entry[0] != row and getattr(track, "playing_slot_index", -1) == row:
                prev = (self.__dict__.get("_mc_follow_prev_d") or {}).get(track)
                if prev and prev[0] == row:
                    entry = prev  # (15 Dec) a new clip waits on this track: the one playing keeps its clock until it stops
            elif entry and entry[0] == row and getattr(track, "playing_slot_index", -1) == row:
                (self.__dict__.get("_mc_follow_prev_d") or {}).pop(track, None)  # the new one plays: the old record is done
            if not entry or entry[0] != row or entry[1] is None or self._track_free(track) or self._tc_is_own(track, row):
                return None
            return self._mc_clocks().get(entry[1])
        except Exception:
            return None

    def _ck_fw(self, track, slot, row, cur):
        """A waiting clip on a clock: the fraction of its loop where it comes in (None: from the top, or not known)."""
        try:
            land = (self.__dict__.get("_mc_land_d") or {}).get(track)
            if not land or land[0] != row or cur is None:
                return None
            length = self._loop_len(slot.clip)
            if length <= 0:
                return None
            fw = ((float(land[1]) - float(cur["origin"])) % length) / length
            return round(fw, 3) if 0.002 < fw < 0.998 else None
        except Exception:
            return None

    def _ck_marks(self, tile, track, slot):
        try:
            row = list(track.clip_slots).index(slot)
        except Exception:
            return
        cur = self._ck_of(track, row)
        if cur is None:
            return
        tile["ck"] = 1
        if tile.get("fired") and not tile.get("play"):
            fw = self._ck_fw(track, slot, row, cur)
            if fw is not None:
                tile["fw"] = fw

    def _ck_best_waiting(self, pairs):
        """Scene / section / group tiles while they wait: "fw" of their longest waiting clip that follows a clock."""
        best, size = None, -1.0
        for track, slot in pairs:
            try:
                if track is None or not slot.has_clip or not slot_triggered(slot) or slot_playing(slot):
                    continue
                length = self._loop_len(slot.clip)
                if length > size:
                    best, size = (track, slot), length
            except Exception:
                pass
        if best is None:
            return None
        track, slot = best
        try:
            row = list(track.clip_slots).index(slot)
        except Exception:
            return None
        cur = self._ck_of(track, row)
        return self._ck_fw(track, slot, row, cur) if cur is not None else None

    def _slot_tile(self, slot, track=None):
        if slot is None:
            return None
        try:
            if not slot.has_clip:
                return {"empty": 1, "stop": 1 if getattr(slot, "has_stop_button", True) else 0,
                        "fired": 1 if slot_triggered(slot) else 0, "c": getattr(track, "color", None)}
            tile = {"n": slot.clip.name or "", "c": slot.clip.color, "len": self._clip_length_text(slot.clip)}
            if track is not None:
                tile["t"] = track.name
                tile["tc"] = track.color  # the track name is written in the track's colour
            if slot_triggered(slot):
                tile["fired"] = 1
            elif slot_playing(slot):
                tile["play"] = 1
                tile["f"], tile["v"] = self._slot_progress(slot)
            if CLOCK_MARKS and track is not None and (tile.get("fired") or tile.get("play")):
                self._ck_marks(tile, track, slot)  # (15 Dec, 2b) "ck": follows a clock; "fw": waiting, where in its loop it comes in
            return tile
        except Exception:
            return None

    def _push_kind(self, index):
        """What push `index` does on this page, for the tablet marker: (kind, label) or None.
        kind: reset (back to the original / snapshot), resetall (full reset), var (variation), mute."""
        page = self._page
        if page == PAGE_FILM:
            return None  # (7 Dec) the film tiles carry their own push
        role = self._mrow_role(index)
        if role in MROW_IDENT:
            return self._mrow_wrap(index, self._push_kind, index)  # (11 Dec) the Main row: as on Main FX
        if role == "freeze":
            return ("reset", "Reset")
        if role in MROW_MACROS:
            return ("reset", "Default") if self._mrow_macro(role)[1] is not None else None
        if page == PAGE_MASTER and (index in (MFX_SPEED, MFX_PITCH) or self._is_frz(index) or self._is_frzp(index)):
            return ("reset", "Reset")  # (1 Dec) Speed / Pitch: back to the original
        if page in (PAGE_FX, PAGE_MASTER):
            if index == self._reset_push():
                if page == PAGE_FX:  # track FX: this track only (short = reset, long = save its snapshot)
                    return ("reset", "Reset track") if self._fx_target() is not None else None
                return ("reset", "Reset all")  # (1 Dec) a reset push like the others: white / amber, on the grid
            if index == self._var_knob() and self._var_mode():
                shown = self._var_shown()
                return ("varon", "V%d" % (shown + 1) if shown >= 0 else "V")  # push 12: activate the picked variation
            if index < FX_MACROS:  # both FX pages: each macro push puts that macro back (long push: saves it)
                return ("reset", "Default") if self._fx_param(index) is not None else None
            if index in self._fx_reset_positions() and self._fx_param(index) is not None:
                return ("reset", "Original")
            return None
        if page == PAGE_STRIPS:
            track, item, param = self._strip_cell(index)
            if param is None:
                return None
            if not isinstance(param, str):  # (28 Nov) a Live parameter: comparing it with text goes through Live - slow
                return ("reset", "Default")
            if param == "g_fn":
                kind = self._strip_kind(item)[0]
                if kind in ("mute", "solo"):
                    return (kind, kind[0].upper())
                if kind == "sync":
                    return ("sync", "All")
                if kind == "play":
                    return ("stop", "Stop")
                return ("reset", "Default")
            if param in ("g_all", "g_trk", "g_row", "g_col"):
                return ("reset", "Default")
            if param == "rs":
                return ("reset", "Reset")  # (1 Dec) the Reset row: this track's strip, white / amber, its own Countdown
            if param == "mute":
                return ("mute", "M")
            if param == "sync":
                return ("sync", "Own" if self._track_free(track) else "Follow")  # (3 Dec) push = Follow <-> Own (10 Dec, SeihQN: Clock, was Sync Phrase / Free)
            if param == "solo":
                return ("solo", "S")
            if param == "play":
                return ("stop", "Stop") if self._remember_playing(track) else (("launch", "Again") if self._last_played_slot(track) is not None else None)
            return ("reset", "Default")
        if page in CLIP_PAGES:
            try:
                kind, target = self._clip_target(index)
            except Exception:
                return None
            if kind == "scene":
                return self._scene_push_kind(target)
            if kind == "group":
                return None  # (13 Dec) the group tile draws its own launch symbol and stop square
            if kind == "slot":
                tracks = self._clip_tracks()
                column = self._clip_cell(index)[1]
                track = tracks[column] if column < len(tracks) else None
                if target.has_clip:
                    if CLIP_SHOW_MUTE and track is not None and getattr(track, "mute", False):
                        return ("unmute", "Unmute")
                    return ("stop", "Stop") if (slot_playing(target) or slot_triggered(target)) else ("launch", "Launch")
                return ("stop", "Stop") if getattr(target, "has_stop_button", True) else None
            return None
        if page == PAGE_MIXER:
            return ("mute", "M") if self._mix_slots.get(index) else None
        if page == PAGE_DEVICE:
            return ("reset", "Default") if self._dev_target(index)[1] is not None else None
        if page == PAGE_SCENES:
            if index == PAGE_KEY:
                return ("stopall", "Stop all")
            return self._scene_push_kind(self._scene_at(index)) if self._scene_at(index) is not None else None
        if page == PAGE_TRACK_CLIPS:
            slot = self._tc_slot(index)
            if slot is None or self._tc_grp_cell(index) is not None:
                return None
            if not slot.has_clip:  # (12 Dec) an empty place: its stop button, as on Scenes
                return ("stop", "Stop") if getattr(slot, "has_stop_button", True) else None
            return ("stop", "Stop") if (slot_playing(slot) or slot_triggered(slot)) else ("launch", "Launch")
        return None

    def _deck_tiles(self):
        """What knobs 1-16 do on this page, for the tablet tiles (with the push marker)."""
        tiles = self._deck_tiles_base()
        try:
            defaults = self._mix_defaults()  # the default tick on volume / send rings
        except Exception:
            defaults = {}
        fx_devices = False  # (Track FX tiles 1-12 used to be a device list; they show the macros now)
        # what a turn does where the tile shows something else (a clip): "Vol -3.2 dB"
        for index in range(NUM_KNOBS):
            tile = tiles[index]
            if not tile or tile.get("empty"):
                continue
            try:
                if self._page in CLIP_PAGES and self._clip_target(index)[0] == "slot":
                    column = self._clip_cell(index)[1]
                    tracks = self._clip_tracks()
                    if column < len(tracks):  # a playing clip: its track's volume; an idle one: its launch volume
                        kind_, slot_ = self._clip_target(index)
                        self._clip_knob_info(tile, tracks[column], slot_ if kind_ == "slot" else None, defaults, self._clip_slot_index(index), index)
                        self._hold_marks(tile, index)
                elif self._page == PAGE_TRACK_CLIPS and index < self._tc_n() and self._tc_cell_track(index) is not None \
                        and self._tc_grp_cell(index) is None:  # (13 Dec) a group tile has no clip knob
                    self._clip_knob_info(tile, self._tc_cell_track(index), self._tc_slot(index), defaults, self._tc_slot_index(index), index)
                    self._hold_marks(tile, index)
                    pass  # (12 Dec, SeihQN) the clip's own colour, as on Scenes (was: the scene's colour)
                elif tile.get("f") is not None and "play" not in tile and "kl" not in tile:
                    # a knob value tile: the tablet draws it as a knob circle with the label above
                    if "v" in tile:
                        tile["kl"], tile["kv"], tile["kf"] = tile.get("n", ""), tile["v"], tile["f"]
                    else:  # mixer / send rows: the value sits in "n"
                        label = tile.get("t") or ""
                        tile["kl"] = label if label.startswith("Send ") else "Vol"
                        tile["kv"], tile["kf"] = tile.get("n", ""), tile["f"]
                    param = self._knob_param(index)
                    self._seg_marks(tile, param)
                    value = self._param_lookup(defaults, param)
                    if value is not None:
                        tile["kd"] = self._value_fraction(param, value)
                    elif param is not None:  # every other knob: its own default (snapshot for macros, else Live's default)
                        value = self._knob_default(index, param)
                        if value is not None:
                            tile["kd"] = self._value_fraction(param, value)
                    if self._page == PAGE_MIXER:
                        self._hold_marks(tile, index)  # long push: the volume is being saved
            except Exception:
                pass
        for index in range(NUM_KNOBS):
            try:
                push = self._push_kind(index)
            except Exception:
                push = None
            if push is None:
                continue
            if tiles[index] is None:
                if push[0] in ("var",) or (fx_devices and index < FX_MACROS):
                    continue  # no tile here: a variation push without a device / macro shown
                tiles[index] = {"n": push[1]}  # a push without a knob value (master FX push 16)
            tiles[index]["p"] = push[0]
            if push[0] == "varsel" and self._page == PAGE_FX:
                count = self._variation_count()
                try:
                    current = int(self._fx_rack.selected_variation_index)
                except Exception:
                    current = -1
                pick = self._var_pick
                tiles[index]["pv"] = "V%d" % ((pick if pick is not None else current) + 1) if (pick is not None or current >= 0) else "V"
            elif push[0] == "varsel":
                count = self._variation_count()
                try:
                    current = int(self._fx_rack.selected_variation_index)
                except Exception:
                    current = -1
                pick = self._var_pick
                tiles[index].update({"n": "Variation", "vs": 1, "vc": count, "vcur": current,
                                     "vpick": pick if pick is not None else -1})
            if push[0] == "reset" and not getattr(self, "_nb_listing", False) and (self._listing_view is None or self._listing_view == getattr(self, "_strip_view", None)):
                if self._held[index] and not self._combo_used[index] and not self._turned_held[index]:
                    tiles[index]["hold"] = self._held_ms(index)  # being held: ms so far (the tablet's sweep; not once turned)
                saved = self._default_saved
                if saved and saved[0] == index and saved[1] == self._page and time.time() < saved[2]:
                    tiles[index]["saved"] = 1
                flash = self.__dict__.get("_push_flash")
                if flash and flash[0] == index and flash[1] == self._page and time.time() - flash[3] < PUSH_FLASH_S:
                    tiles[index]["fl"] = flash[2]  # what the push just did: that symbol blinks on the tablet
                queued = self.__dict__.get("_rs_pending", {}).get(index)
                if queued and queued["page"] == self._page:
                    tiles[index]["rq"] = queued["kind"]  # waiting for its grid point: white or amber (blinks)
            if push[0] == "reset" and self._page in (PAGE_FX, PAGE_MASTER) and index == self._reset_push():
                # (1 Dec) a reset tile like the others: placeholder ring, crosshair (red on Main FX = everything,
                # as the Strips corner), amber right only when the snapshot differs from the start; no name (no turn)
                tiles[index].update(self._rcd_fields(self._rcd_key(index)))  # (1 Dec) turn = Countdown, push + turn = FX timing
                tiles[index]["amb"] = 1 if self._fx_reset_amber() else 0
                for gone in ("n", "pd", "rt", "armed", "ks"):
                    tiles[index].pop(gone, None)
                tiles[index]["rbg"] = 1  # (1 Dec) every reset tile with its own Countdown: red background, white crosshair (Trk FX too)
            elif push[0] == "reset":
                try:
                    text = self._reset_text(index)
                except Exception:
                    text = None
                if text:
                    tiles[index]["pd"] = text
                try:
                    param, value = self._reset_info(index)
                    if param is not None and value is not None:
                        tiles[index]["kd"] = self._value_fraction(param, value)
                except Exception:
                    pass
            if push[0] in ("var", "varon"):
                tiles[index]["pv"] = push[1]
        if self._page == PAGE_MASTER and self._var_mode():  # Master FX knob 12: the same variation selector as Track FX
            tiles[FX_VAR_KNOB] = {"n": "Variation", "vsel": 1, "vc": self._variation_count(), "vact": self._var_active(),
                                      "vnames": list(FX_VARIATION_NAMES) if is_fx_rack_name(getattr(self._fx_rack, "name", "")) else [],
                                      "vcand": self._var_cand if self._var_cand is not None else -1,
                                      "dirty": 1 if self._var_dirty else 0, "vbl": 1 if self._var_blinking() else 0, "p": "varon"}
        self._start_ticks(tiles)
        if self._page == PAGE_MASTER:  # (1 Dec) Speed and Pitch next to the main volume (their own start / saved marks)
            self._frz_view_tiles(tiles)  # (5 Dec) the Freeze view: Freeze + the Pro-R controls
            for index in (MFX_SPEED, MFX_PITCH):
                tiles[index] = self._mfx_tile(index)
                flash = self.__dict__.get("_push_flash")
                if flash and flash[0] == index and flash[1] == self._page and time.time() - flash[3] < PUSH_FLASH_S:
                    tiles[index]["fl"] = flash[2]
        self._mo_marks(tiles)  # (6 Dec) motion loops: the tablet draws a playhead on looping knobs
        self._grp_edges(tiles)  # (13 Dec) groups: a member's thin top edge, a group's fold mark on the Mixer
        if self._mrow_on():
            self._mrow_tiles(tiles)  # (11 Dec) the Main row: Main FX's own tiles on knobs 13-16
        return tiles

    def _start_ticks(self, tiles):
        """Every knob tile: "ks" = the set's starting point (white tick); "kd" (amber) stays
        only where the saved default differs from it."""
        try:
            starts = self._mix_starts()
        except Exception:
            starts = []
        for index in range(NUM_KNOBS):
            tile = tiles[index]
            if not tile or tile.get("kf") is None:
                continue
            try:
                if "ks" not in tile:
                    param = self._knob_param(index)
                    if param is not None:
                        value = self._param_lookup(starts, param)
                        if value is None:
                            value = self._knob_start(index, param)
                        if value is not None:
                            tile["ks"] = self._value_fraction(param, value)
                if tile.get("kd") is not None and tile.get("ks") is not None and abs(tile["kd"] - tile["ks"]) < 0.004:
                    del tile["kd"]  # saved default = starting point: one (white) tick
            except Exception:
                pass

    def _mix_starts(self):
        """[(volume / send param, its starting point)] for every track."""
        memo = TICK_MEMO[0]
        if memo is not None and "ms" in memo:
            return memo["ms"]
        out = []
        song = self.song()
        for track in list(song.visible_tracks) + [song.master_track]:
            out.extend(self._baseline.get(track, []))
        if memo is not None:
            memo["ms"] = out
        return out

    def _knob_start(self, index, param):
        """A knob's starting point when it isn't a volume / send: a rack macro's value in the
        track's starting point, else the parameter's own default in Live (None if it has none)."""
        try:
            role = self._mrow_role(index)
            if role in MROW_MACROS and self._mrow_start(role) is not None:
                return self._mrow_start(role)  # (11 Dec) the Main row, Shape: the macro's start on Main (none yet: Live's default)
            if self._page in (PAGE_FX, PAGE_MASTER) and index < FX_MACROS:
                track = self._fx_target() if self._page == PAGE_FX else self.song().master_track
                start = self._start(track) if track is not None else None
                if start is not None and index < len(start[1]):
                    return start[1][index]
            if self._page == PAGE_STRIPS:
                track, item, _ = self._strip_cell(index)
                kind, n = self._strip_kind(item)
                start = self._start(track) if kind == "macro" and track is not None else None
                if start is not None and n < len(start[1]):
                    return start[1][n]
            if getattr(param, "is_quantized", False):
                return None
            value = getattr(param, "default_value", None)
            return float(value) if value is not None else None
        except Exception:
            return None

    def _clip_knob_info(self, tile, track, slot, defaults, slot_index=None, index=None):
        """A clip tile's knob: the clip's trim ("Trim", dB around 0). White tick: 0 dB;
        amber tick: its saved trim, if it has one. No clip: the track volume."""
        if slot is not None and getattr(slot, "has_clip", False) and slot_index is not None:
            pm, pc = self._clip_play(track, slot_index, slot)
            if pm:  # (11 Dec, SeihQN) a clip that doesn't simply loop shows it, in every knob mode (lower-left mark)
                tile["pm"] = pm
                if pm in (2, 3):
                    tile["pmc"] = pc
        if self._knob_mode and slot is not None and getattr(slot, "has_clip", False) and slot_index is not None \
                and KNOB_MODES[self._knob_mode][1][0] == "p":
            # (11 Dec, tile rules) turn = the mode: a segmented ring, the word as the value; left of the ring (push + turn)
            # the coin + chance for Passes / Part; while push + turn the ring shows the chance; white dot = Loop (the
            # default), amber dot = the saved mode (long push); push / double push stay launch / stop on clip tiles
            mode, chance = self._clip_play(track, slot_index, slot)
            word = PLAY_MODES[mode]
            tile["tu"] = "Play " + word
            tile["kl"], tile["kv"] = "Play", word
            tile["kseg"], tile["kon"] = len(PLAY_MODES), mode
            tile["kf"] = mode / float(len(PLAY_MODES) - 1)
            tile["ks"] = 0.0
            sv = self._clip_play_saved(track, slot_index, slot)
            if sv is not None and sv[0] != 0:
                tile["kd"] = sv[0] / float(len(PLAY_MODES) - 1)
            if mode in (2, 3):
                tile["pch"] = chance
                if index is not None and self._held[index] and self._turned_held[index]:
                    tile["pchv"] = 1  # push + turn: the ring shows the chance
                    tile.pop("kseg", None); tile.pop("kon", None); tile.pop("kd", None)
                    tile["kv"], tile["kf"], tile["ks"] = str(chance), chance / 100.0, PLAY_CHANCE_DEFAULT / 100.0
            return
        if self._knob_mode and slot is not None and getattr(slot, "has_clip", False):
            param = self._mode_param(track)
            if param is not None:
                self._knob_info(tile, KNOB_MODES[self._knob_mode][0], param, defaults)
            else:
                tile["kl"], tile["kv"], tile["kf"] = KNOB_MODES[self._knob_mode][0], "-", None
            return
        if slot is None or slot_index is None or not getattr(slot, "has_clip", False):
            param = track.mixer_device.volume
            base = self._baseline.get(track)
            if base:
                tile["ks"] = self._value_fraction(param, base[0][1])
            self._knob_info(tile, "Vol", param, defaults)
            return
        db = self._clip_trim(track, slot_index)
        text = self._trim_text(db)
        tile["tu"] = "Trim " + text + ("" if self._trim_param(track) is not None else " (no Utility)")
        tile["kl"], tile["kv"], tile["kf"] = "Trim", text, self._trim_fraction(db)
        tile["ks"] = 0.5  # white tick: 0 dB, the clip as it is
        saved = self._clip_saved(track, slot_index)
        if saved is not None and abs(saved) >= 0.05:
            tile["kd"] = self._trim_fraction(saved)  # amber tick: this clip's saved trim

    def _stop_tile(self, name, index, tracks):
        """Stop all (Scenes) / Stop (Track Clips): lit while pushed, blinking until what it
        stops has stopped (Live stops on the next bar), dim when nothing plays."""
        tile = {"n": name, "stopall": 1}
        playing = False
        for track in tracks:
            try:
                if track.playing_slot_index >= 0:
                    playing = True
                    break
            except Exception:
                pass
        if self._held[index]:
            tile["held"] = 1
        if playing and time.time() < self._stop_pending:
            tile["fired"] = 1
        if not playing:
            tile["idle"] = 1
        return tile

    def _hold_marks(self, tile, index):
        """A clip or Mixer track held (long push = save its volume as default): the badge flickers, then green."""
        if self._held[index] and not self._combo_used[index] and not self._turned_held[index]:
            tile["hold"] = self._held_ms(index)
        saved = self._default_saved
        if saved and saved[0] == index and saved[1] == self._page and time.time() < saved[2]:
            tile["saved"] = 1

    def _knob_info(self, tile, label, param, defaults=None):
        """What the knob turns where the tile shows a clip: label, value text, position 0-1, default."""
        text = self._param_text(param)
        tile["tu"] = label + " " + text
        tile["kl"], tile["kv"], tile["kf"] = label, text, self._fraction(param)
        value = self._param_lookup(defaults, param)
        if value is not None:
            tile["kd"] = self._value_fraction(param, value)

    def _deck_tiles_base(self):
        song = self.song()
        page = self._page
        if page == PAGE_FILM:
            return self._film_tiles()  # (7 Dec)
        tiles = [None] * NUM_KNOBS
        if page == PAGE_FX:
            # Track FX on the tablet: what the controller knobs do - the rack's macros on tiles 1-12 (shown only;
            # the controller turns them, the tablet doesn't recall anything), volume / sends on the bottom row
            track = self._fx_target()
            if self._var_mode():  # knob 12: the variation selector, one segment per variation
                names = list(FX_VARIATION_NAMES) if is_fx_rack_name(getattr(self._fx_rack, "name", "")) else []
                tiles[FX_VAR_KNOB] = {"n": "Variation", "vsel": 1, "vc": self._variation_count(), "vact": self._var_active(), "vnames": names,
                                      "vcand": self._var_cand if self._var_cand is not None else -1,
                                      "dirty": 1 if self._var_dirty else 0, "vbl": 1 if self._var_blinking() else 0,
                                      "c": getattr(track, "color", None)}
            preview = None
            if self._var_mode() and self._var_cand is not None and time.time() < self._var_preview_until:
                preview = self._var_targets(self._var_cand)  # for a few seconds: where the picked variation will put each macro
            elif self._var_mode() and self._var_goal is not None and self._glide is not None:
                preview = self._var_targets(self._var_goal)  # activated: each mark stays until its macro got there
            else:
                self._var_goal = None
            for index in range(FX_MACROS):
                param = self._fx_param(index)
                if param is not None:
                    try:
                        tiles[index] = {"n": param.name, "v": self._param_text(param), "f": self._fraction(param),
                                        "c": getattr(track, "color", None)}
                        if preview is not None and index < len(preview):
                            span = (param.max - param.min) or 1.0
                            if abs(float(param.value) - preview[index]) > 0.006 * span:  # already there: no mark
                                tiles[index]["kp"] = self._value_fraction(param, preview[index])
                    except Exception:
                        pass
            if page == PAGE_MASTER:  # (1 Dec) Speed and Pitch next to the main volume
                for index in (MFX_SPEED, MFX_PITCH):
                    tiles[index] = self._mfx_tile(index)
                self._frz_view_tiles(tiles)  # (5 Dec) the Freeze view: Freeze + the Pro-R controls
            names = {FX_VOLUME_KNOB: "Volume", FX_SEND_A_KNOB: "Send A", FX_SEND_B_KNOB: "Send B", FX_SEND_C_KNOB: "Send C"}
            for index in range(FX_MACROS, NUM_KNOBS):
                param = self._fx_param(index)
                if page == PAGE_MASTER and index in (MFX_SPEED, MFX_PITCH):
                    continue
                if param is not None:
                    tiles[index] = {"n": names.get(index, param.name), "v": self._param_text(param), "f": self._fraction(param),
                                    "c": getattr(track, "color", None),
                                    "m": 1 if index == FX_VOLUME_KNOB and getattr(track, "mute", False) else 0}
            return tiles
        if page in CLIP_PAGES:
            tracks = self._clip_tracks()
            for index in range(NUM_KNOBS):
                try:
                    kind, target = self._clip_target(index)
                except Exception:
                    continue
                column = self._clip_cell(index)[1]
                track = tracks[column] if column < len(tracks) else None
                if kind == "group":
                    tiles[index] = self._grp_tile(target[0], target[1])  # (13 Dec) a group's launch tile
                    self._hold_marks(tiles[index], index)  # (13 Dec) long push = save the trim
                elif kind == "slot":
                    tiles[index] = self._slot_tile(target, track)
                    if page == PAGE_SECTIONS and tiles[index] is not None and track is not None:  # (2 Dec) a clip pool
                        size = len(self._row_scene(self._row_entry(index // 4)[1]).pool(self._track_pos(track)))
                        if size > 1:
                            tiles[index]["pool"] = size  # the stacked edge
                            tiles[index]["pk"] = 1  # push + turn: pick another clip (left of the ring)
                elif kind == "scene":
                    playing = self._scene_playing(target)
                    number = target.first + 1 if isinstance(target, Section) else list(song.scenes).index(target) + 1  # (a section: its first scene's number)
                    tiles[index] = {"n": (target.name or "").strip() or "Scene %d" % number,
                                    "c": target.color if getattr(target, "color_index", 0) is not None else None,
                                    "scene": 1, "sn": number, "play": 1 if playing else 0,
                                    "fired": 1 if getattr(target, "is_triggered", False) else 0}
                    self._scene_tile_extra(tiles[index], target, index)
            return tiles
        if page == PAGE_SCENES:
            for index in range(NUM_KNOBS):
                if index == PAGE_KEY:
                    tiles[index] = self._stop_tile("Stop all", index, list(song.visible_tracks))
                    continue
                scene = self._scene_at(index)
                if scene is not None:
                    tiles[index] = {"n": (scene.name or "").strip() or "Scene %d" % (self._scene_offset + index + 1),
                                    "c": scene.color, "scene": 1, "sn": self._scene_offset + index + 1, "play": 1 if self._scene_playing(scene) else 0,
                                    "fired": 1 if getattr(scene, "is_triggered", False) else 0}
                    self._scene_tile_extra(tiles[index], scene, index)
            return tiles
        if page == PAGE_TRACK_CLIPS:
            for index in range(self._tc_n()):
                track = self._tc_cell_track(index)  # (12 Dec, SeihQN) as on Scenes: an empty place shows its stop button (track colour)
                cell = self._tc_grp_cell(index)
                if cell is not None:
                    tiles[index] = self._grp_tile(cell[0], cell[1])  # (13 Dec) a group's launch tile
                    self._hold_marks(tiles[index], index)  # (13 Dec) long push = save the trim
                    continue
                tiles[index] = self._slot_tile(self._tc_slot(index), track) if self._tc_slot(index) is not None else None
                if tiles[index] and not tiles[index].get("empty"):
                    tiles[index].pop("t", None)  # no track name on the tile (the title bar has it), as on Scenes
                    tiles[index].pop("tc", None)
            return tiles
        for index in range(NUM_KNOBS):
            param = self._knob_param(index)
            if param is None:
                continue
            try:
                tile = {"n": param.name, "v": self._param_text(param), "f": self._fraction(param)}
                if page == PAGE_MIXER:
                    entry = self._mix_slots.get(index)
                    if entry:
                        track = entry.track
                        tile = {"t": track.name, "n": self._param_text(param), "f": self._fraction(param), "c": track.color,
                                "m": 1 if track.mute else 0, "s": 1 if getattr(track, "solo", False) else 0}
                        if self.__dict__.get("_mix_kp") is not None:
                            tile["vi"] = self._index_of(list(self.song().visible_tracks), track)  # (13 Dec) Mixer per song: the knobs aren't one run of tracks
                        clip, playing = self._track_clip_name(track)
                        if clip:
                            tile["cn"], tile["cp"] = clip, playing
                        waiting = self._mx_waiting(index, track)
                        if waiting:
                            tile["pend"] = waiting  # mute / solo (or both) waiting for its beat: blinks on the tablet
                        tile["st"] = self._mx_stop_state(track)  # (13 Dec) double push = stop: the red square right of the ring
                        trim = self._trim_param(track)  # the clip trim heard now (read-only here: the knob is the fader)
                        if trim is not None and getattr(track, "playing_slot_index", -1) >= 0:
                            tile["tr"] = "Trim " + self._trim_text(self._trim_db(trim))  # also at 0 dB: shows the trim is there
                        level = self._track_level(track)
                        if level is not None:
                            tile["lv"] = level
                elif page == PAGE_STRIPS:
                    track, item, _ = self._strip_cell(index)
                    tile["t"] = track.name if track is not None else ""
                    tile["c"] = getattr(track, "color", None)
                    kind, n = self._strip_kind(item)
                    if kind == "vol":
                        tile["n"] = "Volume"
                        level = self._track_level(track) if track is not None else None  # the level meter (as on the Mixer)
                        if level is not None:
                            tile["lv"] = level
                    elif kind == "send":
                        tile["n"] = "Send " + SEND_LETTERS[n % len(SEND_LETTERS)]
                tiles[index] = tile
            except Exception:
                pass
        if page == PAGE_STRIPS:
            for index in range(NUM_KNOBS):
                track, item, param = self._strip_cell(index)
                if not isinstance(param, str) or track is None:
                    continue
                if param.startswith("g_"):
                    tiles[index] = self._strip_group_tile(track, item, param)
                    armed = self._strip_random_active(index) if tiles[index].get("rnd") else 0
                    if armed > 0:
                        tiles[index]["rnd"] = 2  # RANDOM armed (held + turned right): fires on release
                        tiles[index]["kv"] = "\u00b1%d%%" % round(armed * 100)  # how much, in the value's place while armed
                    continue
                if param == "rs":   # (1 Dec) a red reset tile for this track: turn = Countdown, push + turn = FX timing
                    tiles[index] = dict(self._rcd_fields(self._rcd_key(index)), p="reset", rbg=1, t=track.name, c=track.color)
                    if not getattr(self, "_nb_listing", False):   # the amber check only for the tracks on the knobs (it is slow)
                        try:
                            if self._strip_saved_differs(self._strip_group_cells(track, item, "g_trk")):
                                tiles[index]["amb"] = 1
                        except Exception:
                            pass
                    continue
                if param == "mute":
                    on, name = bool(getattr(track, "mute", False)), "Mute"
                elif param == "sync":
                    on, name = not self._track_free(track), "Clock"  # (3 Dec) on = Follow (10 Dec: was "Sync")
                elif param == "solo":
                    on, name = bool(getattr(track, "solo", False)), "Solo"
                else:
                    on, name = self._remember_playing(track), "Play"
                tiles[index] = {"t": track.name, "c": track.color, "n": name, "tog": param, "on": 1 if on else 0}
        return tiles

    def _deck_frame(self):
        """The shared 4 x 4 frame: first track, tracks wide, and the rows (as _phone_rows)."""
        mix = [max(0, min(self._clip_track_offset, len(self.song().visible_tracks) - MIXER_TRACKS)), MIXER_TRACKS]
        if self._page == PAGE_MIXER and self.__dict__.get("_mix_kp") is not None:
            shown = [e.track for i, e in self._mix_slots.items() if i < self.MIX_SONG_N]
            tracks = list(self.song().visible_tracks)
            vis = sorted(v for v in (self._index_of(tracks, t) for t in shown) if v >= 0)
            if vis:
                mix = [vis[0], vis[-1] - vis[0] + 1]  # (13 Dec) Mixer per song: the white outline round the song's tracks shown
        return {"t": self._clip_track_offset, "w": CLIP_TRACKS,
                "rows": [0, self._clip_scene_offset, self._frame_h(), [], self._row_count()],  # as _phone_rows; (13 Dec) [2]: clipped to the song
                "rn": self._rows_n(),  # (13 Dec) the square's full height (4, 3 with the Main row): the tablet snaps / clamps with it
                "mix": mix,
                "so": self._tc_t0 if self._page == PAGE_TRACK_CLIPS else self._strip_offset,  # Strips / Clips: their own first track, apart from the frame
                "song": self._song_shown()}  # (12 Dec) songs: the song the frame (Clips: its tracks) is in, -1 without songs

    def _deck_state(self):
        out = self._deck_state_main()
        if CLOCK_SELECTOR and isinstance(out, dict):
            out["clocksel"] = self._clocksel()  # (15 Dec) the clock selector: "off" / "scene" / "section"
        if isinstance(out, dict):
            out["ctl"] = self._ctl.tablet_info()  # (15 Dec, generic step 2) which controller, what it can show (caps)
        if not MARK_BUTTON and isinstance(out, dict):
            out["mark"] = 0  # (15 Dec) Mark off: the tablet hides its Mark button and setting (key absent = Mark on)
        if not FILM_PAGE and isinstance(out, dict):
            out["filmpage"] = 0  # (15 Dec) Film off: the tablet drops Film from its page bar (key absent = Film on)
        return out

    def _deck_state_main(self):
        self._si_memo = {}  # (27 Nov) strip lists cached while this state is built
        TICK_MEMO[0] = {}  # (28 Nov) ...and snapshots, mix parameters / targets, lookup tables
        try:
            back = self.__dict__.get("_mixov_from")
            if back is not None and self._page in MIXOV_PAGES:  # (4 Dec) the controller on the Mixer, shown over the navigator; the tablet keeps the Sections + their settings
                mt = self._tile_names(self._deck_tiles())
                self._page, self._sb = back, self.__dict__.get("_sb_keep")
                try:
                    out = self._deck_state_body()
                finally:
                    self._page, self._sb = self._mixov_pg(), None
                out.update({"mixov": 1, "mxa": 1, "mt": mt, "mpg": self._page})
                if self._page == PAGE_MASTER:
                    out["mfxp"] = self._mfx_page_state()
                    out["mfxv"] = self._mfx_view_state()
                return out
            out = self._deck_state_body()
            if self.__dict__.get("_mixov_on") and self._page == PAGE_SECTIONS and self._sb is not None:  # settings active, the Mixer shown beside them
                self._page = self._mixov_pg()
                keep_fx = (self._fx_rack, self._fx_macros, self._fx_extra)
                try:
                    if self._page == PAGE_MASTER:  # (5 Dec) Main FX shown while the knobs stay on the settings: its rack, read only (no listeners, no controller drawing)
                        self._fx_rack, self._fx_macros, self._fx_extra = self._fx_lite_bind()
                    out.update({"mixov": 1, "mxa": 0, "mt": self._tile_names(self._deck_tiles()), "mpg": self._page})
                    if self._page == PAGE_MASTER:
                        out["mfxp"] = self._mfx_page_state()
                        out["mfxv"] = self._mfx_view_state()
                finally:
                    self._page = PAGE_SECTIONS
                    self._fx_rack, self._fx_macros, self._fx_extra = keep_fx
            return out
        finally:
            self._si_memo = None
            TICK_MEMO[0] = None

    def _mixov_pg(self):
        return self.__dict__.get("_mixov_last", PAGE_MIXER)  # (4 Dec) the panel's page: whichever was used last

    def _mixov_page(self, page):
        """(4 Dec) A swipe on the panel: Mixer <-> Main FX (the controller follows when its knobs are on the panel)."""
        if page not in MIXOV_PAGES or page == self._mixov_pg():
            return
        self._mixov_last = page
        if self.__dict__.get("_mixov_from") is not None and self._page in MIXOV_PAGES:
            back, keep = self._mixov_from, self._sb_keep
            self._switch_page(page)
            self._mixov_from, self._mixov_on, self._sb_keep = back, True, keep

    def _mixov_set(self, on):
        """(4 Dec) Sections page: the controller goes to the Mixer (shown over the navigator) and back."""
        if on and self._page == PAGE_SECTIONS and self.__dict__.get("_mixov_on"):  # the knobs to the Mixer (the settings stay open, kept aside)
            keep = self._sb
            self._switch_page(self._mixov_pg())
            self._mixov_from, self._mixov_on, self._sb_keep = PAGE_SECTIONS, True, keep
            self.show_message(MSG_PREFIX + "Mixer - tap the settings to go back to them")
        elif not on and self.__dict__.get("_mixov_from") is not None and self._page in MIXOV_PAGES:  # the knobs back to the settings
            back, keep = self._mixov_from, self._sb_keep
            self._switch_page(back)
            self._sb, self._mixov_on = keep, keep is not None
            self._sb_labels_sent = None
            self._sb_refresh()

    def _deck_state_body(self):
        song = self.song()
        out = self._phone_session(False)
        tracks = list(song.visible_tracks)
        try:
            selected = tracks.index(song.view.selected_track)
        except Exception:
            selected = -1
        bank = None
        out["hms"] = self._setup["hold"]  # the long-push time: the tablet's save sweep takes this long
        if self._shift_held:
            out["shift"] = self._shift_info()
        if self._page == PAGE_DEVICE and selected >= 0:  # Device: the neighbours slide in too (roughly, until Live answers)
            out["fxn"] = [self._dev_lite(tracks[selected - 1]) if selected > 0 else None,
                          self._dev_lite(tracks[selected + 1]) if selected + 1 < len(tracks) else None]
        if self._page == PAGE_FX and selected >= 0:  # the tablet slides the neighbours in: their tiles, lightly
            out["fxn"] = [self._fx_lite(tracks[selected - 1]) if selected > 0 else None,
                          self._fx_lite(tracks[selected + 1]) if selected + 1 < len(tracks) else None]
        if self._page == PAGE_DEVICE:
            bank = [self._bank, self._bank_count()]
            try:
                out["device"] = self._device.name if self._device is not None else ""
            except Exception:
                pass
            try:  # the tablet's device bar: the track's devices, racks with their contents
                devices = self._device_list()
                top = self._track_devices(song.view.selected_track)
                out["devs"] = [[d.name, 0 if d in top else 1, 1 if getattr(d, "is_active", True) else 0,
                                1 if getattr(d, "can_have_chains", False) else 0] for d in devices]
                out["dsel"] = devices.index(self._device) if self._device in devices else -1
            except Exception:
                pass
        elif self._page == PAGE_STRIPS:
            self._clamp_strip()
            bank = [self._strip_view + 1, self._strip_views() + 1]  # (+1: the group row is the tablet's row 0)
        elif self._page == PAGE_TRACK_CLIPS:
            try:
                bank = [self._tc_offset, max(1, self._tc_rows() - self._tc_n() // TC_COLS + 1),
                        self._tc_h()]  # clip rows (one per step); (13 Dec) [2]: the square's height, clipped to the song
            except Exception:
                bank = None
        out.update({"pages": PAGE_NAMES, "frame": self._deck_frame(), "sel": selected, "bank": bank,
                    "scn": [self._scene_offset, self._spp()],
                    "bar": int(getattr(song, "signature_numerator", 4) or 4), "tiles": self._tile_names(self._deck_tiles())})
        if self._page == PAGE_STRIPS:
            out["sl"] = self._strip_list()
        if self._page == PAGE_MIXER and self.__dict__.get("_mix_kp") is not None:
            try:
                mxs = self._mix_song_state()  # (13 Dec, SeihQN) Mixer per song: the song bar, the neighbours for the slide
            except Exception as error:
                mxs = None
                self.log_message(LOG_PREFIX + "mixer song state: %r" % (error,))
            if mxs is not None:
                out["mxs"] = mxs
        if self._page == PAGE_FILM:
            out["film"] = self._film_nav()  # (7 Dec) the navigator: the film's picture and its sections
        mo = self._mo_state_out()
        if mo:
            out["mo"] = mo  # (6 Dec) motion: REC armed / recording, loops playing
        if self._page == PAGE_MASTER:
            out["mfxp"] = self._mfx_page_state()
            out["mfxv"] = self._mfx_view_state()
        if MAIN_ROW and self._page in self._mrow_pages():
            out["mrow"] = [self._mrow_set(), len(MROW_SETS), 1 if self._mrow_on() else 0, 1 if self._mrow_shown() else 0]  # (11 Dec) the Main row: set, sets, on the knobs now, pulled in
        if self._sb is not None and self._page in SB_PAGES:
            sb = self._sb_state()
            if sb is not None:
                out["sb"] = sb
        elif self.__dict__.get("_sb_nav") is not None and self._page in SB_PAGES:  # (5 Dec) the knobs on the page, the settings still shown
            self._sb = self._sb_nav
            try:
                sb = self._sb_state()
            finally:
                self._sb = None
            if sb is not None:
                out["sb"], out["sbnav"] = sb, 1
        return out

    def _deck_move(self, track, row):
        """Move the frame (any page): first track / top row; the current page follows."""
        tracks = list(self.song().visible_tracks)
        if tracks:
            self._clip_track_offset = max(0, min(len(tracks) - 1, track))
        self._clip_scene_offset = max(0, row)
        if self._page in CLIP_PAGES:  # (12 Dec) songs: if the track and the row are in different songs, the row's song wins
            scene = row
            if self._page == PAGE_SECTIONS:
                sections = self._sections()
                scene = sections[max(0, min(row, len(sections) - 1))].first if sections else 0
            self._clip_track_offset = self._song_row_track(self._clip_track_offset, scene, CLIP_TRACKS)
        self._clamp_clip_offsets()
        if self._page == PAGE_MIXER and self._songs():  # (13 Dec, SeihQN) Mixer per song: a tap into another song = that song
            k = self._song_at_scene(max(0, row))
            if k is not None:
                x = self._songs()[k]
                self._clip_track_offset = self._song_row_track(self._clip_track_offset, max(0, row), CLIP_TRACKS)
                if self._song_at_scene(self._clip_scene_offset) != k:
                    self._clip_scene_offset = x["s0"]  # (a clamp at the set's end put the frame in the song before)
        if self._page not in POS_PAGES:  # (13 Dec) the frame moved from another page's map: the square's place too
            self._pos = [self._clip_windows[PAGE_CLIPS][1], self._clip_windows[PAGE_CLIPS][0]]
        if self._page in CLIP_PAGES:
            self._refresh_clips()
        elif self._page == PAGE_MIXER and MIXER_FOLLOWS_FRAME:
            self._refresh_mixer()
        else:
            self._update_session_box()  # Strips keeps its own tracks (_deck_strip_move)

    def _deck_strip_move(self, track):
        """Strips (and the Clips page): move its 4 tracks only; the clip frame stays where it is."""
        if self._page == PAGE_TRACK_CLIPS:
            self._tc_goto(t0=max(0, int(track)))
            return
        before = self._strip_offset
        self._strip_offset = max(-1, int(track))  # -1: the group column
        self._clamp_strip()
        if self._page == PAGE_STRIPS and self._strip_offset != before:
            self._strip_rebuild()

    def _deck_select(self, index):
        """Select track `index` (Live follows; Track FX / Device / Analog follow Live).
        The clip frame stays where it is: it moves only on Clips or from the navigator."""
        tracks = list(self.song().visible_tracks)
        if not 0 <= index < len(tracks):
            return
        if self.song().view.selected_track != tracks[index]:
            self.song().view.selected_track = tracks[index]

    def _deck_device(self, index):
        """Track FX tile tapped (or a Device page selector): that device on the controller, Device page."""
        try:
            if self._page == PAGE_DEVICE:
                device = self._device_list()[index]
            else:
                device = self._track_devices(self.song().view.selected_track)[index]
        except Exception:
            return
        try:
            self.song().view.select_device(device)
        except Exception:
            pass
        self._set_device(device)
        self._switch_page(PAGE_DEVICE)

    def _deck_bank(self, step):
        if self._page == PAGE_DEVICE:
            self._change_bank(step)
        elif self._page == PAGE_TRACK_CLIPS:
            self._tc_page(step)
        elif self._page == PAGE_STRIPS:
            before = (self._strip_offset, self._strip_view)
            self._strip_view += step
            if self._clamp_strip() != before:
                self._strip_rebuild()

    def _deck_settings(self):
        items = [[it[0], it[2], it[3], it[4], it[5], it[7]] for it in SETUP_ITEMS]
        answer, when = self._setup_answer
        out = {"items": items, "values": self._setup, "saved": self._setup_saved,
               "lid": self.__dict__.get("_lid_mode", LID_DEFAULT), "lid_state": self.__dict__.get("_lid_state", "?"),
               "answer": answer if time.time() - when < 8 else "", "ctl": self._ctl.tablet_info()}
        out.update(self._ctl.settings_state())  # the controller's own: firmware, orientation, beat lead, sliding (E16)
        return out

    def _deck_set(self, key, value):
        if self._ctl.set_setting(key, value):
            return  # the controller's own (E16: turned, beat lead, sliding)
        if key == "lid":
            self._lid_set(str(value))  # (8 Dec) lid closed: keep playing
            return
        for index, item in enumerate(SETUP_ITEMS):
            if item[0] == key:
                step = item[5] or 1
                value = int(round(float(value) / step) * step)
                self._setup_set(index, max(item[3], min(item[4], value)))
                return

    def _tablet_page_version(self):
        """(1 Dec) tablet.html's version (time + size), looked at most once a second: the tablet
        reloads itself when it changes, so a new page shows up without touching the tablet."""
        now = time.time()
        cached = self.__dict__.get("_tpv")
        if cached and now - cached[1] < 1.0:
            return cached[0]
        try:
            st = os.stat(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tablet.html"))
            value = (int(st.st_mtime) * 1000003 + st.st_size) & 0x7FFFFFFF
        except OSError:
            value = cached[0] if cached else 0
        self._tpv = (value, now)
        return value

    def _phone_stop(self):
        for client in self._phone_clients:
            try:
                client[0].close()
            except Exception:
                pass
        self._phone_clients = []
        for ws in list(self.__dict__.get("_ws_clients", [])):
            self._ws_drop(ws)
        if self._phone_server is not None:
            try:
                self._phone_server.close()
            except Exception:
                pass
            self._phone_server = None

    def _phone_poll(self):
        """Accept and answer phone requests without ever waiting (called every tick)."""
        if self._phone_server is None:
            return
        now = time.time()
        if now - self.__dict__.get("_phone_addr_at", 0.0) >= 5.0:  # the Mac changed network: a new address, shown at once
            self._phone_addr_at = now
            main = self._phone_lan_address()  # cheap (no packet is sent)
            if main != self.__dict__.get("_phone_main"):  # the list of all addresses (ifconfig: ~60 ms) only when the network changed
                self._phone_main = main
                self._phone_all = self._phone_all_addresses()
            addresses = list(self.__dict__.get("_phone_all", []))
            if main not in addresses:
                addresses.insert(0, main)
            else:
                addresses.remove(main)
                addresses.insert(0, main)
            url = "http://%s:%d/%s" % (main, PHONE_PORT, self._phone_code)
            if url != self._phone_url or addresses != self.__dict__.get("_phone_addrs"):
                self._phone_url = url
                self._phone_addrs = addresses
                others = ", ".join(addresses[1:])
                self.log_message(LOG_PREFIX + "phone page at %s%s" % (url, (" (also on %s)" % others) if others else ""))
                self._phone_show_link()
        if now < self._phone_link_until and now - self._phone_link_shown >= 1.0:
            self._phone_link_shown = now
            others = ", ".join(self.__dict__.get("_phone_addrs", [])[1:])
            self.show_message(MSG_PREFIX + "tablet page: %s%s" % (self._phone_url, ("   (also on %s)" % others) if others else ""))
        try:
            while len(self._phone_clients) < PHONE_MAX_CLIENTS:
                conn, _ = self._phone_server.accept()
                conn.setblocking(False)
                self._phone_clients.append([conn, b"", time.time(), None])  # socket, request, since, answer to send
        except (BlockingIOError, InterruptedError):
            pass
        except Exception as error:
            self.log_message(LOG_PREFIX + "phone accept: %r" % (error,))
        now = time.time()
        for client in list(self._phone_clients):
            conn = client[0]
            done = False
            if client[3] is None:
                try:
                    chunk = conn.recv(4096)
                    if not chunk:
                        done = True
                    client[1] += chunk
                except (BlockingIOError, InterruptedError):
                    pass
                except Exception:
                    done = True
                if b"\r\n\r\n" in client[1] and not done and self._ws_try_upgrade(conn, client[1]):
                    self._phone_clients.remove(client)  # now a WebSocket: served by _ws_service
                    continue
                if b"\r\n\r\n" in client[1] and not done:
                    self._phone_out = b""
                    try:
                        self._phone_answer(conn, client[1])
                    except Exception as error:
                        self.log_message(LOG_PREFIX + "phone answer: %r" % (error,))
                    client[3] = self._phone_out
            if client[3] is not None and not done:
                # send what the socket takes now; the rest on the next ticks (Live never waits)
                try:
                    sent = conn.send(client[3][:65536]) if client[3] else 0
                    client[3] = client[3][sent:]
                except (BlockingIOError, InterruptedError):
                    pass
                except Exception:
                    done = True
                if not client[3]:
                    done = True
            if done or now - client[2] > (5.0 if client[1] else PHONE_IDLE_S) or len(client[1]) > 8192:  # (8 Dec) idle ones go sooner
                try:
                    conn.close()
                except Exception:
                    pass
                self._phone_clients.remove(client)
        self._ws_service(now)
        self._city_service(now)

    # ------------------------------------------------------------------ WebSocket: Live pushes changes to the tablet
    def _ws_try_upgrade(self, conn, request):
        head = request.split(b"\r\n\r\n", 1)[0].decode("latin-1")
        lines = head.split("\r\n")
        parts = lines[0].split(" ")
        path = parts[1].split("?")[0].rstrip("/") if len(parts) >= 2 else ""
        city = CITY_ENABLED and FILM_PAGE and path == "/%s/city" % self._phone_code
        if not city and path != "/%s/ws" % self._phone_code:
            return False
        headers = {}
        for line in lines[1:]:
            k, _, v = line.partition(":")
            headers[k.strip().lower()] = v.strip()
        key = headers.get("sec-websocket-key")
        if "websocket" not in headers.get("upgrade", "").lower() or not key:
            return False
        accept = base64.b64encode(hashlib.sha1((key + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11").encode()).digest()).decode()
        reply = ("HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                 "Sec-WebSocket-Accept: %s\r\n\r\n" % accept).encode()
        if city:  # (5 Dec) the city view: its own list, never counted against the tablets
            now = time.time()
            # (8 Dec) more city tabs than CITY_MAX_CLIENTS used to throw each other out every second, each one
            # reconnecting at once (60-130 connects a minute, the tablet slowed down). Now a full list stays: only a
            # tab that went quiet (it sends its film status twice a second) makes room; the extra tab is refused.
            for old in list(self._city_clients):
                if len(self._city_clients) >= CITY_MAX_CLIENTS and now - old.get("seen", now) > CITY_QUIET_S:
                    self._ws_drop(old)
            if len(self._city_clients) >= CITY_MAX_CLIENTS:
                self._city_knocks = self.__dict__.get("_city_knocks", 0) + 1
                if now - self.__dict__.get("_city_knock_said", 0.0) > 60.0:
                    self._city_knock_said = now
                    self.log_message(LOG_PREFIX + "city view: one tab too many (%d open already) - refused; close the extra city tab(s)"
                                     % len(self._city_clients))
                try:
                    conn.sendall(b"HTTP/1.1 503 Service Unavailable\r\nContent-Length: 0\r\nConnection: close\r\n\r\n")
                except Exception:
                    pass
                try:
                    conn.close()
                except Exception:
                    pass
                return True
            self._city_clients.append({"conn": conn, "out": reply, "in": b"", "seen": now})
            self.log_message(LOG_PREFIX + "city view connected (%d open)" % len(self._city_clients))
            return True
        while len(self._ws_clients) >= WS_MAX_CLIENTS:
            self._ws_drop(self._ws_clients[0])  # an old tab that was never closed
        self._ws_clients.append({"conn": conn, "out": reply, "in": b"", "v": None, "beat_at": 0.0})
        self.log_message(LOG_PREFIX + "tablet connected (live updates)")
        return True

    def _ws_drop(self, ws):
        try:
            ws["conn"].close()
        except Exception:
            pass
        if ws in self._ws_clients:
            self._ws_clients.remove(ws)
        if ws in self.__dict__.get("_city_clients", ()):
            self._city_clients.remove(ws)

    @staticmethod
    def _ws_frame(payload, opcode=1):
        n = len(payload)
        if n < 126:
            head = struct.pack("!BB", 0x80 | opcode, n)
        elif n < 65536:
            head = struct.pack("!BBH", 0x80 | opcode, 126, n)
        else:
            head = struct.pack("!BBQ", 0x80 | opcode, 127, n)
        return head + payload

    def _ws_read(self, ws):
        """What the tablet sent: only close and ping matter (actions still go over plain requests).
        (7 Dec) The city view sends its film status and small pictures: read what is there (up to 256 KB a tick)."""
        city = ws in self.__dict__.get("_city_clients", ())
        try:
            for _ in range(64 if city else 1):
                chunk = ws["conn"].recv(4096)
                if not chunk:
                    return False
                ws["in"] += chunk
                ws["seen"] = time.time()
                if not city:
                    break
        except (BlockingIOError, InterruptedError):
            if not ws["in"]:
                return True
        except Exception:
            return False
        data = ws["in"]
        while len(data) >= 2:
            opcode, n, at = data[0] & 0x0F, data[1] & 0x7F, 2
            if n == 126:
                if len(data) < 4:
                    break
                n, at = struct.unpack("!H", data[2:4])[0], 4
            elif n == 127:
                if len(data) < 10:
                    break
                n, at = struct.unpack("!Q", data[2:10])[0], 10
            masked = data[1] & 0x80
            end = at + (4 if masked else 0) + n
            if len(data) < end:
                break
            if masked:
                mask = data[at:at + 4]
                raw = data[at + 4:end]  # (8 Dec) unmasked in one go (byte by byte in Python cost ms per city picture)
                body = (int.from_bytes(raw, "big") ^ int.from_bytes((mask * (n // 4 + 1))[:n], "big")).to_bytes(n, "big") if n else b""
            else:
                body = data[at:end]
            data = data[end:]
            if opcode == 8:
                return False
            if opcode == 9:
                ws["out"] += self._ws_frame(body, 10)
            if opcode == 1 and ws in self.__dict__.get("_city_clients", ()):  # (7 Dec) the city view: what the film is doing
                try:
                    got = json.loads(body.decode("utf-8"))
                    if isinstance(got, dict) and isinstance(got.get("fs"), dict):
                        changed = got["fs"] != self.__dict__.get("_film_status")
                        self._film_status = got["fs"]
                        self._film_status_at = time.time()
                        if changed and self._page == PAGE_FILM:
                            self._film_redraw()
                    if isinstance(got, dict) and isinstance(got.get("pv"), str):  # its picture, for the tablet's navigator
                        self._film_pv = base64.b64decode(got["pv"])
                        self._film_pv_n = self.__dict__.get("_film_pv_n", 0) + 1
                except Exception:
                    pass
        ws["in"] = data
        return len(data) < (262144 if city else 65536)

    def _deck_prof_log(self, prof, took):
        """(8 Dec) The top costs of one slow tablet build (measuring where the time goes in real Live)."""
        try:
            import pstats, io
            out = io.StringIO()
            st = pstats.Stats(prof, stream=out)
            rows = sorted(st.stats.items(), key=lambda kv: kv[1][2], reverse=True)[:10]  # by own time
            parts = ", ".join("%s %.1f/%d" % (fn[2], v[2] * 1000.0, v[1]) for fn, v in rows)
            self.log_message(LOG_PREFIX + "tablet build %.0f ms (profiled, page %s) - own ms / calls: %s" % (took, PAGE_NAMES[self._page], parts))
        except Exception as error:
            self.log_message(LOG_PREFIX + "tablet profile: %r" % (error,))

    def _ws_service(self, now):
        """Every tick: read, push Live's state when it changed (and the beat while playing), send."""
        if not self._ws_clients:
            return
        for ws in list(self._ws_clients):
            if not self._ws_read(ws):
                self._ws_drop(ws)
        if self._ws_clients and now - self._ws_state_at >= self.__dict__.get("_ws_state_gap", WS_STATE_S):
            self._ws_state_at = now
            prof = None
            if PROFILE_DECK_S and now - self.__dict__.get("_deck_prof_at", 0.0) >= PROFILE_DECK_S:
                self._deck_prof_at = now
                try:
                    import cProfile
                    prof = cProfile.Profile()
                except Exception:
                    prof = None
            t0 = time.time()
            try:
                with self.component_guard():
                    if prof is not None:
                        prof.enable()
                    try:
                        body = self._deck_state()
                    finally:
                        if prof is not None:
                            prof.disable()
            except Exception as error:
                body = None
                self.log_message(LOG_PREFIX + "live update: %r" % (error,))
            took = (time.time() - t0) * 1000.0
            self._ws_state_gap = WS_STATE_S if took < WS_STATE_SLOW_MS else min(WS_STATE_MAX_S, took * 1.5 / 1000.0)
            if prof is not None and took >= 20.0:
                self._deck_prof_log(prof, took)
            if isinstance(body, dict):
                beat = body.pop("beat", None)
                text = json.dumps(body)
                version = zlib.crc32(text.encode()) & 0xFFFFFFFF
                playing = bool(body.get("playing"))
                for ws in self._ws_clients:
                    if ws["out"]:
                        continue  # still sending the last one: the newest state goes next time
                    if version != ws["v"]:
                        ws["v"] = version
                        ws["beat_at"] = now
                        ws["out"] = self._ws_frame((text[:-1] + ', "v": %d, "beat": %s, "pv": %d}' % (version, json.dumps(beat), self._tablet_page_version())).encode())
                    elif (playing and now - ws["beat_at"] >= WS_BEAT_S) or now - ws["beat_at"] >= 1.0:  # (a heartbeat when stopped)
                        ws["beat_at"] = now
                        ws["out"] = self._ws_frame(('{"beat": %s, "pv": %d}' % (json.dumps(beat), self._tablet_page_version())).encode())
        for ws in list(self._ws_clients):
            if not ws["out"]:
                continue
            try:
                sent = ws["conn"].send(ws["out"][:65536])
                ws["out"] = ws["out"][sent:]
            except (BlockingIOError, InterruptedError):
                pass
            except Exception:
                self._ws_drop(ws)

    # ------------------------------------------------------------------ (6 Dec) motion loops
    # Shift double tap arms a take: it starts on the next bar, every knob turned is recorded, it ends on the bar line after
    # the knobs rest (1 / 2 / 4 / 8 bars) and each knob then loops its move. Any touch ends a knob's loop (turn = take over,
    # push = start / white, double push = saved / amber); Reset all stops them all. Loops keep running across pages.
    def _mo(self):
        return self.__dict__.setdefault("_mo_state", {"rec": None, "loops": {}, "exp": {}})

    def _mo_key(self, index, page=None):
        page = self._page if page is None else page
        view = int(self.__dict__.get("_mfx_view", 0) or 0) if page == PAGE_MASTER else 0
        return (page, view, index)

    def _mo_accessor(self, index):
        """(get, set) for what knob `index` turns now, or None (nothing to record)."""
        if self._page == PAGE_MASTER and index == FX_VOLUME_KNOB:  # (11 Dec) Main Volume, turned by the script
            try:
                vol = self.song().master_track.mixer_device.volume
            except Exception:
                return None
            return ((lambda: float(vol.value)), (lambda v: setattr(vol, "value", max(vol.min, min(vol.max, v)))))
        if self._is_frz(index):  # (Main FX's Freeze view, or the Main row's Shape set)
            return (self._frz_amount, self._frz_set)
        if self._page == PAGE_MASTER and index in (MFX_SPEED, MFX_PITCH):
            return ((lambda: self._mfx_value(index) or 0.0), (lambda v: self._mfx_set(index, v)))
        param = self._knob_param(index)
        if param is None:
            return None

        def put(v, p=param):
            p.value = max(p.min, min(p.max, v))
        return ((lambda p=param: float(p.value)), put)

    def _mo_shift_tap(self):
        now = time.time()
        last = self.__dict__.get("_mo_tap", 0.0)
        self._mo_tap = now
        if now - last < self._setup["double"] / 1000.0:
            self._mo_tap = 0.0
            self._mo_arm()

    def _mo_arm(self):
        st, song = self._mo(), self.song()
        if st["rec"] is not None:
            self._mo_close(now=True)  # a double tap while armed / recording: the take ends at once
            return
        if not song.is_playing:
            self.show_message(MSG_PREFIX + "motion record works while Live plays")
            return
        bar = float(getattr(song, "signature_numerator", 4) or 4)
        start = (math.floor(float(song.current_song_time) / bar + 1e-6) + 1) * bar
        st["rec"] = {"start": start, "moves": {}, "last": None, "armed_at": float(song.current_song_time)}
        self.show_message(MSG_PREFIX + "REC - turn knobs from the next bar")
        self._mo_timer(True)

    def _mo_touch(self, index):
        """A push / a real turn on a looping knob: its loop ends (the knob stays where it is). True = a loop ended."""
        st = self._mo()
        key = self._mo_key(index)
        if st["loops"].pop(key, None) is not None:
            st["exp"].pop(key, None)
            self.show_message(MSG_PREFIX + "motion loop off")
            return True
        return False

    def _mo_param_moved(self, index, param, value, span):
        st = self._mo()
        if not st["loops"] and st["rec"] is None:
            return
        key = self._mo_key(index)
        exp = st["exp"].get(key)
        if exp is not None and abs(value - exp) <= span * 0.002:
            return  # our own loop setting it
        if getattr(param, "automation_state", 0) == 1:
            return
        for glide in ([self._glide] if self.__dict__.get("_glide") else []) + list(self.__dict__.get("_extra_glides") or []):
            try:
                if any(move[0] == param for move in glide["moves"]):
                    return  # the script's own glide (a reset, FX drift): not a turn
            except Exception:
                pass
        self._mo_note(index)

    def _mo_note(self, index):
        """A real turn on knob `index` (this page): ends its loop; recorded when a take runs."""
        st = self._mo()
        self._mo_touch(index)
        rec = st["rec"]
        if rec is None:
            return
        song = self.song()
        t = float(song.current_song_time)
        if t < rec["start"]:
            return  # before the take starts: just a turn
        key = self._mo_key(index)
        move = rec["moves"].get(key)
        if move is None:
            acc = self._mo_accessor(index)
            if acc is None:
                return
            move = rec["moves"][key] = {"acc": acc, "pts": []}
        try:
            move["pts"].append((t - rec["start"], float(move["acc"][0]())))
        except Exception:
            return
        rec["last"] = t

    def _mo_close(self, now=False):
        st, song = self._mo(), self.song()
        rec, st["rec"] = st["rec"], None
        if not rec or not rec["moves"]:
            self.show_message(MSG_PREFIX + "REC cancelled (nothing turned)")
            return
        bar = float(getattr(song, "signature_numerator", 4) or 4)
        used = (float(song.current_song_time) if now else rec["last"]) - rec["start"]
        bars = next((b for b in MO_BARS if b * bar >= used - 1e-6), MO_BARS[-1])
        length = bars * bar
        made = 0
        for key, move in rec["moves"].items():
            pts = sorted(p_ for p_ in move["pts"] if p_[0] < length)
            if not pts:
                continue
            st["loops"][key] = {"origin": rec["start"], "len": length, "pts": pts, "acc": move["acc"]}
            made += 1
        self.show_message(MSG_PREFIX + "%d motion loop%s, %d bar%s" % (made, "" if made == 1 else "s", bars, "" if bars == 1 else "s"))
        self._mo_timer(bool(st["loops"]))

    @staticmethod
    def _mo_value(pts, phase):
        """The recorded value at `phase` (beats into the loop): linear between points, held before the first / after the last."""
        if phase <= pts[0][0]:
            return pts[0][1]
        for a, b in zip(pts, pts[1:]):
            if phase <= b[0]:
                span = b[0] - a[0]
                return a[1] if span <= 0 else a[1] + (b[1] - a[1]) * (phase - a[0]) / span
        return pts[-1][1]

    def _mo_tick(self):
        st, song = self._mo(), self.song()
        if not song.is_playing:
            return
        t = float(song.current_song_time)
        rec = st["rec"]
        if rec is not None:
            bar = float(getattr(song, "signature_numerator", 4) or 4)
            if rec["last"] is not None and t - rec["last"] >= MO_IDLE_BEATS:
                self._mo_close()
            elif rec["last"] is None and t > rec["start"] + 8 * bar:
                st["rec"] = None
                self.show_message(MSG_PREFIX + "REC cancelled (nothing turned in 8 bars)")
        for key, loop in list(st["loops"].items()):
            if t < loop["origin"]:
                continue
            value = self._mo_value(loop["pts"], (t - loop["origin"]) % loop["len"])
            try:
                loop["acc"][1](value)
                st["exp"][key] = float(loop["acc"][0]())
            except Exception:
                st["loops"].pop(key, None)  # its device is gone
        if st["rec"] is None and not st["loops"]:
            self._mo_timer(False)

    def _mo_timer(self, on):
        timer = self.__dict__.get("_mo_t")
        if on and timer is None:
            def run():
                with self.component_guard():
                    try:
                        self._mo_tick()
                    except Exception as error:
                        if not self.__dict__.get("_mo_err"):
                            self._mo_err = True
                            self.log_message(LOG_PREFIX + "motion: %r" % (error,))
            try:
                timer = Live.Base.Timer(callback=run, interval=int(MO_STEP_S * 1000), repeat=True)
                timer.start()
                self._mo_t = timer
            except Exception as error:
                self.log_message(LOG_PREFIX + "motion timer: %r" % (error,))
        elif not on and timer is not None:
            try:
                timer.stop()
            except Exception:
                pass
            self._mo_t = None

    def _mo_stop_all(self):
        st = self._mo()
        if st["loops"] or st["rec"] is not None:
            st["loops"], st["exp"], st["rec"] = {}, {}, None
            self._mo_timer(False)

    def _mo_marks(self, tiles):
        st = self._mo()
        if not st["loops"] and st["rec"] is None:
            return
        for index in range(NUM_KNOBS):
            tile = tiles[index]
            if not tile:
                continue
            key = self._mo_key(index)
            loop = st["loops"].get(key)
            if loop is not None:
                tile["mo"] = [round(loop["origin"], 3), loop["len"]]  # the tablet runs the playhead on its own beat
            if st["rec"] is not None and key in st["rec"]["moves"]:
                tile["mor"] = 1

    def _mo_state_out(self):
        st = self._mo()
        rec = st["rec"]
        if rec is None and not st["loops"]:
            return None
        out = {"n": len(st["loops"])}
        if rec is not None:
            out["r"] = 1 if rec["moves"] else 0
            out["a"] = 1
            out["s"] = rec["start"]
        return out

    def _city_service(self, now):
        """(5 Dec) The city view: every CITY_SEND_S a small message with where Live is; send what fits."""
        clients = self.__dict__.get("_city_clients")
        if not clients:
            return
        for ws in list(clients):
            if not self._ws_read(ws):
                self._ws_drop(ws)
        film_ = self.__dict__.get("_film") or {}
        ev_now = (self._city_ev.get("scene"), self._city_ev.get("sn"), self._city_ev.get("reset"), film_.get("n"),
                  time.time() - self.__dict__.get("_film_pv_want", 0.0) < FILM_PV_S)  # (film commands go at once too)
        urgent = bool(self._city_turns or self._city_pushes or self.__dict__.get("_city_cam") or self.__dict__.get("_city_camp")) \
            or ev_now != self.__dict__.get("_city_ev_sent")
        if clients and (now - self._city_at >= CITY_SEND_S or urgent):
            self._city_ev_sent = ev_now
            self._city_at = now
            try:
                frame = self._ws_frame(json.dumps(self._city_state(), separators=(",", ":")).encode())
            except Exception as error:
                frame = None
                if not self.__dict__.get("_city_err"):
                    self._city_err = True
                    self.log_message(LOG_PREFIX + "city view: %r" % (error,))
            if frame:
                queued = False
                for ws in clients:
                    if not ws["out"]:  # (still sending the last one: the next one is newer anyway)
                        ws["out"] = frame
                        queued = True
                if queued:  # (turns and pushes go once; kept for the next message if nobody took this one)
                    self._city_turns = {}
                    self._city_pushes = {}
                    self._city_cam = {}
                    self._city_camp = {}
        for ws in list(clients):
            if not ws["out"]:
                continue
            try:
                sent = ws["conn"].send(ws["out"][:65536])
                ws["out"] = ws["out"][sent:]
            except (BlockingIOError, InterruptedError):
                pass
            except Exception:
                self._ws_drop(ws)

    def _city_note_turn(self, index, amount):
        if CITY_ENABLED and FILM_PAGE and self.__dict__.get("_city_clients") and amount:
            if self._page == PAGE_FILM and index == FILM_KNOB_FLY and not self._shift_held:
                return  # (8 Dec) the fly speed: sent as a setting, not as a knob drift
            if self._page == PAGE_FILM and index in FILM_CAM and not self._shift_held:  # (8 Dec) the camera knobs
                cam = self.__dict__.setdefault("_city_cam", {})
                cam[FILM_CAM[index]] = cam.get(FILM_CAM[index], 0.0) + amount
                return
            self._city_turns[index] = self._city_turns.get(index, 0.0) + amount

    def _city_note_push(self, index):
        if CITY_ENABLED and FILM_PAGE and self.__dict__.get("_city_clients"):
            if self._page == PAGE_FILM and index == FILM_KNOB_FLY and not self._shift_held:
                return
            if self._page == PAGE_FILM and index in FILM_CAM and not self._shift_held:  # (8 Dec) push: that move glides back
                camp = self.__dict__.setdefault("_city_camp", {})
                camp[FILM_CAM[index]] = camp.get(FILM_CAM[index], 0) + 1
                return
            self._city_pushes[index] = self._city_pushes.get(index, 0) + 1

    def _city_bind(self, index, param):
        """Listen to the parameter knob `index` drives, so its turns reach the city view."""
        if not (CITY_ENABLED and FILM_PAGE) or "_city_bound" not in self.__dict__:
            return
        old = self._city_bound.get(index)
        if old is not None and old[0] is param:
            return
        self._city_unbind(index)
        if param is None:
            return
        def changed(index=index):
            self._city_param_moved(index)
        try:
            param.add_value_listener(changed)
            self._city_bound[index] = [param, changed, float(param.value)]
        except Exception:
            pass

    def _city_unbind(self, index):
        old = self._city_bound.pop(index, None)
        if old is not None:
            try:
                if old[0].value_has_listener(old[1]):
                    old[0].remove_value_listener(old[1])
            except Exception:
                pass

    def _city_param_moved(self, index):
        entry = self._city_bound.get(index)
        if entry is None:
            return
        param = entry[0]
        try:
            value = float(param.value)
            span = float(param.max - param.min) or 1.0
        except Exception:
            return
        delta = (value - entry[2]) / span
        entry[2] = value
        if delta:
            self._mo_param_moved(index, param, value, span)  # (6 Dec) motion loops: a real turn records / takes over
        if not self.__dict__.get("_city_clients") or not delta or abs(delta) > CITY_JUMP:
            return  # nobody listening, or a jump (a variation, a reset, Jump timing): not a turn
        if getattr(param, "automation_state", 0) == 1:
            return  # automation playing back
        glides = ([self._glide] if self.__dict__.get("_glide") else []) + list(self.__dict__.get("_extra_glides") or [])
        for glide in glides:
            try:
                if any(move[0] is param for move in glide["moves"]):
                    return  # the script's own glide
            except Exception:
                pass
        self._city_note_turn(index, delta)

    # ------------------------------------------------------------------ (7 Dec) FILM page: the city film on the controller
    # 1 Film: push = play (from the picked section), push + turn = pick a section (only picks); the ring = where the film is
    # 2 Pause / go on   3 Stop   4 Speed: turn = 1/4..4x (smooth, log scale; 14 Dec), push = 1x (white), quick second push = saved (amber),
    # long push = save   5 Follow Live: on / off (the film starts with Live's play, pauses on its stop)

    def _film_d(self):
        d = self.__dict__.get("_filmd")
        if d is None:
            d = {"pick": 0, "speed": 1.0, "saved": None, "rq": 0.0, "look": 0, "lsaved": None, "lrq": 0.0, "fly": 1.0}
            try:
                with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), FILM_FILE)) as handle:
                    stored = json.load(handle)
                saved = stored.get("saved")
                if isinstance(saved, (int, float)) and FILM_SPEED_MIN - 1e-9 <= saved <= FILM_SPEED_MAX + 1e-9:
                    d["saved"] = self._film_speed_of(self._film_speed_k(saved))  # (14 Dec) any speed in range
                if stored.get("lsaved") in range(len(FILM_LOOKS)):
                    d["lsaved"] = stored["lsaved"]
            except Exception:
                pass
            self._filmd = d
        return d

    def _film_fs(self):
        """What the city view says the film is doing (None: no city view, or it went quiet)."""
        status = self.__dict__.get("_film_status")
        if not isinstance(status, dict) or time.time() - self.__dict__.get("_film_status_at", 0.0) > 3.0:
            return None
        return status

    def _film_on(self):
        status = self._film_fs()
        return bool(status and status.get("on"))

    def _film_names(self):
        names = (self._film_fs() or {}).get("names")
        return [str(n) for n in names] if isinstance(names, list) and names else list(FILM_PARTS)

    def _film_send(self, what, value=0.0):
        film = self.__dict__.setdefault("_film", {"n": 0, "a": "", "v": 0, "follow": False})
        film.update({"n": film["n"] + 1, "a": what, "v": float(value)})

    @staticmethod
    def _film_speed_k(speed):
        """(14 Dec) A film speed as clicks from 1x on the knob's grid (FILM_SPEED_LO..HI)."""
        speed = max(1e-6, float(speed))
        return max(FILM_SPEED_LO, min(FILM_SPEED_HI, int(round(math.log(speed, 2) * FILM_SPEED_PER_OCT))))

    @staticmethod
    def _film_speed_of(k):
        """(14 Dec) The film speed k clicks from 1x; 1/4, 1/2, 1, 2, 4x come out exact."""
        k = max(FILM_SPEED_LO, min(FILM_SPEED_HI, int(k)))
        return round(2.0 ** (k / float(FILM_SPEED_PER_OCT)), 6)

    def _film_speed_pos(self, speed):
        """(14 Dec) Where a film speed sits on the smooth ring (0-1, log scale: 0.1x = 0, 1x = 0.62, 4x = 1)."""
        return (self._film_speed_k(speed) - FILM_SPEED_LO) / float(FILM_SPEED_HI - FILM_SPEED_LO)

    @staticmethod
    def _film_speed_text(speed):
        speed = round(float(speed), 2)
        return {0.25: "\u00bc\u00d7", 0.5: "\u00bd\u00d7"}.get(speed, "%g\u00d7" % speed)

    def _film_redraw(self):
        if self._page == PAGE_FILM:
            self._draw_all()
            self._draw_labels()

    def _film_turn(self, index, value):
        n = value if value < 64 else value - 128
        if not n:
            return
        d = self._film_d()
        if index in (FILM_KNOB_FILM, FILM_KNOB_LOOK, FILM_KNOB_FLY):  # (14 Dec: Speed is smooth now, no clicks per step)
            # (8 Dec, SeihQN: too sensitive) the stepped knobs: a few clicks per step, as when scrolling
            if self._held[index]:
                self._turned_held[index] = True
            acc = d.setdefault("acc", {})
            step = 1 if n > 0 else -1
            a = acc.get(index, 0)
            a = (a if a * step > 0 else 0) + step
            if abs(a) < self._scroll_steps():
                acc[index] = a
                return
            acc[index] = 0
            n = step
        if index == FILM_KNOB_FILM:  # (8 Dec, SeihQN) turn = pick a section; the next push starts the film there
            if self._held[index]:
                self._turned_held[index] = True  # push + turn: picks too, no play on release
            d["pick"] = max(0, min(len(self._film_names()) - 1, d["pick"] + (1 if n > 0 else -1)))
            d["picked"] = True
            self.show_message(MSG_PREFIX + "film - next push plays from: %s" % self._film_names()[d["pick"]])
        elif index == FILM_KNOB_SPEED:
            if self._held[index]:
                self._turned_held[index] = True
            # (14 Dec, SeihQN) continuous: every click = 1/16 octave (faster turns: bigger steps), no clicks per step
            speed = self._film_speed_of(self._film_speed_k(d["speed"]) + n)
            if speed == d["speed"]:
                return
            d["speed"] = speed
            self._film_send("speed", d["speed"])
            self.show_message(MSG_PREFIX + "film speed %s" % self._film_speed_text(d["speed"]))
        elif index == FILM_KNOB_FLY:  # (8 Dec) the camera's flying speed
            i = min(range(len(FILM_FLY_SPEEDS)), key=lambda k: abs(FILM_FLY_SPEEDS[k] - d.get("fly", 1.0)))
            i = max(0, min(len(FILM_FLY_SPEEDS) - 1, i + (1 if n > 0 else -1)))
            if FILM_FLY_SPEEDS[i] == d.get("fly", 1.0):
                return
            d["fly"] = FILM_FLY_SPEEDS[i]
            self.show_message(MSG_PREFIX + "camera flies %s" % self._film_speed_text(d["fly"]))
        elif index == FILM_KNOB_LOOK:
            if self._held[index]:
                self._turned_held[index] = True
            look = max(0, min(len(FILM_LOOKS) - 1, d["look"] + (1 if n > 0 else -1)))
            if look == d["look"]:
                return
            d["look"] = look
            self._film_send("look", look)
            self.show_message(MSG_PREFIX + "film look %s" % FILM_LOOKS[look])
        else:
            return
        self._film_redraw()

    def _film_pressed(self, index):
        if index in (FILM_KNOB_SPEED, FILM_KNOB_LOOK):  # long push = save the speed / the look
            self._save_armed[index] = True
            token = self._hold_tokens.get(index, 0) + 1
            self._hold_tokens[index] = token
            ticks = max(1, int(round(self._setup["hold"] / 100.0)))
            self.schedule_message(ticks, Notify(self._film_hold_check, index, token))
        self._film_redraw()

    def _film_hold_check(self, index, token):
        if token != self._hold_tokens.get(index) or not self._held[index] or self._combo_used[index] or self._turned_held[index]:
            return
        d = self._film_d()
        if index == FILM_KNOB_LOOK:
            d["lsaved"] = d["look"]
        else:
            d["saved"] = d["speed"]
        try:
            with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), FILM_FILE), "w") as handle:
                json.dump({"saved": d["saved"], "lsaved": d["lsaved"]}, handle)
        except Exception as error:
            self.log_message(LOG_PREFIX + "film setting not saved: %r" % (error,))
        self._combo_used[index] = True
        self._default_saved = (index, self._page, time.time() + 1.5)
        self.show_message(MSG_PREFIX + "film %s saved (%s)" % (("look", FILM_LOOKS[d["look"]]) if index == FILM_KNOB_LOOK else ("speed", self._film_speed_text(d["saved"]))))
        self._film_redraw()

    def _film_push(self, index):
        d, on, status = self._film_d(), self._film_on(), self._film_fs() or {}
        if index == FILM_KNOB_FILM:
            # (8 Dec, SeihQN) one knob: push = play / pause (on from where it stopped); turned first = from the picked
            # section; a double push = stop, back to the start
            now = time.time()
            if now - d.get("fpq", 0.0) < self._setup["double"] / 1000.0:
                d["fpq"], d["pick"], d["picked"] = 0.0, 0, False
                self._film_send("stop")
                self.show_message(MSG_PREFIX + "film stopped, back to the start")
            else:
                d["fpq"] = now
                if d.get("picked") or not on:
                    d["picked"] = False
                    self._film_send("start" if d["pick"] == 0 else "part", d["pick"])
                    self.show_message(MSG_PREFIX + "film from %s" % self._film_names()[d["pick"]])
                else:
                    self._film_send("go" if status.get("pz") else "pause")
        elif index == FILM_KNOB_SPEED:
            now = time.time()
            if now - d["rq"] < self._setup["double"] / 1000.0 and d["saved"] is not None:
                d["speed"], d["rq"] = d["saved"], 0.0  # quick second push: the saved speed (amber)
            else:
                d["speed"], d["rq"] = 1.0, now  # push: back to 1x (white)
            self._film_send("speed", d["speed"])
        elif index == FILM_KNOB_FLY:
            d["fly"] = 1.0
            self.show_message(MSG_PREFIX + "camera flies 1x")
        elif index == FILM_KNOB_LOOK:
            now = time.time()
            if now - d["lrq"] < self._setup["double"] / 1000.0 and d["lsaved"] is not None:
                d["look"], d["lrq"] = d["lsaved"], 0.0  # quick second push: the saved look (amber)
            else:
                d["look"], d["lrq"] = 0, now  # push: back to Normal (white)
            self._film_send("look", d["look"])

    def _film_ring(self, index):
        d, status, on = self._film_d(), self._film_fs() or {}, self._film_on()
        full = 16383
        if index == FILM_KNOB_FILM:
            if self._held[index] and self._turned_held[index]:  # picking: where the picked section starts
                n = len(self._film_names())
                return (index, RING_FILM, max(ONE_LED, full * (d["pick"] + 1) // n), False)
            tot = float(status.get("tot") or 0)
            amount = int(full * max(0.0, min(1.0, float(status.get("t") or 0) / tot))) if on and tot else 0
            return (index, MIX_RGB_PLAYING if on and not status.get("pz") else RING_FILM, max(ONE_LED, amount), False)
        if index == FILM_KNOB_SPEED:
            return (index, RING_FILM, max(ONE_LED, int(round(full * self._film_speed_pos(d["speed"])))), False)  # (14 Dec) smooth
        if index == FILM_KNOB_LOOK:
            return (index, RING_FILM, max(ONE_LED, full * d["look"] // (len(FILM_LOOKS) - 1)), False)
        if index in FILM_CAM:
            return (index, RING_FILM, full // 2, True)  # (8 Dec) a camera knob: centred (it springs back)
        if index == FILM_KNOB_FLY:
            fi = min(range(len(FILM_FLY_SPEEDS)), key=lambda k: abs(FILM_FLY_SPEEDS[k] - d.get("fly", 1.0)))
            return (index, RING_FILM, max(ONE_LED, full * fi // (len(FILM_FLY_SPEEDS) - 1)), False)
        return (index, RGB_DARK, 0, False)

    def _film_title(self):
        status = self._film_fs()
        if status is None:
            return "FILM - city view not open"
        return "FILM" + (" (paused)" if status.get("on") and status.get("pz") else "")

    def _film_labels(self):
        d, status, on = self._film_d(), self._film_fs() or {}, self._film_on()
        labels = [""] * NUM_KNOBS
        labels[FILM_KNOB_FILM] = self._film_names()[d["pick"]]
        labels[FILM_KNOB_SPEED] = "Speed " + self._film_speed_text(d["speed"])
        labels[FILM_KNOB_LOOK] = "Look " + FILM_LOOKS[d["look"]]
        for index, axis in FILM_CAM.items():
            labels[index] = FILM_CAM_LABELS[axis]
        labels[FILM_KNOB_FLY] = "Fly " + self._film_speed_text(d.get("fly", 1.0))
        return labels

    @staticmethod
    def _film_seg_mid(k, n):
        """Where segment k of an n-step ring sits, as a share of the ring (the tablet draws a tick there)."""
        gap = 4.0 if n > 4 else 8.0
        width = (270.0 - gap * (n - 1)) / n
        return (k * (width + gap) + width / 2.0) / 270.0

    def _film_tiles(self):
        d, status, on = self._film_d(), self._film_fs() or {}, self._film_on()
        names, grey = self._film_names(), 0x8A8F98  # neutral grey: colours are for tracks and scenes
        n = len(names)
        tiles = [None] * NUM_KNOBS
        playing = on and not status.get("pz") and not d.get("picked")  # push would pause it (a picked section: push starts there)
        tiles[FILM_KNOB_FILM] = {"kl": "", "kv": "", "kseg": n, "kon": int(status.get("part", -1)) if on else -1,
                                 "p": "fpause" if playing else "launch", "c": grey,
                                 "fpk": d["pick"] + 1, "kp": self._film_seg_mid(d["pick"], n)}
        # (8 Dec) knobs 2 and 3 (Pause, Stop) are gone: knob 1 does both (push / double push)
        # (14 Dec, SeihQN) Speed: a smooth ring (log scale, 1x in the middle): white tick = 1x, amber = the saved speed
        speed = {"kl": "Speed", "kv": self._film_speed_text(d["speed"]), "kf": self._film_speed_pos(d["speed"]), "p": "reset", "c": grey,
                 "ks": self._film_speed_pos(1.0)}
        if d["saved"] is not None and abs(d["saved"] - 1.0) > 1e-6:
            speed["kd"] = self._film_speed_pos(d["saved"])
        self._hold_marks(speed, FILM_KNOB_SPEED)
        tiles[FILM_KNOB_SPEED] = speed
        look = {"kl": "Look", "kv": FILM_LOOKS[d["look"]], "kseg": len(FILM_LOOKS), "kon": d["look"], "p": "reset", "c": grey, "ks": 0.0}
        if d["lsaved"] is not None and d["lsaved"] != 0:
            look["kd"] = d["lsaved"] / float(len(FILM_LOOKS) - 1)
        self._hold_marks(look, FILM_KNOB_LOOK)
        tiles[FILM_KNOB_LOOK] = look
        # (8 Dec, SeihQN) knob 5 (Follow Live) is gone too
        for index, axis in FILM_CAM.items():  # (8 Dec) the camera: turn = move, push = back to the film's camera
            tiles[index] = {"kl": FILM_CAM_LABELS[axis], "kv": "", "kf": 0.5, "ks": 0.5, "p": "reset", "c": grey}
        fi = min(range(len(FILM_FLY_SPEEDS)), key=lambda k: abs(FILM_FLY_SPEEDS[k] - d.get("fly", 1.0)))
        tiles[FILM_KNOB_FLY] = {"kl": "Fly", "kv": self._film_speed_text(d.get("fly", 1.0)), "kseg": len(FILM_FLY_SPEEDS), "kon": fi,
                                "p": "reset", "c": grey, "ks": FILM_FLY_SPEEDS.index(1.0) / float(len(FILM_FLY_SPEEDS) - 1)}
        return tiles

    def _film_nav(self):
        """The tablet's navigator on the FILM page: the sections (playing / picked), the time; the picture comes apart."""
        status = self._film_fs()
        out = {"names": self._film_names(), "pick": self._film_d()["pick"], "city": len(self.__dict__.get("_city_clients") or ())}
        if status is not None:
            out["fs"] = {k: status.get(k) for k in ("on", "pz", "part", "t", "tot", "sp", "pl")}
        return out

    def _city_state(self):
        song = self.song()
        try:
            level = float(song.master_track.output_meter_level)
        except Exception:
            level = 0.0
        ev = self._city_ev
        return {"t": round(float(song.current_song_time), 4), "bpm": round(float(song.tempo), 3),
                "play": 1 if song.is_playing else 0,
                "sig": [int(song.signature_numerator), int(song.signature_denominator)],
                "lvl": round(level, 3), "frz": round(float(self.__dict__.get("_frz_amt", 0.0) or 0.0), 3),
                "scene": ev["scene"], "sn": ev["sn"], "reset": ev["reset"],
                "k": {str(i): round(v, 4) for i, v in self._city_turns.items() if abs(v) >= 1e-4},
                "p": {str(i): n for i, n in self._city_pushes.items()},
                "c": self._city_colours(set(self._city_turns) | set(self._city_pushes)),
                "tc": self._city_track_colours(),
                "cam": {a: round(v, 4) for a, v in (self.__dict__.get("_city_cam") or {}).items() if abs(v) >= 1e-4},
                "camp": dict(self.__dict__.get("_city_camp") or {}),
                "fly": self._film_d().get("fly", 1.0),
                "film": dict(self.__dict__.get("_film") or {"n": 0, "a": "", "v": 0, "follow": False}, lk=self._film_d()["look"],
                             pv=1 if time.time() - self.__dict__.get("_film_pv_want", 0.0) < FILM_PV_S else 0)}

    def _city_track_colours(self):
        """(6 Dec) The colours of the tracks playing a clip (not muted), at most 12; refreshed twice a second."""
        now = time.time()
        if now - self.__dict__.get("_city_tc_at", 0.0) < 0.5:
            return self.__dict__.get("_city_tc", [])
        self._city_tc_at = now
        out = []
        try:
            for track in self.song().visible_tracks:
                if getattr(track, "is_foldable", False) or getattr(track, "mute", False):
                    continue
                if getattr(track, "playing_slot_index", -1) >= 0:
                    c = int(getattr(track, "color", 0) or 0)
                    out.append([(c >> 16) & 0xFF, (c >> 8) & 0xFF, c & 0xFF])
                    if len(out) >= 12:
                        break
        except Exception:
            out = []
        self._city_tc = out
        return out

    def _city_colours(self, knobs):
        """The ring colour (0-255 RGB) of each knob just turned or pushed, as the controller shows it."""
        out = {}
        rings = self.__dict__.get("_phone_state", {}).get("rings", {})
        for index in knobs:
            try:
                ring = rings[index] if isinstance(rings, dict) else rings[index]
                rgb = [min(255, int(c) * 2) for c in ring[0]]
            except Exception:
                continue
            if any(rgb):
                out[str(index)] = rgb
        return out

    def _phone_reply(self, conn, status, kind, body, extra=""):
        head = ("HTTP/1.1 %s\r\nContent-Type: %s\r\nContent-Length: %d\r\nCache-Control: no-store\r\n%s"
                "Connection: close\r\n\r\n" % (status, kind, len(body), extra)).encode()
        self._phone_out = head + body  # sent bit by bit from _phone_poll, without waiting

    def _phone_answer(self, conn, request):
        line = request.split(b"\r\n", 1)[0].decode("latin-1")
        parts = line.split(" ")
        path = parts[1] if len(parts) > 1 else "/"
        route, _, query = path.partition("?")
        pieces = [x for x in route.split("/") if x]
        if not pieces or pieces[0] != self._phone_code:
            self._phone_reply(conn, "404 Not Found", "text/plain", b"not found")
            return
        action = pieces[1] if len(pieces) > 1 else ""
        params = dict(kv.split("=", 1) for kv in query.split("&") if "=" in kv)
        if action == "":  # (the old phone page is gone, 28 Nov): the base address opens the tablet page
            action = "tablet"
        if action == "mark":  # (11 Dec) the tablet's Mark button: a mark in the move log (changes nothing in Live)
            if not MARK_BUTTON:  # (15 Dec) Mark off: ignored
                self._phone_reply(conn, "200 OK", "application/json", json.dumps({"ok": 0, "mark": 0}).encode())
                return
            try:
                with self.component_guard():
                    n = self._mv_mark("tablet")
                body = {"ok": 1, "n": n}
            except Exception as error:
                body = {"error": str(error)}
            self._phone_reply(conn, "200 OK", "application/json", json.dumps(body).encode())
            return
        if action == "tabset":  # the tablet's own settings, kept on the Mac: the same on every address (cable, any Wi-Fi)
            path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tablet_settings.json")
            if "s" in params:
                try:
                    import urllib.parse
                    data = json.loads(urllib.parse.unquote(params["s"]))
                    if isinstance(data, dict):
                        with open(path, "w") as handle:
                            json.dump(data, handle)
                        self._tab_cache = dict(data)  # the settings the script uses too (GRAVITY acceleration, Mixer timing)
                except Exception as error:
                    self.log_message(LOG_PREFIX + "tablet settings: %r" % (error,))
            try:
                with open(path) as handle:
                    body = handle.read().encode()
            except Exception:
                body = b"{}"
            self._phone_reply(conn, "200 OK", "application/json", body)
            return
        if action == "jslog":  # (1 Dec) the tablet page reports its own errors here: they end up in Live's Log.txt
            try:
                import urllib.parse
                text = urllib.parse.unquote(params.get("m", ""))
            except Exception:
                text = params.get("m", "")
            self.log_message(LOG_PREFIX + "TABLET ERROR %s" % (text[:400],))
            self._phone_reply(conn, "200 OK", "text/plain", b"ok")
            return
        if action == "tablet":  # the tablet page (read fresh each time: no Live restart needed for page changes)
            try:
                with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tablet.html"), "rb") as handle:
                    page = handle.read().replace(b"__CODE__", self._phone_code.encode())
            except Exception:
                page = b"<p>tablet.html is missing next to seihqn4x4.py</p>"
            self._phone_reply(conn, "200 OK", "text/html; charset=utf-8", page)
            return
        if action == "manifest.json":  # "Add to Home screen": an app that opens the Scroll view, full screen
            code = self._phone_code
            body = json.dumps({"name": "SeihQN 4x4", "short_name": "SeihQN 4x4", "id": "/%s" % code,
                               "start_url": "/%s/tablet" % code, "scope": "/%s" % code,
                               "display": "fullscreen", "orientation": "landscape",
                               "background_color": "#0d0f13", "theme_color": "#0d0f13",
                               "icons": [{"src": "/%s/icon-192.png" % code, "sizes": "192x192", "type": "image/png"},
                                         {"src": "/%s/icon-512.png" % code, "sizes": "512x512", "type": "image/png",
                                          "purpose": "any maskable"}]}).encode()
            self._phone_reply(conn, "200 OK", "application/manifest+json", body)
            return
        if action in ("icon-192.png", "icon-512.png"):
            try:
                with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), action), "rb") as handle:
                    self._phone_reply(conn, "200 OK", "image/png", handle.read())
            except Exception:
                self._phone_reply(conn, "404 Not Found", "text/plain", b"no icon")
            return
        if action == "page":
            try:
                page = int(params.get("n", "-1"))
            except ValueError:
                page = -1
            if 0 <= page < len(PAGE_NAMES):
                with self.component_guard():
                    self._switch_page(page)
            if params.get("deck") == "1":  # the tablet: the new page's tiles straight away
                try:
                    body = self._deck_state()
                except Exception as error:
                    body = {"error": str(error)}
                self._phone_reply(conn, "200 OK", "application/json", json.dumps(body).encode())
                return
        if action in ("filmpv", "film") and not FILM_PAGE:  # (15 Dec) Film off: refused
            self._phone_reply(conn, "404 Not Found", "text/plain", b"not found")
            return
        if action == "filmpv":  # (7 Dec) FILM page: the city film's latest picture, for the tablet's navigator
            self._film_pv_want = time.time()  # (the city sends pictures only while this is asked for)
            frame, count = self.__dict__.get("_film_pv"), self.__dict__.get("_film_pv_n", 0)
            if not frame or params.get("n") == str(count):
                self._phone_reply(conn, "204 No Content", "image/jpeg", b"")
            else:
                self._phone_reply(conn, "200 OK", "image/jpeg", frame, "X-N: %d\r\n" % count)
            return
        if action == "film":  # (7 Dec) tablet settings, Film tab: start / stop / pause / jump / speed of the city film
            film = self.__dict__.setdefault("_film", {"n": 0, "a": "", "v": 0, "follow": False})
            what = params.get("a", "")
            if what in ("start", "stop", "pause", "go", "part", "speed"):
                try:
                    value = float(params.get("v", "0"))
                except ValueError:
                    value = 0.0
                film.update({"n": film["n"] + 1, "a": what, "v": value})
            elif what == "follow":
                film["follow"] = params.get("v") == "1"
            status = self.__dict__.get("_film_status")
            fresh = status is not None and time.time() - self.__dict__.get("_film_status_at", 0.0) < 3.0
            body = {"city": len(self.__dict__.get("_city_clients") or ()), "fs": status if fresh else None, "follow": film["follow"]}
            self._phone_reply(conn, "200 OK", "application/json", json.dumps(body).encode())
            return
        if action == "startnow":  # tablet settings: the values now become the set's starting point
            try:
                with self.component_guard():
                    count = self._restart_point()
                body = {"ok": count}
            except Exception as error:
                body = {"error": str(error)}
            self._phone_reply(conn, "200 OK", "application/json", json.dumps(body).encode())
            return
        if action == "netinfo":  # (8 Dec) tablet settings, Connection: the Mac's network and the Wi-Fi link to this page
            info = self._net_info()
            self._phone_reply(conn, "200 OK", "application/json", json.dumps(info).encode())
            return
        if action == "lvclearall":  # tablet settings: every clip trim back to 0 dB (stored ones too)
            count = 0
            try:
                with self.component_guard():
                    for track in self.song().visible_tracks:
                        if self._lv_list(track):
                            count += len(self._lv_list(track))
                            track.set_data(self.LV_KEY, [])
                    self._lv_temp = {}
                    for track in self.song().visible_tracks:
                        self._trim_set(track, 0.0)  # what plays now goes back to 0 dB too
                    self.show_message(MSG_PREFIX + "%d clip trims cleared - save the Live set to keep it" % count)
                body = {"ok": count}
            except Exception as error:
                body = {"error": str(error)}
            self._phone_reply(conn, "200 OK", "application/json", json.dumps(body).encode())
            return
        if action == "overview":  # tablet settings: write the open set's layout to set_overview.json
            try:
                with self.component_guard():
                    body = {"ok": self._write_overview()}
            except Exception as error:
                body = {"error": str(error)}
            self._phone_reply(conn, "200 OK", "application/json", json.dumps(body).encode())
            return
        if action in ("deck", "dgoto", "dscene", "select", "device", "bank", "settings", "set", "save", "forget", "undo", "sb", "corner", "mixov", "mfxpg", "mfxview", "mrow", "zoom", "mixsong", "clocksel"):
            try:
                with self.component_guard():
                    if action == "clocksel":  # (15 Dec, SeihQN) the clock selector Off / Scene / Section: how later controller pushes land (launches nothing)
                        if CLOCK_SELECTOR:
                            self._clocksel_set(params.get("v", ""))
                    elif action == "mixsong":  # (13 Dec, SeihQN) one finger sideways on the Mixer: the next / previous song
                        self._mix_song_step(int(params.get("d", "0")))
                    elif action == "mfxview":  # (5 Dec) a swipe up / down on Main FX: the Main FX view <-> the Freeze view
                        self._mfx_set_view(int(params.get("d", "0")))
                    elif action == "mfxpg":  # (5 Dec) a sideways swipe on the Main FX macros: the next / previous 8
                        self._mfx_macro_page(int(params.get("d", "0")))
                    elif action == "mrow" and "on" in params:  # (11 Dec) a two-finger swipe on the bottom row: the Main row in / away
                        self._mrow_show(params.get("on") == "1")
                    elif action == "mrow":  # (11 Dec) a sideways swipe on a launch page's bottom row: the Main row's next / previous set
                        self._mrow_step(int(params.get("d", "0")))
                    elif action == "corner":  # (3 Dec) double tap on the Strips corner: its next mode (navigation)
                        self._corner_next()
                    elif action == "mixov":  # (4 Dec) the Mixer over the navigator (Sections page), and back; pg = a swipe: Mixer / Main FX
                        if "pg" in params:
                            self._mixov_page(int(params.get("pg")))
                        else:
                            self._mixov_set(params.get("on") == "1")
                    elif action == "sb" and params.get("a") == "nav":  # (5 Dec) a tap on the navigator / on the settings: where the controller knobs are
                        self._sb_nav_set(params.get("on") == "1")
                    elif action == "sb":  # the tablet: open / close a scene's launch settings, move row 3 (navigation only)
                        self._sb_tablet(params)
                    elif action == "zoom":  # (12 Dec, SeihQN) a pinch: Scenes <-> the Scene overview
                        self._zoom(int(params.get("d", "0")), int(params.get("i", "-1")))
                    elif action == "dscene":  # scenes page: the 15 scenes from this one
                        count = len(self.song().scenes)
                        self._scene_offset = max(0, min(int(params.get("s", "0")), count - self._spp()))
                        self._refresh_scenes()
                    elif action == "dgoto" and params.get("s") == "1":
                        self._deck_strip_move(int(params.get("t", "0")))
                    elif action == "dgoto":
                        self._deck_move(int(params.get("t", "0")), int(params.get("r", "0")))
                    elif action == "select":
                        self._deck_select(int(params.get("t", "-1")))
                    elif action == "device":
                        self._deck_device(int(params.get("i", "-1")))
                    elif action == "bank":
                        if "to" in params and self._page == PAGE_TRACK_CLIPS:
                            self._tc_goto(offset=int(params.get("to", "0")))  # the tablet already shows these clip rows
                        elif "to" in params and self._page == PAGE_STRIPS:
                            self._strip_view = int(params.get("to", "0")) - 1  # the tablet already shows it (its row 0 = the group row)
                            self._clamp_strip()
                            self._strip_rebuild()
                        else:
                            self._deck_bank(1 if int(params.get("d", "1")) > 0 else -1)
                    elif action == "set":
                        self._deck_set(params.get("k", ""), params.get("v", "0"))
                    elif action == "save" and self._ctl.has("device_settings"):
                        self._ctl.save_settings(self._setup)  # the controller answers saved / not
                    elif action == "forget" and self._ctl.has("device_settings"):
                        self._ctl.forget_settings()
                    elif action == "undo" and self._setup_saved:
                        self._setup.update(self._setup_saved)
                        self._ctl.send_settings(self._setup)
                body = self._deck_settings() if action in ("settings", "set", "save", "forget", "undo") else self._deck_state()
                if action == "deck" and params.get("sa") == "1" and self._page == PAGE_STRIPS:
                    body["sa"] = self._strip_all()  # every track's strip (the tablet asks every few seconds)
                elif action == "deck" and isinstance(body, dict) and "error" not in body:
                    # nothing changed since the tablet's last copy (the beat aside): a tiny reply, the tablet draws nothing
                    beat = body.pop("beat", None)
                    version = zlib.crc32(json.dumps(body).encode()) & 0xFFFFFFFF
                    if params.get("v") == str(version):
                        body = {"same": 1, "v": version}
                    else:
                        body["v"] = version
                    body["beat"] = beat
            except Exception as error:
                self.log_message(LOG_PREFIX + "tablet %s: %r" % (action, error))
                body = {"error": str(error)}
            self._phone_reply(conn, "200 OK", "application/json", json.dumps(body).encode())
            return
        if action == "session":
            body = json.dumps(self._phone_session(params.get("full") == "1"))
            self._phone_reply(conn, "200 OK", "application/json", body.encode())
            return
        if action in ("state", "page"):
            body = json.dumps({"page": self._page, "pages": list(PAGE_NAMES), "version": self._phone_version,
                               "window": self._phone_window(), "rows": self._phone_rows(), "tracks": len(self.song().visible_tracks),
                               "scenes": len(self.song().scenes),
                               "title": self._phone_state["title"], "labels": self._phone_state["labels"],
                               "rings": self._phone_state["rings"], "fw": self._ctl.firmware})
            self._phone_reply(conn, "200 OK", "application/json", body.encode())
            return
        self._phone_reply(conn, "404 Not Found", "text/plain", b"not found")

    # ------------------------------------------------------------------ Analog page (push 16 + push 10)

    # ------------------------------------------------------------------ setup page (push 16 + push 9)

    def _setup_set(self, index, value):
        item = SETUP_ITEMS[index]
        key = item[0]
        if value != self._setup[key]:
            self._setup[key] = value
            self._setup_dirty = True  # not saved on the controller yet
            self._setup_save()
            self._ctl.setting_changed(key, self._setup)  # (E16: sent when its firmware keeps it)
        if key == "title_look":
            text = "Titles %s" % TITLE_LOOKS[value]
        elif key in ("slide_x", "slide_y") and value == 0:
            text = "%s off" % item[2]
        else:
            text = "%s %d%s" % (item[2], value, item[7])
        self.show_message("%s: %s" % (self._ctl.setup_name, text))

    def _setup_status(self, text):
        self._setup_answer = (text, time.time())  # shown on the tablet's settings page
        if text.startswith("Saved"):
            self._setup_saved = dict(self._setup)
        self.show_message("%s: %s" % (self._ctl.setup_name, text))
        self.log_message(LOG_PREFIX + "setup %s" % text)

    def _setup_save(self):
        self.log_message(LOG_PREFIX + "settings %r" % (sorted(self._setup.items()),))



    # ------------------------------------------------------------------ clips pages (page 2, and page 8: 4 wide)

    def _clip_window(self):
        return self._clip_windows[PAGE_CLIPS]

    @property
    def _clip_scene_offset(self):
        return self._clip_windows[PAGE_SECTIONS if self._page == PAGE_SECTIONS else PAGE_CLIPS][0]

    @_clip_scene_offset.setter
    def _clip_scene_offset(self, value):
        self._clip_windows[PAGE_SECTIONS if self._page == PAGE_SECTIONS else PAGE_CLIPS][0] = value

    @property
    def _clip_track_offset(self):
        return self._clip_window()[1]

    @_clip_track_offset.setter
    def _clip_track_offset(self, value):
        self._clip_window()[1] = value

    def _sections(self):
        """(2 Dec) The set's sections (runs of adjacent scenes of one colour), kept as the same objects (their picks)."""
        song = self.song()
        scenes = list(song.scenes)
        memo = self.__dict__.get("_sec_memo")
        now = time.time()
        cuts = self._song_cuts()  # (12 Dec) songs: a section never runs into the next song
        if memo and memo[0] == len(scenes) and now - memo[1] < 0.1 and memo[3] == cuts:
            return memo[2]
        cache = self.__dict__.setdefault("_sec_cache", {})
        out = []
        i = 0
        while i < len(scenes):
            color = getattr(scenes[i], "color", None)
            j = i
            while j + 1 < len(scenes) and getattr(scenes[j + 1], "color", None) == color and (j + 1) not in cuts:
                j += 1
            ident = "%s|%s" % ((scenes[i].name or "").strip(), color)
            section = cache.get((i, j, ident))
            if section is None:
                section = cache[(i, j, ident)] = Section(self, i, j, ident)
            section.number = len(out) + 1
            out.append(section)
            i = j + 1
        self._sec_memo = (len(scenes), now, out, cuts)
        return out

    # ------------------------------------------------------------------ (12 Dec, SeihQN) stacked songs
    # A song starts at a top-level track named "SONG: <title>" (any case):
    #   - a group track ("kind": "group"): its tracks are the tracks inside it (any depth);
    #   - a plain track, a marker ("kind": "marker"): its tracks are the tracks to its right, up to the next SONG group / marker
    #     (or the last track; return tracks never belong).
    # The group / marker track itself is never a clip column. A song's scenes run from its first scene with a clip on one of
    # its tracks (s0) to the scene before the next song's first (s1; the last song: its last clip). A song without clips has no
    # scenes and is left out. Scenes / Sections / Clips keep their window inside one song; a controller step (or the Clips page's
    # up / down) past the song's edge goes to the next song; a tablet target in another song's track goes to that song.
    # A scene / section launch leaves other songs' tracks alone. A folded group's tracks are not in Live's visible tracks: the
    # song is sent with "tracks": [] and the windows skip it. No SONG group / marker: nothing changes.

    def _songs(self):
        """The songs as the tablet gets them, in scene order (s0 up; 13 Dec, was Live's track order): {"n": title, "c": colour, "kind": "group" | "marker",
        "g": the group / marker track, "tracks": its tracks shown (visible-track indices), "s0": first scene, "s1": last scene}."""
        return self._songs_info()[0]

    def _songs_info(self):
        """(songs, scopes): scopes[k] = song k's own tracks as song.tracks indices (folded ones too, its group / marker too)."""
        memo = self.__dict__.get("_songs_memo")
        now = time.time()
        if memo is not None and now - memo[0] < SONGS_MEMO_S:
            return memo[1]
        try:
            info = self._songs_scan()
        except Exception as error:
            self.log_message(LOG_PREFIX + "songs: %r" % (error,))
            info = ([], [])
        self._songs_memo = (now, info)
        return info

    @staticmethod
    def _song_top(track):
        """The top-level track a track sits in (itself when it is in no group)."""
        top, n = track, 0
        while n < 64:
            parent = getattr(top, "group_track", None)
            if parent is None:
                break
            top, n = parent, n + 1
        return top

    @staticmethod
    def _song_marked(track):
        return (getattr(track, "group_track", None) is None
                and (getattr(track, "name", "") or "").strip().lower().startswith(SONG_PREFIX))

    @staticmethod
    def _index_of(items, item):
        for i, other in enumerate(items):
            if other == item:
                return i
        return -1

    def _songs_scan(self):
        song = self.song()
        all_tracks = list(song.tracks)
        visible = list(song.visible_tracks)
        starts = [i for i, t in enumerate(all_tracks) if self._song_marked(t)]
        if not starts:
            return [], []
        tops = [self._song_top(t) for t in all_tracks]
        found = []
        for n, i in enumerate(starts):
            head = all_tracks[i]
            group = bool(getattr(head, "is_foldable", False))
            if group:
                members = [j for j in range(len(all_tracks)) if j != i and tops[j] == head]
            else:
                end = starts[n + 1] if n + 1 < len(starts) else len(all_tracks)
                members = list(range(i + 1, end))
            clips, shown = [], []
            for j in members:
                track = all_tracks[j]
                if not getattr(track, "is_foldable", False):  # (13 Dec) a group inside the song: a column, its own slots hold no clips
                    try:
                        clips.extend(s for s, slot in enumerate(track.clip_slots) if slot.has_clip)
                    except Exception:
                        pass
                v = self._index_of(visible, track)
                if v >= 0:
                    shown.append(v)
            title = re.sub(r"(?i)^\s*song:\s*", "", head.name or "").strip()
            found.append({"n": title, "c": getattr(head, "color", 0), "kind": "group" if group else "marker",
                          "g": self._index_of(visible, head), "tracks": sorted(shown),
                          "first": min(clips) if clips else None, "last": max(clips) if clips else None,
                          "scope": set(members) | {i}})
        found = [x for x in found if x["first"] is not None]  # no clips: no scenes
        order = sorted(found, key=lambda x: x["first"])
        for k, x in enumerate(order):
            x["s0"] = x["first"]
            x["s1"] = max(x["s0"], order[k + 1]["first"] - 1) if k + 1 < len(order) else x["last"]
        # (13 Dec, QA) in SCENE order (s0 up), not track order: the tablet's map / songAtRow / snapRow stack the songs by their
        # scenes, and song index k (frame "song", scopes, _song_rows ...) is the same everywhere. Track order: _song_next(by="track").
        songs = [{"n": x["n"], "c": x["c"], "kind": x["kind"], "g": x["g"], "tracks": x["tracks"], "s0": x["s0"], "s1": x["s1"]}
                 for x in order]
        return songs, [x["scope"] for x in order]

    # ------------------------------------------------------------------ (13 Dec, SeihQN) Ableton groups
    # A group track is a column like any track, in Live's order (song.visible_tracks): open in Live = the group column and its
    # members' columns; folded = only the group column. Nested groups: each level its own column. A SONG group stays the
    # exception (its title bar, never a column). The group column's tiles launch the group, as Live's group slots do:
    # push = the members' clips in that row (nested members too); members without a clip there whose slot has a stop button
    # stop (Live's group slot = a scene launch inside the group); double push = the whole group stops. Clock: Scenes = as the
    # clips pushed one by one (they join the running clock); Sections = the section's launch settings; Clips = own clock.

    def _is_grp(self, track):
        """A group column: a foldable track that is not a SONG group."""
        return track is not None and bool(getattr(track, "is_foldable", False)) and not self._song_marked(track)

    @staticmethod
    def _grp_parent(track):
        try:
            return getattr(track, "group_track", None) if getattr(track, "is_grouped", True) else None
        except Exception:
            return None

    def _grp_leaves(self, group):
        """The group's clip tracks (nested groups' members too) as (song.tracks index, track), in Live's order."""
        out = []
        try:
            for i, track in enumerate(self.song().tracks):
                if getattr(track, "is_foldable", False):
                    continue
                t, n = self._grp_parent(track), 0
                while t is not None and n < 64:
                    if t == group:
                        out.append((i, track))
                        break
                    t, n = self._grp_parent(t), n + 1
        except Exception:
            pass
        return out

    def _grp_row_slots(self, group, value, page=None):
        """[(track, slot)] of the group's members in row `value` (Scenes / Clips: a scene; Sections: a section's pools)."""
        page = self._page if page is None else page
        out = []
        section = None
        if page == PAGE_SECTIONS:
            try:
                section = self._sections()[value]
            except Exception:
                return out
        for i, track in self._grp_leaves(group):
            try:
                slot = section.slot(i) if section is not None else track.clip_slots[value]
            except Exception:
                slot = None
            if slot is not None:
                out.append((track, slot))
        return out

    def _grp_state(self, group, value, page=None):
        """(clips in the row, members playing, members waiting, members) for the group tile / ring."""
        pairs = self._grp_row_slots(group, value, page)
        clips = sum(1 for t, sl in pairs if sl.has_clip)
        playing = waiting = 0
        for t, sl in pairs:
            if sl.has_clip and slot_triggered(sl):
                waiting += 1
            elif sl.has_clip and slot_playing(sl):
                playing += 1
        return clips, playing, waiting, len(pairs)

    def _grp_any_playing(self, group):
        for i, track in self._grp_leaves(group):
            try:
                if track.playing_slot_index >= 0:
                    return True
            except Exception:
                pass
        return False

    def _grp_cell(self, index):
        """Scenes / Sections: (group, row value) when push `index` is in a group's column, else None."""
        try:
            column = self._clip_cell(index)[1]
            if column == CLIP_SCENE_COLUMN:
                return None
            tracks = self._clip_tracks()
            if column >= len(tracks) or not self._is_grp(tracks[column]):
                return None
            kind, value = self._row_entry(index // 4)
            return (tracks[column], value) if kind == "scene" else None
        except Exception:
            return None

    def _tc_grp_cell(self, index):
        """Clips page: (group, scene number) when push `index` is in a group's column, else None."""
        try:
            track = self._tc_cell_track(index)
            if not self._is_grp(track):
                return None
            number = self._tc_slot_index(index)
            return (track, number) if number is not None else None
        except Exception:
            return None

    def _grp_tap(self, index, group, value):
        """A push on a group tile: launch the group's row; a quick second push: stop the group (as a scene tile)."""
        now = time.time()
        last = self.__dict__.get("_grp_dbl")
        if last and last[0] == index and last[1] == group and last[3] == self._page and now - last[2] < self._setup["double"] / 1000.0:
            self._grp_dbl = None
            self._push_flash = (index, self._page, "dbl", now)
            self._grp_stop(group)
            return
        self._grp_dbl = (index, group, now, self._page)
        self._push_flash = (index, self._page, "push", now)
        self._grp_launch(group, value)

    def _grp_note(self, text):
        page = PAGE_NAMES[self._page] if 0 <= self._page < len(PAGE_NAMES) else "?"
        self.log_message(LOG_PREFIX + "E16 %s, %s page, song %.2f" % (text, page, float(getattr(self.song(), "current_song_time", 0.0))))
        self._mv("E16 " + text)

    def _grp_launch(self, group, value, page=None):
        """Launch the group's members in row `value` (see the block comment): Scenes = each clip as a push on it (into the
        running clock); Sections = the section's launch settings, only these tracks; Clips = each clip on its own clock."""
        page = self._page if page is None else page
        pairs = self._grp_row_slots(group, value, page)
        fire = [(t, sl) for t, sl in pairs if sl.has_clip]
        stop = [(t, sl) for t, sl in pairs if not sl.has_clip and getattr(sl, "has_stop_button", True)
                and getattr(t, "playing_slot_index", -1) is not None and (getattr(t, "playing_slot_index", -1) >= 0 or getattr(t, "fired_slot_index", -1) >= 0)]
        row = (self._sections()[value].first if page == PAGE_SECTIONS else value) + 1
        how = {PAGE_SECTIONS: "section settings", PAGE_TRACK_CLIPS: "own clock"}.get(page, "running clock")
        self._grp_note("launch group %s (row %d): %d clips, %d stop, %s" % (getattr(group, "name", "?"), row, len(fire), len(stop), how))
        if not fire and not stop:
            self.show_message(MSG_PREFIX + "%s has no clips in row %d" % (group.name, row))
            return
        if page == PAGE_SECTIONS:
            section = self._sections()[value]
            cfg = self._scene_cfg(section)
            if CLOCK_SELECTOR:
                cfg = dict(cfg, legato=2)  # (15 Dec) the Sections page: always the section clock
            quant = SCENE_QUANTS[cfg["quant"]][1]
            slots = [sl for t, sl in fire]
            stops = [sl for t, sl in stop]
            try:
                if quant is not None and quant < 0:
                    self._scene_wait_fire(section, cfg, -quant, slots, False, stops)
                else:
                    self._scene_fire(section, cfg, quant, slots, others=False, stops=stops)
            except Exception as error:
                self.log_message(LOG_PREFIX + "group launch: %r" % (error,))
                for t, sl in fire:
                    self._slot_fire(sl, False)
        else:
            for t, sl in stop:
                self._mark_fired([sl])
                sl.fire()  # an empty slot with a stop button stops its track (on Live's quantization)
            for t, sl in fire:
                self._mark_fired([sl])
                sl.fire()
                if page == PAGE_TRACK_CLIPS:
                    try:
                        self._tc_own_set(t, list(t.clip_slots).index(sl))  # from the top, like a clip on the Clips page
                    except Exception:
                        pass
                else:
                    self._clock_join(sl)  # (as a clip pushed on Scenes) into the running scene's / section's clock
        self.show_message(MSG_PREFIX + "launch group %s (row %d)" % (group.name, row))
        self._draw_labels()

    def _grp_stop(self, group):
        """Double push: every member of the group stops (Live's group stop button)."""
        leaves = self._grp_leaves(group)
        self._grp_note("stop group %s (%d tracks)" % (getattr(group, "name", "?"), len(leaves)))
        for i, track in leaves:
            try:
                track.stop_all_clips()
            except Exception as error:
                self.log_message(LOG_PREFIX + "group stop: %r" % (error,))
        self.show_message(MSG_PREFIX + "stop group %s" % group.name)
        self._draw_labels()

    def _grp_tile(self, group, value, page=None):
        """The tablet's group tile: a scene tile scoped to the group."""
        clips, playing, waiting, n = self._grp_state(group, value, page)
        names = [t.name for t, sl in self._grp_row_slots(group, value, page) if sl.has_clip]
        if playing:
            line = "%d/%d playing" % (playing, clips)
        elif not names:
            line = "no clips"
        elif len(names) <= 2:
            line = " + ".join(names)  # the row's own clips: "Kick + Hats" (never four identical tiles)
        else:
            line = "%d clips" % len(names)
        tile = {"gl": 1, "n": group.name or "", "c": getattr(group, "color", None), "gn": n, "gv": line, "gk": clips}
        try:  # (13 Dec, SeihQN) the knob = TRIM of the group's clips in this row, as a clip tile
            trim = self._grp_trim(group, value, page)
            if trim is not None:
                db, saved = trim
                text = self._trim_text(db)
                tile["kl"], tile["kv"], tile["kf"], tile["ks"] = "Trim", text, self._trim_fraction(db), 0.5
                if saved is not None and abs(saved) >= 0.05:
                    tile["kd"] = self._trim_fraction(saved)  # amber tick: the clips' saved trim
        except Exception:
            pass
        if waiting:
            tile["fired"] = 1
            if CLOCK_MARKS and not playing:
                fw = self._ck_best_waiting(self._grp_row_slots(group, value, page))
                if fw is not None:
                    tile["fw"] = fw  # (15 Dec, 2b) where its longest waiting clip comes in
        if playing:
            tile["play"] = 1
            try:  # the progress of its longest playing clip (as a scene tile)
                best, size = None, -1.0
                for t, sl in self._grp_row_slots(group, value, page):
                    if sl.has_clip and slot_playing(sl):
                        clip = sl.clip
                        length = (clip.loop_end - clip.loop_start) if getattr(clip, "looping", True) else (clip.end_marker - clip.start_marker)
                        if length > size:
                            best, size = sl, length
                if best is not None:
                    tile["f"], tile["v"] = self._slot_progress(best)
            except Exception:
                pass
        return tile

    def _grp_ring(self, index, group, value, page=None):
        """Controller ring of a group tile: the group's colour; bright while a member plays, blinking while one waits."""
        clips, playing, waiting, n = self._grp_state(group, value, page)
        color = getattr(group, "color", 0x7F7F7F)
        if waiting:
            return (index, self._waiting_color(live_color_to_ring(color)), 16383, False)
        if playing:
            trim = self._grp_trim(group, value, page)  # (13 Dec) filled up to the clips' trim (half = 0 dB), as a playing clip
            level = self._trim_fraction(trim[0]) if trim is not None else 1.0
            return (index, live_color_to_ring(color), max(ONE_LED, int(level * 16383)), False)
        if not clips:
            return (index, live_color_to_ring(color, self._setup["empty_light"] / 100.0), self._setup["ring_turn"], "box")
        return (index, live_color_to_ring(color, SCENE_DIM), 16383, False)

    def _grp_trim_pairs(self, group, value, page=None):
        """(13 Dec) [(track, slot index)] of the group's clips in this row: what its knob trims."""
        out = []
        for track, slot in self._grp_row_slots(group, value, page):
            if slot.has_clip:
                try:
                    out.append((track, list(track.clip_slots).index(slot)))
                except Exception:
                    pass
        return out

    def _grp_trim(self, group, value, page=None):
        """(13 Dec) (trim in dB, saved trim in dB or None) of the group's clips in this row: the common value, or the
        average when they differ. None: no clips in the row."""
        pairs = self._grp_trim_pairs(group, value, page)
        if not pairs:
            return None
        dbs = [self._clip_trim(t, n) for t, n in pairs]
        db = dbs[0] if max(dbs) - min(dbs) < 0.05 else sum(dbs) / len(dbs)
        saved = [self._clip_saved(t, n) for t, n in pairs]
        saved = [0.0 if v is None else v for v in saved]
        sv = sum(saved) / len(saved)
        return db, (sv if any(abs(v) >= 0.05 for v in saved) else None)

    def _grp_at(self, index):
        """(13 Dec) (group, row value) when knob `index` is a group tile (Scenes / Sections / Clips), else None."""
        try:
            if self._page in CLIP_PAGES:
                kind, target = self._clip_target(index)
                return target if kind == "group" else None
            if self._page == PAGE_TRACK_CLIPS and index < self._tc_n():
                return self._tc_grp_cell(index)
        except Exception:
            pass
        return None

    def _grp_trim_turn(self, index, group, value, clicks):
        """(13 Dec, SeihQN) A group tile's knob: every clip of the group in that row gets the same trim step (each its own
        clip trim, as a clip tile's knob; heard at once where it plays). Turned while pushed: the release won't launch."""
        if self._held[index]:
            self._turned_held[index] = True
        pairs = self._grp_trim_pairs(group, value)
        for track, slot_index in pairs:
            self._lv_turn(track, slot_index, clicks)
        if pairs:
            self._draw_rings_now()

    def _grp_trim_save(self, index, group, value):
        """(13 Dec, SeihQN) A long push on a group tile: the trims of its clips in that row as they are become their defaults."""
        pairs = self._grp_trim_pairs(group, value)
        if not pairs:
            return False
        self._combo_used[index] = True  # the release won't launch
        for track, slot_index in pairs:
            self._lv_store(track, slot_index, self._clip_trim(track, slot_index))
        self._default_saved = (index, self._page, time.time() + 1.5)  # the tablet shows it saved
        trim = self._grp_trim(group, value)
        self._grp_note("group %s trim %s saved (%d clips)" % (getattr(group, "name", "?"), self._trim_text(trim[0]) if trim else "?", len(pairs)))
        self.show_message(MSG_PREFIX + "%s - trim of %d clips saved as their default (save the Live set to keep it)" % (group.name, len(pairs)))
        self._draw_all() if self._page == PAGE_TRACK_CLIPS else self._draw_rings_now()
        return True

    def _tile_track(self, index):
        """The track a tile belongs to (clip pages, Clips, Mixer, Strips), or None."""
        page = self._page
        try:
            if page in CLIP_PAGES:
                kind, target = self._clip_target(index)
                if kind == "slot":
                    tracks = self._clip_tracks()
                    column = self._clip_cell(index)[1]
                    return tracks[column] if column < len(tracks) else None
                return target[0] if kind == "group" else None
            if page == PAGE_TRACK_CLIPS:
                return self._tc_cell_track(index) if index < self._tc_n() else None
            if page == PAGE_MIXER:
                entry = self._mix_slots.get(index)
                return entry.track if entry else None
            if page == PAGE_STRIPS:
                return self._strip_cell(index)[0]
        except Exception:
            pass
        return None

    def _grp_edges(self, tiles):
        """(13 Dec) A member of a group column: "ge" = the group's colour (a thin top edge on the tablet). A group on the
        Mixer: "gf" = its fold state (the fold mark next to its name). Nothing without groups."""
        if self._page not in CLIP_PAGES + (PAGE_TRACK_CLIPS, PAGE_MIXER, PAGE_STRIPS):
            return
        for index in range(NUM_KNOBS):
            tile = tiles[index]
            if not tile or self._mrow_role(index) is not None:
                continue
            track = self._tile_track(index)
            if track is None:
                continue
            parent = self._grp_parent(track)
            if parent is not None and self._is_grp(parent) and not tile.get("gl"):
                tile["ge"] = getattr(parent, "color", None)
            if self._page == PAGE_MIXER and self._is_grp(track):
                tile["gf"] = 1 if getattr(track, "fold_state", 0) else 2  # 2: open (▾), 1: folded (▸)
                if not tile.get("cp") and self._grp_any_playing(track):
                    tile["cp"] = 1  # a member plays: the group's fader is live (as a playing track's)

    def _grp_info(self, tracks):
        """(full session) per visible track: its group column's place ("gp") and, for a group column, "gl" (1), its fold
        state, its member count and per scene whether a member has a clip ("gcl")."""
        out = [{} for _ in tracks]
        try:
            nsc = len(self.song().scenes)
            for v, t in enumerate(tracks):
                parent = self._grp_parent(t)
                if parent is not None and self._is_grp(parent):
                    p = next((k for k, x in enumerate(tracks) if x == parent), -1)
                    if p >= 0:
                        out[v]["gp"] = p
                if self._is_grp(t):
                    leaves = self._grp_leaves(t)
                    cells = [0] * nsc
                    for i, leaf in leaves:
                        try:
                            for s, slot in enumerate(leaf.clip_slots):
                                if s < nsc and slot.has_clip:
                                    cells[s] = 1
                        except Exception:
                            pass
                    out[v].update({"gl": 1, "fold": 1 if getattr(t, "fold_state", 0) else 0, "gn": len(leaves), "gcl": cells})
        except Exception as error:
            self.log_message(LOG_PREFIX + "groups info: %r" % (error,))
        return out

    def _song_cuts(self):
        """Scene numbers where a song starts or ends (+1): a section is cut there."""
        cuts = set()
        for x in self._songs():
            cuts.add(x["s0"])
            cuts.add(x["s1"] + 1)
        return frozenset(cuts)

    def _song_at_track(self, vi):
        """The song (index) visible track `vi` belongs to (its group / marker counts as its); a track outside every song: the
        nearest song. Only songs with tracks shown; None without songs."""
        songs = self._songs()
        ks = [k for k, x in enumerate(songs) if x["tracks"]]
        if not ks or vi is None:
            return None
        for k in ks:
            if vi == songs[k]["g"] or vi in songs[k]["tracks"]:
                return k
        return min(ks, key=lambda k: min(abs(vi - j) for j in songs[k]["tracks"] + [songs[k]["g"]]))

    def _song_at_scene(self, s):
        """The song (index) whose scenes hold scene `s` (before the first song: the first; after the last: the last)."""
        songs = self._songs()
        if not songs:
            return None
        order = sorted(range(len(songs)), key=lambda k: songs[k]["s0"])
        for k in order:
            if s <= songs[k]["s1"]:
                return k
        return order[-1]

    def _song_rows(self, k, sections=False):
        """Song k's rows, (first, last): its scenes, or on Sections its sections (a section is its first scene's song's)."""
        x = self._songs()[k]
        if not sections:
            return x["s0"], x["s1"]
        mine = [r for r, section in enumerate(self._sections()) if self._song_at_scene(section.first) == k]
        return (mine[0], mine[-1]) if mine else (0, max(0, len(self._sections()) - 1))

    @staticmethod
    def _member_pos(mem, vi):
        """Position in a song's tracks of visible track vi (not one of them: the next one, else the last)."""
        if vi in mem:
            return mem.index(vi)
        for p, j in enumerate(mem):
            if j > vi:
                return p
        return max(0, len(mem) - 1)

    def _song_next(self, k, d, by):
        """The song after (d = 1) / before (d = -1) song k with tracks shown: by "scene" order or by "track" (Live's) order."""
        songs = self._songs()
        ks = [j for j, x in enumerate(songs) if x["tracks"]]
        if by == "scene":
            ks.sort(key=lambda j: songs[j]["s0"])
        else:  # (13 Dec) the list is in scene order: Live's track order = where the song's tracks sit
            ks.sort(key=lambda j: songs[j]["tracks"][0])
        if k not in ks:
            return None
        p = ks.index(k) + d
        return ks[p] if 0 <= p < len(ks) else None

    def _song_shown(self):
        """The song the tablet's frame is in (Clips page: its tracks), -1 without songs."""
        k = self._song_at_track(self._tc_t0 if self._page == PAGE_TRACK_CLIPS else self._clip_track_offset)
        return -1 if k is None else k

    def _song_frame_rows(self):
        """Scenes / Sections in songs mode: (first, last) row of the frame's song, else None."""
        if self._page not in CLIP_PAGES:
            return None
        k = self._song_at_track(self._clip_track_offset)
        return None if k is None else self._song_rows(k, self._page == PAGE_SECTIONS)

    def _frame_h(self):
        """(13 Dec, SeihQN: "the square never spans two songs") Scenes / Sections: the square's height - its rows (4, 3 with the Main
        row), clipped to the rows its song has left from the square's top (a song shorter than the square: a shorter square; the
        knobs below it do nothing, see _row_entry). Without songs / other pages: the full height."""
        n = self._rows_n()
        span = self._song_frame_rows()
        if span is None:
            return n
        return max(1, min(n, span[1] - self._clip_scene_offset + 1))

    def _tc_h(self):
        """(13 Dec) Clips page: its window's height (3 / 4 rows), clipped to its song's last scene (see _tc_slot_index)."""
        n = self._tc_n() // TC_COLS
        k = self._song_at_track(self._tc_t0)
        if k is None:
            return n
        return max(1, min(n, self._songs()[k]["s1"] - self._tc_offset + 1))

    def _song_clamp_frame(self):
        """Scenes / Sections: the frame inside the song of its first track. False without songs."""
        k = self._song_at_track(self._clip_track_offset)
        if k is None:
            return False
        mem = self._songs()[k]["tracks"]
        self._clip_track_offset = mem[max(0, min(self._member_pos(mem, self._clip_track_offset), len(mem) - CLIP_TRACKS))]
        lo, hi = self._song_rows(k, self._page == PAGE_SECTIONS)
        self._clip_scene_offset = max(lo, min(self._clip_scene_offset, max(lo, hi - self._rows_n() + 1)))
        return True

    def _song_enter_scene(self, position):
        """The frame goes to the song of scene `position` (same column in it) - the overview's zoom back in."""
        k = self._song_at_scene(position)
        if k is None or not self._songs()[k]["tracks"]:
            return
        cur = self._song_at_track(self._clip_track_offset)
        if cur == k:
            return
        i0 = self._member_pos(self._songs()[cur]["tracks"], self._clip_track_offset) if cur is not None else 0
        mem = self._songs()[k]["tracks"]
        self._clip_track_offset = mem[max(0, min(i0, len(mem) - CLIP_TRACKS))]

    def _song_step(self, k, i0, row, rows, cols, width, n, sections):
        """One step inside song k (window: column i0 of its tracks, top row `row`, `width` x `n`): -> (song, i0, row); past the
        song's edge the next song (down / right: its top-left; up: its bottom rows; left: its last columns), at the end: stays."""
        songs = self._songs()
        mem = songs[k]["tracks"]
        lo, hi = self._song_rows(k, sections)
        if rows:
            r = row + rows
            if lo <= r <= max(lo, hi - n + 1):
                return k, i0, r
            j = self._song_next(k, 1 if rows > 0 else -1, "scene")
            if j is None:
                return k, i0, max(lo, min(r, max(lo, hi - n + 1)))
            lo2, hi2 = self._song_rows(j, sections)
            m2 = songs[j]["tracks"]
            return j, max(0, min(i0, len(m2) - width)), lo2 if rows > 0 else max(lo2, hi2 - n + 1)
        p = i0 + cols
        if 0 <= p <= max(0, len(mem) - width):
            return k, p, row
        j = self._song_next(k, 1 if cols > 0 else -1, "track")
        if j is None:
            return k, max(0, min(p, len(mem) - width)), row
        m2 = songs[j]["tracks"]
        return j, 0 if cols > 0 else max(0, len(m2) - width), self._song_rows(j, sections)[0]

    def _song_frame_step(self, rows=0, cols=0):
        """Scenes / Sections, songs mode: the controller's step of the frame. False without songs."""
        if self._page not in CLIP_PAGES or not self._song_clamp_frame():
            return False
        k = self._song_at_track(self._clip_track_offset)
        i0 = self._member_pos(self._songs()[k]["tracks"], self._clip_track_offset)
        k, i0, row = self._song_step(k, i0, self._clip_scene_offset, rows, cols, CLIP_TRACKS, self._rows_n(),
                                     self._page == PAGE_SECTIONS)
        self._clip_track_offset = self._songs()[k]["tracks"][i0]
        self._clip_scene_offset = row
        return True

    def _tc_song_step(self, rows=0, cols=0):
        """Clips page, songs mode: a step of its window (controller / tablet up-down). False without songs."""
        k = self._song_at_track(self._tc_t0)
        if k is None:
            return False
        self._tc_clamp()
        before = (self._tc_t0, self._tc_offset)
        i0 = self._member_pos(self._songs()[k]["tracks"], self._tc_t0)
        k, i0, row = self._song_step(k, i0, self._tc_offset, rows, cols, TC_COLS, self._tc_n() // TC_COLS, False)
        self._tc_t0 = self._songs()[k]["tracks"][i0]
        self._tc_offset = row
        self._tc_clamp()
        if (self._tc_t0, self._tc_offset) != before and self._page == PAGE_TRACK_CLIPS:
            self._tc_rebuild()
        return True

    def _song_row_track(self, vi, scene, width):
        """(12 Dec) A target row (scene) in another song than track vi: the track in the row's song at vi's column (clamped to its
        last `width` columns); else vi."""
        k = self._song_at_scene(scene)
        cur = self._song_at_track(vi)
        if k is None or cur is None or k == cur or not self._songs()[k]["tracks"]:
            return vi
        i0 = self._member_pos(self._songs()[cur]["tracks"], vi)
        mem = self._songs()[k]["tracks"]
        return mem[max(0, min(i0, len(mem) - width))]

    # (13 Dec, SeihQN: "when I toggle between pages, the navigation switches positions") Clips, Scenes and Sections share one place of
    # the square: its first track (visible-track index) and its first scene. Each page used to keep its own window (Scenes / Sections
    # their rows, Clips its tracks from the selected track and its top row), so a page switch put the square elsewhere - another row,
    # column, even song. Now: leaving one of them hands its window to _pos (only if it moved there: a page clamps - Clips 4 wide,
    # a song's last rows - and an unmoved round trip keeps the place it was given); entering one sets its window from _pos (Sections:
    # the section holding that scene; its own clamps keep it inside one song and above the Main row). Other pages (Mixer, Strips,
    # Trk FX ...) leave _pos alone; the frame they show (the Scenes window) is set from it, and a move on their map moves it.
    def _pos_window(self, page):
        """The place of `page`'s window: [first track, first scene]."""
        if page == PAGE_TRACK_CLIPS:
            return [self._tc_t0, self._tc_offset]
        track = self._clip_windows[PAGE_CLIPS][1]
        if page == PAGE_SECTIONS:
            sections = self._sections()
            row = self._clip_windows[PAGE_SECTIONS][0]
            return [track, sections[max(0, min(row, len(sections) - 1))].first if sections else 0]
        return [track, self._clip_windows[PAGE_CLIPS][0]]

    def _pos_leave(self, page):
        """Leaving `page`: its window is the square's place, if it moved since the page was entered (or there is no place yet)."""
        if page not in POS_PAGES:
            return
        try:
            now = self._pos_window(page)
            seen = self.__dict__.get("_pos_in")
            if self._pos is None or seen is None or seen[0] != page or seen[1] != now:
                self._pos = list(now)
        except Exception as error:
            self.log_message(LOG_PREFIX + "square place: %r" % (error,))

    def _pos_enter(self, page):
        """Entering `page`: its window from the square's place (the page's own clamp keeps it in one song). True if set."""
        pos = self._pos
        if pos is None:
            return False
        try:
            tracks = list(self.song().visible_tracks)
            scenes = len(self.song().scenes)
            if not tracks or not scenes:
                return False
            scene = max(0, min(int(pos[1]), scenes - 1))
            if page == PAGE_TRACK_CLIPS:
                track = self._song_row_track(max(0, min(int(pos[0]), len(tracks) - 1)), scene, TC_COLS)
                self._tc_t0, self._tc_offset = track, scene
                self._tc_clamp()
                return True
            track = self._song_row_track(max(0, min(int(pos[0]), len(tracks) - 1)), scene, CLIP_TRACKS)
            self._clip_windows[PAGE_CLIPS][1] = track  # (also the frame Mixer / Strips / Trk FX show)
            if page == PAGE_SECTIONS:
                rows = [r for r, section in enumerate(self._sections()) if section.first <= scene <= section.last]
                if rows:
                    self._clip_windows[PAGE_SECTIONS][0] = rows[0]
            else:
                self._clip_windows[PAGE_CLIPS][0] = scene
            return True
        except Exception as error:
            self.log_message(LOG_PREFIX + "square place: %r" % (error,))
            return False

    def _scene_scope(self, scene):
        """A scene / section launch in songs mode: the song.tracks indices it may touch - all but the other songs' tracks.
        None: all (no songs)."""
        songs, scopes = self._songs_info()
        if len(scopes) < 2:
            return None
        try:
            first = scene.first if isinstance(scene, Section) else self._index_of(list(self.song().scenes), scene)
        except Exception:
            return None
        if first is None or first < 0:
            return None
        k = self._song_at_scene(first)
        others = set()
        for j, scope in enumerate(scopes):
            if j != k:
                others |= scope
        return set(range(len(self.song().tracks))) - others

    def _other_songs_mode(self, scene, cfg):
        """(13 Dec, SeihQN) What a full scene / section launch does to the other songs' clips: "stop" / "keep".
        For now the default for every scene (a per-scene Other songs setting can hook in here later)."""
        return OTHER_SONGS_DEFAULT

    def _stop_other_songs(self, scene, scope):
        """(13 Dec, SeihQN) Songs mode, a full scene / section launch: every clip playing or waiting on another song's tracks
        stops. Called from _scene_fire with Live's launch quantization already set to the launch's Countdown, so the stops
        land together with the scene's clips (as Empty slot = Stop does), not at the push. Returns what it stopped."""
        hit = []
        try:
            tracks = list(self.song().tracks)
            songs, scopes = self._songs_info()
            for k, own in enumerate(scopes):
                for i in sorted(own):
                    if i in scope or i >= len(tracks):
                        continue  # (the launch's own song)
                    track = tracks[i]
                    if getattr(track, "is_foldable", False):
                        continue  # a group's own slots hold no clips: its tracks are handled one by one
                    try:
                        playing = getattr(track, "playing_slot_index", -1)
                        fired = getattr(track, "fired_slot_index", -1)
                        if (playing is not None and playing >= 0) or (fired is not None and fired >= 0):
                            track.stop_all_clips()  # on the timing (Live's launch quantization, set by _scene_fire)
                            hit.append("%s (%s)" % (getattr(track, "name", "?"), songs[k]["n"] if k < len(songs) else "?"))
                    except Exception as error:
                        self.log_message(LOG_PREFIX + "other songs stop, track %s: %r" % (getattr(track, "name", "?"), error))
        except Exception as error:
            self.log_message(LOG_PREFIX + "other songs stop: %r" % (error,))
        if hit:
            text = "%s stops %d clip%s in other songs: %s" % (getattr(scene, "name", "?"), len(hit), "" if len(hit) == 1 else "s",
                                                             ", ".join(hit))
            self.log_message(LOG_PREFIX + "" + text)
            self._mv(text)
        return hit

    def _row_count(self):
        """Rows the clip frame moves over: scenes (Grid) or sections (Sections)."""
        return len(self._sections()) if self._page == PAGE_SECTIONS else len(self.song().scenes)

    def _row_scene(self, value):
        """Row value -> the scene (Grid) or the Section (Sections)."""
        return self._sections()[value] if self._page == PAGE_SECTIONS else self.song().scenes[value]

    def _track_pos(self, track):
        try:
            return list(self.song().tracks).index(track)
        except Exception:
            return -1

    def _sec_scene_map(self):
        """Scene index -> section index (Sections page: the tablet's map and play marks)."""
        out = {}
        for k, section in enumerate(self._sections()):
            for s in range(section.first, section.last + 1):
                out[s] = k
        return out

    def _sec_pick_turn(self, index, value):
        """(2 Dec) Sections: push + turn on a pool tile = pick the pool's next / previous clip (starts with a push)."""
        kind, target = self._clip_target(index)
        tracks = self._clip_tracks()
        column = self._clip_cell(index)[1]
        row_kind, value_ = self._row_entry(index // 4)
        if kind != "slot" or row_kind != "scene" or column >= len(tracks):
            return
        d = self._sb_step(index, value)
        if not d:
            return
        section = self._sections()[value_]
        slot = section.step(self._track_pos(tracks[column]), d)
        if slot is not None and slot.has_clip:
            self.show_message(MSG_PREFIX + "%s / %s: next %s" % (section.name, tracks[column].name, slot.clip.name))
        self._refresh_clips()

    def _clip_slot_index(self, index):
        """Clips page: the scene (= slot) number of the clip cell at push `index`, or None."""
        if self._page == PAGE_SECTIONS:  # the pool's clip shown on the knob: its own scene
            try:
                kind, target = self._clip_target(index)
                tracks = self._clip_tracks()
                column = self._clip_cell(index)[1]
                if kind != "slot" or column >= len(tracks):
                    return None
                return list(tracks[column].clip_slots).index(target)
            except Exception:
                return None
        try:
            kind, value = self._row_entry(index // 4)
            return value if kind == "scene" else None
        except Exception:
            return None

    @staticmethod
    def _clip_cell(index):
        """Push index -> (row, column): row 0-3 = scene, column 0-2 = track,
        column 3 = scene button (on the right, like Live's Session View)."""
        return index // 4, index % 4

    def _row_entry(self, row):
        """Shown row 0-3 -> ("scene", scene index) or (None, None) past the last scene."""
        s = self._clip_scene_offset + row
        if not 0 <= s < self._row_count():
            return (None, None)
        span = self._song_frame_rows()  # (12 Dec) songs: nothing past the song's last row
        if span is not None and not span[0] <= s <= span[1]:
            return (None, None)
        return ("scene", s)

    def _scene_index(self, index):
        """The scene number (0 = first) a push belongs to, or -1."""
        kind, value = self._row_entry(index // 4)
        if kind == "scene" and self._page == PAGE_SECTIONS:
            return self._sections()[value].first  # (2 Dec) a section is numbered by its first scene
        return value if kind == "scene" else -1

    def _first_scene(self):
        shown = [v for k, v in (self._row_entry(r) for r in range(self._rows_n())) if k == "scene"]
        return shown[0] if shown else max(0, self._clip_scene_offset)

    def _clip_scenes(self):
        scenes = self._sections() if self._page == PAGE_SECTIONS else list(self.song().scenes)
        return [scenes[v] for k, v in (self._row_entry(r) for r in range(self._rows_n())) if k == "scene"]

    def _clip_tracks(self):
        tracks = list(self.song().visible_tracks)
        k = self._song_at_track(self._clip_track_offset) if self._page in CLIP_PAGES else None
        if k is not None:  # (12 Dec) songs: the song's own tracks only (never its group / marker track, nor the next song's)
            mem = self._songs()[k]["tracks"]
            i0 = self._member_pos(mem, self._clip_track_offset)
            return [tracks[j] for j in mem[i0:i0 + CLIP_TRACKS] if j < len(tracks)]
        return tracks[self._clip_track_offset:self._clip_track_offset + CLIP_TRACKS]

    def _clip_target(self, index):
        """What the push at `index` is: ("scene", scene), ("slot", slot) or (None, None)."""
        column = self._clip_cell(index)[1]
        kind, value = self._row_entry(index // 4)
        tracks = self._clip_tracks()
        label_column = column == CLIP_SCENE_COLUMN
        if kind != "scene":
            return None, None
        scene = self._row_scene(value)
        if label_column:
            return "scene", scene
        if column == CLIP_SCENE_COLUMN or column >= len(tracks):
            return None, None
        if self._is_grp(tracks[column]):
            return "group", (tracks[column], value)  # (13 Dec) a group column: the group's launch button in this row
        if self._page == PAGE_SECTIONS:  # (2 Dec) a clip pool: the clip it shows (playing, else the next to start)
            i = self._track_pos(tracks[column])
            slot = scene.slot(i) if i >= 0 else None
            return ("slot", slot) if slot is not None else (None, None)
        slots = tracks[column].clip_slots
        return ("slot", slots[value]) if value < len(slots) else (None, None)

    @staticmethod
    def _block_offset(offset, step, count):
        """Snap to whole blocks of `step` (0, step, 2*step...), within `count` items."""
        last = max(0, (count - 1) // step * step)
        return max(0, min(offset // step * step, last))

    def _clamp_clip_offsets(self):
        song = self.song()
        if self._page in CLIP_PAGES and self._song_clamp_frame():
            return  # (12 Dec) songs: inside one song
        # Scenes one at a time; tracks in whole blocks of 3 (a last, partial block shows its empty columns dark).
        self._clip_scene_offset = max(0, min(self._clip_scene_offset, self._row_count() - self._rows_n()))
        if CLIP_TRACK_STEP == 1:
            # one track at a time; the window stays full (stops when the last track is in column 3)
            last = max(0, len(song.visible_tracks) - CLIP_TRACKS)
            self._clip_track_offset = max(0, min(self._clip_track_offset, last))
        else:
            self._clip_track_offset = self._block_offset(self._clip_track_offset, CLIP_TRACK_STEP, len(song.visible_tracks))

    def _update_session_box(self):
        """Live's red box around the clips window (only while the clips page shows)."""
        try:
            if self._page == PAGE_TRACK_CLIPS:
                # page 8: the 15 slots of one track
                shown = [i for i in (self._tc_slot_index(k) for k in range(self._tc_n())) if i is not None]
                if self._tc_shown_tracks() and shown:
                    self._set_session_highlight(self._tc_t0, min(shown),
                                                len(self._tc_shown_tracks()), max(shown) - min(shown) + 1, False)
                else:
                    self._set_session_highlight(-1, -1, -1, -1, False)
                return
            width, height = len(self._clip_tracks()), len(self._clip_scenes())
            if self._page == PAGE_SECTIONS and width and height:  # (2 Dec) the box around the shown sections' scenes
                shown = self._clip_scenes()
                self._set_session_highlight(self._clip_track_offset, shown[0].first, width,
                                            shown[-1].last - shown[0].first + 1, False)
            elif self._page in CLIP_PAGES and width and height:
                self._set_session_highlight(self._clip_track_offset, self._first_scene(),
                                            width, height, False)
            else:
                self._set_session_highlight(-1, -1, -1, -1, False)
        except Exception as error:
            self.log_message(LOG_PREFIX + "session box: %r" % (error,))

    def _refresh_clips(self):
        """(Re)attach listeners to the scenes and clip slots in the window, then redraw."""
        self._forget(self._clip_regs)
        self._clamp_clip_offsets()
        ring = Notify(self._schedule_clip_redraw)
        labels = Notify(self._draw_clip_labels)
        rebuild = Notify(self._schedule_clip_rebuild)
        try:
            for track in self._clip_tracks():
                self._observe(self._clip_regs, track, "name", labels)  # renamed track -> title
            shown = self._clip_scenes()
            if self._page == PAGE_SECTIONS:  # (2 Dec) a section: all of its scenes
                shown = [(scene, section) for section in shown for scene in section.scenes()]
            else:
                shown = [(scene, scene) for scene in shown]
            for scene, owner in shown:
                self._observe(self._clip_regs, scene, "name", labels)
                self._observe(self._clip_regs, scene, "color", ring)
                self._observe(self._clip_regs, scene, "is_triggered", ring)
                self._observe(self._clip_regs, scene, "is_triggered", Notify(self._on_scene_triggered, owner))
                for slot in scene.clip_slots:  # a scene's state depends on every track
                    self._watch_slot(self._clip_regs, slot, ring)
            for index in range(NUM_KNOBS):
                kind, slot = self._clip_target(index)
                if kind != "slot":
                    continue
                self._observe(self._clip_regs, slot, "has_clip", rebuild)  # clip added / deleted
                if slot.has_clip:
                    self._observe(self._clip_regs, slot.clip, "name", labels)
                    self._observe(self._clip_regs, slot.clip, "color", ring)
        except Exception as error:
            self.log_message(LOG_PREFIX + "could not watch the clips window: %r" % (error,))
        self._update_session_box()
        if self._page in CLIP_PAGES:
            self._redraw()

    def _draw_clip_labels(self):
        if self._page in CLIP_PAGES:
            self._draw_labels()

    def _schedule_clip_redraw(self):
        if self._page not in CLIP_PAGES or self._clip_redraw_pending:
            return
        self._clip_redraw_pending = True
        self.schedule_message(1, self._run_clip_redraw)

    def _run_clip_redraw(self):
        self._clip_redraw_pending = False
        if self._page in CLIP_PAGES:
            self._draw_all()

    def _schedule_clip_rebuild(self):
        self.schedule_message(1, self._refresh_clips)

    def _remember_playing(self, track):
        """Is a clip of this track playing? Remembers which one (Play row)."""
        try:
            index = track.playing_slot_index
        except Exception:
            return False
        if index is not None and index >= 0:
            self._last_played[self._track_number(track)] = index
            return True
        return False

    def _last_played_slot(self, track):
        index = self._last_played.get(self._track_number(track))
        try:
            if index is not None and track.clip_slots[index].has_clip:
                return index
        except Exception:
            pass
        return None

    def _play_toggle(self, track):
        """Play row: a playing track stops (quantised, as Live's stop button);
        a stopped one starts the clip it played last again."""
        if self._remember_playing(track):
            track.stop_all_clips()
            return
        index = self._last_played_slot(track)
        if index is not None:
            self._mark_fired([track.clip_slots[index]])
            track.clip_slots[index].fire()

    def _clip_push_pressed(self, index):
        """A Vol / send cell held for CLIP_SAVE_HOLD_TICKS saves its value as the
        new original (the release then does nothing)."""
        if self._clip_and_slot(index)[0] is not None:
            kind = "clip"
        elif self._grp_at(index) is not None:
            kind = "group"  # (13 Dec) a group tile: long push = save its clips' trims
        else:
            try:
                kind = self._clip_target(index)[0] if self._page in CLIP_PAGES else None
            except Exception:
                return
        if kind not in ("mixer", "send", "clip", "group"):
            return
        self._save_armed[index] = True
        token = self._hold_tokens.get(index, 0) + 1
        self._hold_tokens[index] = token
        ticks = max(1, int(round(self._setup["hold"] / 100.0)))
        self.schedule_message(ticks, Notify(self._clip_hold_check, index, token))

    def _clip_and_slot(self, index):
        """(track, slot index) of the clip on this knob (Clips / Track Clips), else (None, None)."""
        try:
            if self._page == PAGE_TRACK_CLIPS:
                if index >= self._tc_n() or self._tc_cell_track(index) is None:
                    return None, None
                track, slot_index = self._tc_cell_track(index), self._tc_slot_index(index)
            elif self._page in CLIP_PAGES:
                kind, target = self._clip_target(index)
                if kind != "slot":
                    return None, None
                tracks = self._clip_tracks()
                column = self._clip_cell(index)[1]
                if column >= len(tracks):
                    return None, None
                track, slot_index = tracks[column], self._clip_slot_index(index)
            else:
                return None, None
            if slot_index is None or not track.clip_slots[slot_index].has_clip:
                return None, None
            return track, slot_index
        except Exception:
            return None, None

    def _clip_hold_check(self, index, token):
        if token != self._hold_tokens.get(index) or not self._held[index] or self._combo_used[index]:
            return
        if (self._page not in CLIP_PAGES and self._page != PAGE_TRACK_CLIPS) or self._turned_held[index]:
            return
        cell = self._grp_at(index)
        if cell is not None:
            self._grp_trim_save(index, cell[0], cell[1])  # (13 Dec) a group tile: its clips' trims become their defaults
            return
        track, slot_index = self._clip_and_slot(index)
        if track is not None and self._knob_mode and KNOB_MODES[self._knob_mode][1][0] == "p":
            # (11 Dec) Play mode: a long push saves the clip's play mode (amber dot); the release won't launch
            self._combo_used[index] = True
            slot = track.clip_slots[slot_index]
            mode, chance = self._clip_play(track, slot_index, slot)
            self._clip_play_set(track, slot_index, slot, mode, chance, saved=True)
            self._default_saved = (index, self._page, time.time() + 1.5)
            self.show_message(MSG_PREFIX + "%s - plays %s, saved (save the Live set to keep it)" % (slot.clip.name, PLAY_MODES[mode]))
            self._mv("play %s / %s: %s saved" % (track.name, slot.clip.name, PLAY_MODES[mode]))
            self._redraw()
            return
        if track is not None:  # a clip: its volume as it is becomes its default (the release won't launch)
            self._combo_used[index] = True
            slot = track.clip_slots[slot_index]
            value = self._clip_trim(track, slot_index)
            self._lv_store(track, slot_index, value)
            self._default_saved = (index, self._page, time.time() + 1.5)  # the tablet shows it saved
            self.show_message(MSG_PREFIX + "%s - clip trim %s saved as its default (save the Live set to keep it)" % (slot.clip.name, self._trim_text(value)))
            self._draw_all() if self._page == PAGE_TRACK_CLIPS else self._draw_rings_now()

    def _save_value(self, track, position):
        """This track's volume (position 0) or send (1, 2...) as it is now becomes
        the value the resets go back to. Stored in the Live set with the track's
        snapshot, so it is kept once the set is saved."""
        try:
            params = self._mix_params(track)
            if position >= len(params):
                return
            value = float(params[position].value)
            stored = self._ensure_snapshot(track)  # no snapshot yet: a copy of the starting point
            mix, macros = stored
            mix = list(mix) + [float(p.value) for p in params[len(mix):]]  # sends added since
            mix[position] = value
            track.set_data(SNAPSHOT_KEY, [mix, macros])
            name = "volume" if position == 0 else "send " + CLIP_SEND_NAMES[(position - 1) % len(CLIP_SEND_NAMES)]
            self.log_message(LOG_PREFIX + "new original %s %s: %.3f" % (track.name, name, value))
            self.show_message(MSG_PREFIX + "%s %s saved as its default - save the Live set to keep it" % (track.name, name))
        except Exception as error:
            self.log_message(LOG_PREFIX + "could not save the value: %r" % (error,))

    def _reset_value(self, track, position):
        """One track's volume (position 0) or send (1, 2...) back to its original value."""
        targets = self._mix_target(track)
        if position < len(targets):
            param, value = targets[position]
            self.log_message(LOG_PREFIX + "reset %s %s: %.3f -> %.3f" % (track.name, getattr(param, "name", "?"), param.value, value))
            self._glide_one(param, value)

    def _clip_volume(self, index):
        """The volume a playing clip's knob controls: an audio clip's own gain,
        or (MIDI clips have none) its track's volume. Returns (kind, target,
        track) or None when the cell isn't a playing clip."""
        kind, target = self._clip_target(index)
        if kind != "slot" or not target.has_clip or not slot_playing(target):
            return None
        column = self._clip_cell(index)[1]
        tracks = self._clip_tracks()
        track = tracks[column] if column < len(tracks) else None
        if track is not None:
            return ("trim", track, self._clip_slot_index(index))  # the clip's trim
        return None

    @staticmethod
    def _rounded(text):
        """'-6.3 dB' -> '-6', '0.0 dB' -> '0', '-inf dB' -> '-inf': short, still numbers."""
        word = (text or "").strip().split(" ")[0]
        try:
            value = float(word)
        except ValueError:
            return word[:4]
        if value != value or abs(value) == float("inf"):
            return "-inf" if value < 0 else "inf"
        return str(int(round(value)))

    def _clip_volume_level(self, vol):
        """0.0-1.0 for the ring, and the text to show."""
        kind, target = vol[0], vol[1]
        if kind == "trim":
            db = self._clip_trim(target, vol[2])
            return self._trim_fraction(db), self._trim_text(db)
        if kind == "gain":
            text = getattr(target, "gain_display_string", "") or "%d%%" % int(target.gain * 100)
            return max(0.0, min(1.0, target.gain)), text
        span = (target.max - target.min) or 1.0
        try:
            text = target.str_for_value(target.value)
        except Exception:
            text = str(target)
        return max(0.0, min(1.0, (target.value - target.min) / span)), text

    def _clip_volume_turn(self, index, value):
        """Turning the knob of a playing clip changes its volume; an idle clip's knob
        sets the volume that clip will start at (launch volume)."""
        cell = self._grp_at(index)
        if cell is not None:
            self._grp_trim_turn(index, cell[0], cell[1], value)  # (13 Dec, SeihQN) a group tile: TRIM of its clips in that row
            return
        if self._knob_mode:
            try:
                kind, target = self._clip_target(index)
                tracks = self._clip_tracks()
                column = self._clip_cell(index)[1]
                if kind == "slot" and target.has_clip and column < len(tracks):
                    if KNOB_MODES[self._knob_mode][1][0] == "p":
                        self._play_turn(index, tracks[column], self._clip_slot_index(index), value)
                        return
                    self._mode_turn(tracks[column], value)
            except Exception:
                pass
            return
        try:
            vol = self._clip_volume(index)
        except Exception:
            vol = None
        if vol is None or vol[0] == "trim":
            try:
                kind, target = self._clip_target(index)
                if kind == "slot" and target.has_clip:
                    column = self._clip_cell(index)[1]
                    tracks = self._clip_tracks()
                    if column < len(tracks):
                        track = tracks[column]
                        if self._held[index]:
                            self._turned_held[index] = True  # turned while pressed: the release won't launch
                        slot_index = self._clip_slot_index(index)
                        if slot_index is not None:
                            self._lv_turn(track, slot_index, value)
                            if vol is not None:  # playing: the cell shows the trim for a moment
                                self._vol_show = (index, time.time() + CLIP_VOLUME_SHOW)
                                self._draw_rings_now()
                                self._draw_grid_screen()
            except Exception as error:
                self.log_message(LOG_PREFIX + "clip trim: %r" % (error,))
            return
        delta = (value if value < 64 else value - 128) * self._setup["vol_step"] / 1000.0
        kind, target = vol[0], vol[1]
        try:
            if kind == "gain":
                target.gain = max(0.0, min(1.0, target.gain + delta))
            else:
                span = target.max - target.min
                target.value = max(target.min, min(target.max, target.value + delta * span))
        except Exception:
            return
        self._vol_show = (index, time.time() + CLIP_VOLUME_SHOW)  # the cell shows the new volume for a moment
        self._touch(vol[2])
        self._draw_rings_now()
        self._draw_grid_screen()

    def _draw_grid_screen(self):
        """A clip-grid page's screen now: the controller draws it itself (has grid_screen), or the labels go out."""
        if self._ctl.has("grid_screen"):
            self._ctl.draw_grid()
        else:
            self._draw_labels()

    def _draw_rings_now(self):
        """Clip pages: redraw the rings that may have changed (cached: only changes go out)."""
        if RING_BATCH:
            self._draw_all()  # one message (and it waits while a screen is on its way)
            return
        for index in range(NUM_KNOBS):
            self._draw_ring(index)

    def _slot_track_muted(self, index):
        tracks = self._clip_tracks()
        column = self._clip_cell(index)[1]
        try:
            return column < len(tracks) and bool(tracks[column].mute)
        except Exception:
            return False

    def _track_marks(self, track, playing=False):
        """(3 Dec) The marks on top of a ring: mute (top), solo (sides), playing (bottom, on the beat)."""
        marks = ()
        if not self._ctl.has("ring_overlays"):
            return None
        if track is not None and getattr(track, "mute", False):
            marks += ("muted",)
        if track is not None and getattr(track, "solo", False) and self._ctl.has("ring_overlays_3"):
            marks += ("soloed",)
        if playing:
            marks += ("playing",) if self.__dict__.get("_mark_on", False) else ("playing_off",)
        return marks or None

    def _waiting_color(self, color):
        """(3 Dec) Waiting to start: the ring blinks in its own colour (on the beat)."""
        return color if self.__dict__.get("_mark_on", False) or not self.song().is_playing else RGB_DARK

    # ---------- (15 Dec, SeihQN, next build 1) the controller ring language on Scenes, Sections and Clips (RING_LANGUAGE)
    def _rl_turned(self, index):
        """A turn just now: a red / blue ring shows its trim ring for a moment."""
        until = (self.__dict__.get("_rl_turn") or {}).get(index)
        return until is not None and time.time() < until

    def _rl_turn_note(self, index):
        until = time.time() + VOLUME_SHOW_TICKS / 10.0
        self.__dict__.setdefault("_rl_turn", {})[index] = until
        self.schedule_message(VOLUME_SHOW_TICKS + 1, Notify(self._rl_turn_end, index, until))
        self._draw_ring(index)

    def _rl_turn_end(self, index, until):
        turns = self.__dict__.get("_rl_turn") or {}
        if turns.get(index) == until:
            turns.pop(index, None)
            self._draw_ring(index)

    def _rl_live(self, index, color, amount, marks=None):
        """Playing: full green on the beat (the first half of each beat), the trim ring in its colour on the off-beat."""
        if self.__dict__.get("_mark_on", False):
            return (index, MIX_RGB_PLAYING, 16383, False, marks)
        return (index, color, amount, False, marks)

    def _rl_state(self, index, track, color, amount, empty, stop, waiting, playing, dim=None):
        """One ring by the table: empty (dark / 2 + 2 faint sides), muted red, soloed blue, waiting blinks, playing
        alternates with green, stopped = the trim ring dimmed. color = the clip's (group's) own colour, full."""
        if empty:
            if stop and track is not None:
                faint = live_color_to_ring(getattr(track, "color", 0x7F7F7F), self._setup["empty_light"] / 100.0)
                return (index, faint, self._setup["ring_turn"], "sides", None)
            return (index, RGB_DARK, 0, False, None)
        held_in = track is not None and (getattr(track, "mute", False) or getattr(track, "solo", False))
        if held_in and not self._rl_turned(index):
            return (index, MIX_RGB_MUTE if getattr(track, "mute", False) else RING_SOLO, 16383, False, None)
        dim = dim if dim is not None else tuple(int(round(c * SCENE_DIM)) for c in color)
        if waiting:
            return (index, self._waiting_color(color), 16383, False, None)
        if playing:
            if held_in:
                return (index, color, amount, False, None)  # turned while red / blue: the trim ring, steady
            return self._rl_live(index, color, amount)
        return (index, dim, amount, False, None)

    def _rl_slot(self, index, track, slot, row):
        if slot is None:
            return (index, RGB_DARK, 0, False, None)
        if not slot.has_clip:
            return self._rl_state(index, track, RGB_DARK, 0, True, getattr(slot, "has_stop_button", True), False, False)
        level = 1.0
        if track is not None and row is not None and row >= 0:
            try:
                level = self._trim_fraction(self._clip_trim(track, row))
            except Exception:
                level = 1.0
        return self._rl_state(index, track, live_color_to_ring(slot.clip.color), max(ONE_LED, int(level * 16383)), False, False,
                              slot_triggered(slot), slot_playing(slot), live_color_to_ring(slot.clip.color, SCENE_DIM))

    def _rl_grp(self, index, group, value, page=None):
        clips, playing, waiting, n = self._grp_state(group, value, page)
        if not clips:
            return self._rl_state(index, group, RGB_DARK, 0, True, True, False, False)  # a group's empty row: its stop button
        trim = self._grp_trim(group, value, page)
        level = self._trim_fraction(trim[0]) if trim is not None else 1.0
        return self._rl_state(index, group, live_color_to_ring(getattr(group, "color", 0x7F7F7F)), max(ONE_LED, int(level * 16383)),
                              False, False, waiting > 0, playing > 0, live_color_to_ring(getattr(group, "color", 0x7F7F7F), SCENE_DIM))

    def _rl_scene(self, index, scene):
        """A scene / section: its own colour; waiting blinks, playing alternates with full green; an A / B swap: marked."""
        marks = ("swap",) if SCENE_SWAP and self._swap_has(scene) else None
        clips = [s for s in scene.clip_slots if s.has_clip]
        if getattr(scene, "is_triggered", False) or any(slot_triggered(s) for s in clips):
            return (index, self._waiting_color(live_color_to_ring(scene.color)), 16383, False, marks)
        if self._scene_playing(scene):
            return self._rl_live(index, live_color_to_ring(scene.color), 16383, marks)
        return (index, self._scene_color(scene), 16383, False, marks)

    def _rl_row(self, track, slot):
        try:
            return list(track.clip_slots).index(slot)
        except Exception:
            return None

    def _rl_clip(self, index):
        """Scenes / Sections: the ring of a scene, group or clip tile."""
        kind, target = self._clip_target(index)
        if kind == "scene":
            return self._rl_scene(index, target)
        if kind == "group":
            return self._rl_grp(index, target[0], target[1])
        if kind == "slot":
            tracks = self._clip_tracks()
            column = self._clip_cell(index)[1]
            track = tracks[column] if column < len(tracks) else None
            return self._rl_slot(index, track, target, self._clip_slot_index(index) if track is not None else None)
        return (index, RGB_DARK, 0, False, None)

    def _rl_tc(self, index):
        """Clips: as on Scenes."""
        cell = self._tc_grp_cell(index)
        if cell is not None:
            return self._rl_grp(index, cell[0], cell[1])
        track, slot = self._tc_cell_track(index), self._tc_slot(index)
        if slot is not None and slot.has_clip and getattr(slot.clip, "is_recording", False):
            return (index, RING_RECORDING, 16383, False, None)
        if slot is not None and not slot.has_clip and track is None:
            return (index, RGB_DARK, 0, False, None)
        return self._rl_slot(index, track, slot, self._tc_slot_index(index))

    def _clip_ring_state(self, index):
        """E16 Live v31: a clip of a muted track keeps its ring, with the 2 LEDs
        on the left and the 2 on the right red on top."""
        if self._sb is not None:
            return self._sb_ring(index)
        if RING_LANGUAGE:
            return self._rl_clip(index)  # (15 Dec, 1) the ring language
        state = self._clip_ring_base(index)
        if not (self._ctl.has("ring_overlays") and CLIP_SHOW_MUTE):
            return state
        kind, target = self._clip_target(index)
        marks = None
        if kind == "slot" and target.has_clip:
            tracks = self._clip_tracks()
            column = self._clip_cell(index)[1]
            track = tracks[column] if column < len(tracks) else None
            marks = self._track_marks(track, slot_playing(target))
        elif kind == "scene":
            marks = self._track_marks(None, self._scene_playing(target))  # (3 Dec) a playing scene / section: the bottom mark
        elif kind == "group":
            marks = self._track_marks(target[0], self._grp_state(target[0], target[1])[1] > 0)  # (13 Dec) a member plays in this row
        return tuple(state[:4]) + (marks,)

    def _clip_ring_base(self, index):
        kind, target = self._clip_target(index)
        if kind == "scene":
            return (index, self._scene_color(target), 16383, False)
        if kind == "group":
            return self._grp_ring(index, target[0], target[1])
        if kind == "slot" and not target.has_clip and CLIP_EMPTY_PATTERNS:
            # E16 Live v30: a square for a slot with a stop button, a cross hair for an empty one
            stop = getattr(target, "has_stop_button", True)
            color = RING_PATTERN_COLOR
            tracks = self._clip_tracks()
            column = self._clip_cell(index)[1]
            if column < len(tracks):
                color = live_color_to_ring(getattr(tracks[column], "color", 0x7F7F7F), self._setup["empty_light"] / 100.0)  # the track's colour, dimmed
            return (index, color, self._setup["ring_turn"], "box" if stop else "cross")  # (turn: redrawn when it changes)
        if kind != "slot" or not target.has_clip:
            return (index, RGB_DARK, 0, False)  # empty slot (or nothing there)
        if CLIP_SHOW_MUTE and self._slot_track_muted(index) and not self._ctl.has("ring_overlays"):
            # the track is muted: its clips are red (a push unmutes it);
            # a playing clip still shows its volume
            try:
                level = self._clip_volume_level(self._clip_volume(index))[0] if slot_playing(target) else 1.0
            except Exception:
                level = 1.0
            return (index, MIX_RGB_MUTE, max(ONE_LED, int(level * 16383)), False)
        if slot_triggered(target):  # (3 Dec) waiting: its own colour, blinking
            return (index, self._waiting_color(live_color_to_ring(target.clip.color)), 16383, False)
        if slot_playing(target):
            # a playing clip's ring shows its volume (the knob changes it); (3 Dec) in its own colour, full brightness
            color = live_color_to_ring(target.clip.color) if RING_OWNER_COLOURS else RING_PLAYING
            try:
                level = self._clip_volume_level(self._clip_volume(index))[0]
                return (index, color, max(ONE_LED, int(level * 16383)), False)
            except Exception:
                return (index, color, 16383, False)
        return (index, live_color_to_ring(target.clip.color, SCENE_DIM), 16383, False)

    def _clip_labels(self):
        labels = []
        for index in range(NUM_KNOBS):
            try:
                kind, target = self._clip_target(index)
                if kind == "scene":
                    name = (target.name or "").strip()
                    labels.append(param_label(name) if name else str(self._scene_index(index) + 1))
                elif kind == "slot" and target.has_clip:
                    labels.append(param_label((target.clip.name or "").strip()))
                elif kind == "group":
                    labels.append(param_label((target[0].name or "").strip()))  # (13 Dec) a group tile: the group's name
                else:
                    labels.append("")
            except Exception:
                labels.append("")
        return labels

    def _clips_position(self):
        tracks = len(self._clip_tracks())
        scenes = len(self._clip_scenes())
        if not tracks or not self.song().scenes:
            return "NO CLIPS"
        if not scenes:
            t0 = self._clip_track_offset + 1
            return "T%d-%d mixer" % (t0, t0 + tracks - 1)
        t0, s0 = self._clip_track_offset + 1, self._first_scene() + 1
        if self._page == PAGE_SECTIONS:
            return "T%d-%d Sec%d-%d" % (t0, t0 + tracks - 1, s0, s0 + scenes - 1)
        return "T%d-%d S%d-%d" % (t0, t0 + tracks - 1, s0, s0 + scenes - 1)

    def _clips_title(self):
        """Track names above their columns. Measured on the E16: in remote mode
        the title shows 15 characters, centred, and those 15 span the 4 label
        columns roughly; measured best starts: characters 1, 5 and 10.
        The E16 font is proportional and centres the line, so the gaps are
        filled with full-width characters (CLIPS_TITLE_FILL) and the last
        character is an end mark: the line is always full width, so it starts
        at the far left like a 15-digit test line does."""
        tracks = self._clip_tracks()
        if not tracks or not self._clip_scenes():
            return self._clips_position()
        width = CLIPS_TITLE_LETTERS
        line = [CLIPS_TITLE_FILL] * TITLE_CHARS
        for column in range(CLIP_TRACKS):
            if column >= len(tracks):
                continue
            try:
                name = track_label(tracks[column].name).replace(" ", "")[:width] or "?"
            except Exception:
                name = "?"
            start = CLIPS_TITLE_COLUMNS[column]
            for i, char in enumerate(name):
                if start + i < TITLE_CHARS - 1:
                    line[start + i] = char
        if CLIPS_TITLE_END:
            line[TITLE_CHARS - 1] = CLIPS_TITLE_END
        return "".join(line)

    def _clip_push(self, index):
        """Launch a scene or clip; push it again while it plays to stop it."""
        kind, target = self._clip_target(index)
        if kind == "slot":
            tracks = self._clip_tracks()
            column = self._clip_cell(index)[1]
            if column < len(tracks):
                self._touch(tracks[column])
                if CLIP_SHOW_MUTE and target.has_clip and tracks[column].mute:
                    # a clip of a muted track: the push unmutes the track
                    # (the clip keeps playing or stays stopped)
                    tracks[column].mute = False
                    self._last_stop = None
                    self.show_message(MSG_PREFIX + "unmute %s" % tracks[column].name)
                    self._draw_rings_now()
                    self._draw_grid_screen()
                    return
        now = time.time()
        double = self._last_stop is not None and self._last_stop[0] == index and now - self._last_stop[1] < self._setup["double"] / 1000.0
        self._last_stop = None
        if kind == "scene":
            self._scene_tap(index, target)  # push = fire with its launch settings, double push = stop
            return
        if kind == "group":
            self._grp_tap(index, target[0], target[1])  # (13 Dec) push = launch the group's row, double push = stop the group
            return
        if double and kind in ("scene", "slot"):
            # Second click right after a stop: launch again. A playing clip or scene
            # restarts from the beginning (on the launch quantisation) and the
            # pending stop is cancelled.
            if kind == "slot":
                self._launch_note(target, "restart", self._push_track(index))
            if kind == "slot" and self._page == PAGE_SECTIONS and target.has_clip:
                self._sec_clip_launch(index, target)  # (3 Dec) a pool's clip: its section's launch settings
            else:
                self._mark_fired(list(getattr(target, "clip_slots", None) or [target]))
                target.fire()
            if kind == "scene":
                self._scene_launched(target)
            self.show_message(MSG_PREFIX + "restart %s" % (target.name if kind == "scene" else (target.clip.name if target.has_clip else "")))
            return
        if kind == "scene":
            if self._scene_playing(target):
                self._last_stop = (index, now)
                for slot in target.clip_slots:
                    if slot.has_clip and (slot_playing(slot) or slot_triggered(slot)):
                        slot.stop()
                self.show_message(MSG_PREFIX + "stop scene %s" % target.name)
            else:
                self._mark_fired(list(getattr(target, "clip_slots", None) or [target]))
                target.fire()
                self._scene_launched(target)
                self.show_message(MSG_PREFIX + "launch scene %s" % target.name)
        elif kind == "slot":
            if target.has_clip and (slot_playing(target) or slot_triggered(target)):
                self._last_stop = (index, now)
                self._launch_note(target, "stop", self._push_track(index))
                target.stop()
            elif self._page == PAGE_SECTIONS and target.has_clip:
                self._launch_note(target, "launch (pool)", self._push_track(index))
                self._sec_clip_launch(index, target)  # (3 Dec) a pool's clip: its section's launch settings
            else:
                self._launch_note(target, "launch" if target.has_clip else "stop track (empty slot)", self._push_track(index))
                self._mark_fired(list(getattr(target, "clip_slots", None) or [target]))
                target.fire()  # an empty slot with a stop button stops the track
                if target.has_clip:
                    self._clock_join(target)  # (6 Dec) into the running scene's / section's clock
                    try:
                        self.song().view.highlighted_clip_slot = target  # select it, like a mouse click
                    except Exception:
                        pass

    def _sec_clip_launch(self, index, slot):
        """(3 Dec) Sections: a pool tile's push starts its clip with the section's launch settings - Countdown,
        Legato (Phrase: joins the playing phrase, the track's Sync decides) - only this clip (no Empty / Clip start / FX)."""
        try:
            section = self._row_scene(self._row_entry(index // 4)[1])
            cfg = self._scene_cfg(section)
            if CLOCK_SELECTOR:
                cfg = dict(cfg, legato=2)  # (15 Dec) the Sections page: always the section clock
            quant = SCENE_QUANTS[cfg["quant"]][1]
            if quant is not None and quant < 0:
                self._scene_wait_fire(section, cfg, -quant, [slot], False)
            else:
                self._scene_fire(section, cfg, quant, [slot], others=False)
            self.show_message(MSG_PREFIX + "%s / %s (%s)" % (section.name, slot.clip.name, self._scene_cfg_text("quant", cfg["quant"])))
        except Exception as error:
            self.log_message(LOG_PREFIX + "pool launch: %r" % (error,))
            self._mark_fired([slot])
            slot.fire()

    def _clip_scroll(self, index, value):
        if index not in self._clip_scroll_acc:
            return
        self._ctl.scrolling()  # (E16 hybrid screen test: no strip while scrolling)
        if self._held[index]:
            self._turned_held[index] = True  # turned while pressed: the release won't launch
        d = 1 if value < 64 else -1
        acc = self._clip_scroll_acc[index]
        self._clip_scroll_acc[index] = (acc if acc * d > 0 else 0) + d  # reversing starts fresh
        clicks = self._setup["scene_clicks" if index == CLIP_SCENE_KNOB else "track_clicks"] if self._ctl.has("detent_turns") else self._scroll_steps()
        if abs(self._clip_scroll_acc[index]) < clicks:
            return
        step = 1 if self._clip_scroll_acc[index] > 0 else -1
        self._clip_scroll_acc[index] = 0
        before = (self._clip_scene_offset, self._clip_track_offset)
        if self._song_frame_step(rows=step if index == CLIP_SCENE_KNOB else 0, cols=0 if index == CLIP_SCENE_KNOB else step):
            pass  # (12 Dec) songs: steps inside the song; past its edge, the next song
        elif index == CLIP_SCENE_KNOB:
            self._clip_scene_offset += step  # turn right = down through the scenes, one at a time
        else:
            self._clip_track_offset += step * CLIP_TRACK_STEP  # turn right = tracks to the right
        self._clamp_clip_offsets()
        if (self._clip_scene_offset, self._clip_track_offset) != before:
            self._refresh_clips()
            self.show_message(MSG_PREFIX + "clips %s" % self._clips_position())  # position in Live's status bar

    # ------------------------------------------------------------------ navigation knobs (mixer, device)

    def _nav_turn(self, index, value):
        """Mixer: knob 15 = the next / previous 14 tracks. Device: knob 15 =
        previous / next device, knob 16 = previous / next bank."""
        if self._page == PAGE_MIXER:
            wanted = (NAV_LR_KNOB,)
        else:
            wanted = (DEVICE_KNOB, BANK_KNOB)
        if index not in wanted:
            return
        if self._held[index]:
            self._turned_held[index] = True
        d = 1 if value < 64 else -1
        acc = self._nav_acc.get(index, 0)
        acc = (acc if acc * d > 0 else 0) + d  # reversing starts fresh
        if abs(acc) < self._scroll_steps():
            self._nav_acc[index] = acc
            return
        self._nav_acc[index] = 0
        if self._page == PAGE_MIXER and self._mix_song_step(d):
            return  # (13 Dec, SeihQN) Mixer per song: the next / previous song, as the tablet's swipe
        if self._page == PAGE_MIXER and self._songs():
            return  # (at the first / last song: nothing)
        if self._page == PAGE_MIXER:
            count = len(self.song().visible_tracks)
            new_offset = self._mixer_offset + d * MIXER_TRACKS
            if MIXER_FOLLOWS_FRAME:
                new_offset = max(0, min(count - 1, new_offset))
                if new_offset != self._mixer_offset:
                    self._clip_track_offset = new_offset  # moves the clip frame too (one position)
                    self._clamp_clip_offsets()
            if 0 <= new_offset < count and new_offset != self._mixer_offset:
                self._mixer_offset = new_offset
                self._refresh_mixer()
                self.show_message(MSG_PREFIX + "mixer tracks %d-%d" % (new_offset + 1, min(new_offset + MIXER_TRACKS, count)))
        elif index == DEVICE_KNOB:
            self._step_device(d)  # the selected-device listener moves the page
        else:
            self._change_bank(d)

    # ------------------------------------------------------------------ page 8: track clips

    def _tc_tracks(self):
        try:
            return list(self.song().visible_tracks)
        except Exception:
            return []

    def _tc_col_track(self, column):
        tracks = self._tc_tracks()
        k = self._song_at_track(self._tc_t0)
        if k is not None:  # (12 Dec) songs: the song's own tracks only
            mem = self._songs()[k]["tracks"]
            p = self._member_pos(mem, self._tc_t0) + column
            j = mem[p] if 0 <= column < TC_COLS and 0 <= p < len(mem) else None
            return tracks[j] if j is not None and j < len(tracks) else None
        i = self._tc_t0 + column
        return tracks[i] if 0 <= i < len(tracks) and 0 <= column < TC_COLS else None

    def _tc_shown_tracks(self):
        return [t for t in (self._tc_col_track(c) for c in range(TC_COLS)) if t is not None]

    @staticmethod
    def _tc_clips_of(track):
        """A track's slot numbers that hold a clip, from the top: its knobs, row by row."""
        try:
            return [i for i, slot in enumerate(track.clip_slots) if slot.has_clip]
        except Exception:
            return []

    def _tc_cell_track(self, index):
        """The track in knob `index`'s column."""
        if index is None or not 0 <= index < self._tc_n():
            return None
        return self._tc_col_track(index % TC_COLS)

    def _tc_rows(self):
        """(12 Dec, SeihQN) Clips page: the clips in their Live positions (row = scene), as Grid / Sections: one row per scene."""
        try:
            return len(self.song().scenes)
        except Exception:
            return 0

    def _tc_slot_index(self, index):
        """The slot number (= scene) on knob `index`, or None: the clip's own place in Live (12 Dec; was: only the slots with a clip,
        packed from the top)."""
        track = self._tc_cell_track(index)
        if track is None:
            return None
        position = self._tc_offset + index // TC_COLS
        k = self._song_at_track(self._tc_t0)
        if k is not None and not self._songs()[k]["s0"] <= position <= self._songs()[k]["s1"]:
            return None  # (12 Dec) songs: nothing past the song's scenes
        try:
            return position if 0 <= position < len(track.clip_slots) else None
        except Exception:
            return None

    # (12 Dec, SeihQN: "each clip lives on its own") a clip launched on the Clips page starts from the top on Live's quantization and
    # keeps its own clock: no lining up, the clock check leaves it alone, it is no reference for a clock - while it plays
    def _tc_own_set(self, track, number):
        self.__dict__.setdefault("_tc_own", {})[track] = number

    def _tc_is_own(self, track, k):
        own = self.__dict__.get("_tc_own") or {}
        if track not in own:
            return False
        number = own[track]
        if number == k:
            return True
        try:  # the track plays another clip now (and ours isn't waiting to start): no longer on its own clock
            if k is not None and k >= 0 and not slot_triggered(track.clip_slots[number]):
                own.pop(track, None)
        except Exception:
            own.pop(track, None)
        return False

    def _tc_slot(self, index):
        number = self._tc_slot_index(index)
        if number is None:
            return None
        try:
            return self._tc_cell_track(index).clip_slots[number]
        except Exception:
            return None

    def _tc_clamp(self):
        tracks = self._tc_tracks()
        k = self._song_at_track(self._tc_t0)
        if k is not None:  # (12 Dec) songs: inside one song
            x = self._songs()[k]
            mem = x["tracks"]
            self._tc_t0 = mem[max(0, min(self._member_pos(mem, self._tc_t0), len(mem) - TC_COLS))]
            self._tc_track = self._tc_col_track(0)
            rows = self._tc_n() // TC_COLS
            self._tc_offset = max(x["s0"], min(self._tc_offset, max(x["s0"], x["s1"] - rows + 1)))
            return
        self._tc_t0 = max(0, min(self._tc_t0, max(0, len(tracks) - TC_COLS)))
        self._tc_track = self._tc_col_track(0)
        rows = self._tc_n() // TC_COLS
        self._tc_offset = max(0, min(self._tc_offset, max(0, self._tc_rows() - rows)))

    def _tc_show_track(self, track):
        """Bring `track` into the 4 columns (it stays where it is if it already shows)."""
        tracks = self._tc_tracks()
        if track not in tracks:
            self._tc_clamp()
            return
        i = tracks.index(track)
        k = self._song_at_track(i)
        if k is not None:  # (12 Dec) songs: its song's columns (another song: that song, from its top)
            mem = self._songs()[k]["tracks"]
            p = self._member_pos(mem, i)
            if k != self._song_at_track(self._tc_t0):
                self._tc_t0 = mem[max(0, min(p, len(mem) - TC_COLS))]
                self._tc_offset = self._songs()[k]["s0"]
            else:
                q = self._member_pos(mem, self._tc_t0)
                q = p if p < q else p - TC_COLS + 1 if p >= q + TC_COLS else q
                self._tc_t0 = mem[max(0, q)]
            self._tc_clamp()
            return
        if i < self._tc_t0:
            self._tc_t0 = i
        elif i >= self._tc_t0 + TC_COLS:
            self._tc_t0 = i - TC_COLS + 1
        self._tc_clamp()

    def _tc_goto(self, t0=None, offset=None):
        """The tablet / controller: show tracks from t0, clip rows from offset."""
        before = (self._tc_t0, self._tc_offset)
        if t0 is not None:
            self._tc_t0 = int(t0)
        if offset is not None:
            self._tc_offset = int(offset)
            if t0 is None:
                self._tc_t0 = self._song_row_track(self._tc_t0, int(offset), TC_COLS)  # (12 Dec) a row in another song: that song
        self._tc_clamp()
        if (self._tc_t0, self._tc_offset) != before and self._page == PAGE_TRACK_CLIPS:
            self._tc_rebuild()

    def _tc_rebuild(self):
        """(Re)attach listeners to the 4 shown tracks and their clips, then redraw."""
        self._forget(self._tc_regs)
        if self._page != PAGE_TRACK_CLIPS:
            return
        self._tc_clamp()
        ring = Notify(self._schedule_tc_redraw)
        labels = Notify(self._draw_labels, PAGE_TRACK_CLIPS)
        rebuild = Notify(self._schedule_tc_rebuild)
        shown = [self._tc_slot(index) for index in range(self._tc_n())]
        for track in self._tc_shown_tracks():
            try:
                self._observe(self._tc_regs, track, "name", labels)
                self._observe(self._tc_regs, track, "color", ring)
                self._observe(self._tc_regs, track, "mute", ring)
                try:
                    self._observe(self._tc_regs, track, "solo", ring)
                except Exception:
                    pass
                for slot in track.clip_slots:
                    if slot in shown:
                        self._watch_slot(self._tc_regs, slot, ring, rebuild)
                    else:
                        self._observe(self._tc_regs, slot, "has_clip", rebuild)  # a clip added / deleted elsewhere
            except Exception as error:
                self.log_message(LOG_PREFIX + "could not watch the clips: %r" % (error,))
        for slot in shown:
            if slot is None or not slot.has_clip:
                continue
            try:
                self._observe(self._tc_regs, slot.clip, "name", labels)
                self._observe(self._tc_regs, slot.clip, "color", ring)
                try:
                    self._observe(self._tc_regs, slot.clip, "is_recording", ring)
                except Exception:
                    pass
            except Exception:
                pass
        self._update_session_box()
        self._redraw()

    def _schedule_tc_rebuild(self):
        self.schedule_message(1, self._tc_rebuild)

    def _schedule_tc_redraw(self):
        """Collapse the burst of clip events at a launch into one redraw, next tick."""
        if self._page != PAGE_TRACK_CLIPS or self._tc_redraw_pending:
            return
        self._tc_redraw_pending = True
        self.schedule_message(1, self._run_tc_redraw)

    def _run_tc_redraw(self):
        self._tc_redraw_pending = False
        if self._page == PAGE_TRACK_CLIPS:
            self._draw_all()
            if self._ctl.has("clips_screen"):
                self._ctl.draw_clips()  # playing / launched changed

    def _tc_ring_state(self, index):
        """As on page 2: muted / soloed marks on top of a clip (E16 Live v31 / v33)."""
        if RING_LANGUAGE:
            return self._rl_tc(index)  # (15 Dec, 1) the ring language
        state = self._tc_ring_base(index)
        track = self._tc_cell_track(index)
        cell = self._tc_grp_cell(index)
        if cell is not None and self._ctl.has("ring_overlays") and CLIP_SHOW_MUTE:
            return tuple(state[:4]) + (self._track_marks(track, self._grp_state(cell[0], cell[1])[1] > 0),)
        slot = self._tc_slot(index)
        if track is None or slot is None or not slot.has_clip or not (self._ctl.has("ring_overlays") and CLIP_SHOW_MUTE):
            return state
        return tuple(state[:4]) + (self._track_marks(track, slot_playing(slot)),)

    def _tc_scene_color(self, index, slot, brightness):
        """(12 Dec, SeihQN) A clip on the Clips page shows its own colour in Live, as on Scenes (was: its scene's colour)."""
        return live_color_to_ring(slot.clip.color, brightness)

    def _tc_ring_base(self, index):
        track = self._tc_cell_track(index)
        cell = self._tc_grp_cell(index)
        if cell is not None:
            return self._grp_ring(index, cell[0], cell[1])  # (13 Dec)
        slot = self._tc_slot(index)
        if slot is not None and not slot.has_clip and CLIP_EMPTY_PATTERNS and track is not None:
            # (12 Dec) an empty place as on Scenes: a square where Live has a stop button, a cross hair where not; the track's colour, dimmed
            stop = getattr(slot, "has_stop_button", True)
            color = live_color_to_ring(getattr(track, "color", 0x7F7F7F), self._setup["empty_light"] / 100.0)
            return (index, color, self._setup["ring_turn"], "box" if stop else "cross")
        if slot is None or not slot.has_clip:
            return (index, RGB_DARK, 0, False)  # no clip: no knob
        if getattr(slot.clip, "is_recording", False):
            return (index, RING_RECORDING, 16383, False)
        if slot_triggered(slot):
            return (index, self._waiting_color(self._tc_scene_color(index, slot, 1.0)), 16383, False)
        if slot_playing(slot):
            try:
                level = self._trim_fraction(self._clip_trim(track, self._tc_slot_index(index)))
            except Exception:
                level = 1.0
            # bright, filled up to the clip's trim (half = 0 dB); pulses with the beat
            return (index, self._tc_scene_color(index, slot, 1.0), max(ONE_LED, int(level * 16383)), False)
        return (index, self._tc_scene_color(index, slot, SCENE_DIM), 16383, False)

    def _tc_labels(self):
        labels = []
        for index in range(NUM_KNOBS):
            slot = self._tc_slot(index)
            cell = self._tc_grp_cell(index)
            try:
                if cell is not None:
                    labels.append(param_label((cell[0].name or "").strip()))  # (13 Dec) a group tile: its name
                    continue
                labels.append(param_label((slot.clip.name or "").strip()) if slot and slot.has_clip else "")
            except Exception:
                labels.append("")
        return labels

    def _tc_title(self):
        """The tracks shown ('T5-8'); with more clips than rows, also the rows ('T5-8 3-6')."""
        tracks = self._tc_shown_tracks()
        if not tracks:
            return "NO TRACK"
        title = "T%d-%d" % (self._tc_t0 + 1, self._tc_t0 + len(tracks))
        rows = self._tc_n() // TC_COLS
        if self._tc_rows() > rows:
            title += " %d-%d" % (self._tc_offset + 1, min(self._tc_offset + rows, self._tc_rows()))
        return title[:TITLE_CHARS]

    def _tc_push(self, index):
        """Launch a clip; push it again while it plays to stop it. An empty slot
        records on an armed track (Live's own behaviour)."""
        track = self._tc_cell_track(index)
        if track is None:
            return
        cell = self._tc_grp_cell(index)
        if cell is not None:
            self._grp_tap(index, cell[0], cell[1])  # (13 Dec) a group column: push = launch the group's row, double push = stop it
            return
        self._touch(track)
        slot = self._tc_slot(index)
        if slot is None:
            return
        if not slot.has_clip:  # (12 Dec, SeihQN) an empty place: its stop button stops the track, as on Scenes
            if getattr(slot, "has_stop_button", True):
                self._launch_note(slot, "stop track (empty slot)", track)
                self._mark_fired([slot])
                slot.fire()
            return
        if slot.has_clip and (slot_playing(slot) or slot_triggered(slot)):
            self._launch_note(slot, "stop", track)
            slot.stop()
        else:
            self._launch_note(slot, "launch (own clock)", track)
            self._mark_fired([slot])
            slot.fire()  # from the top on Live's quantization (12 Dec: the Clips page = each clip on its own clock)
            try:
                self._tc_own_set(track, list(track.clip_slots).index(slot))
            except Exception:
                pass
            if slot.has_clip:
                try:
                    self.song().view.highlighted_clip_slot = slot  # select it, like a mouse click
                except Exception:
                    pass

    def _tc_volume_turn(self, index, value):
        """Page 8: turning a clip knob changes the track's volume; that knob shows
        the value for CLIP_VOLUME_SHOW s, the playing clip's ring shows it."""
        cell = self._tc_grp_cell(index)
        if cell is not None:
            self._grp_trim_turn(index, cell[0], cell[1], value)  # (13 Dec, SeihQN) a group tile: TRIM of its clips in that row
            return
        track = self._tc_cell_track(index)
        slot = self._tc_slot(index)
        if track is None or slot is None or not slot.has_clip:
            return
        if self._knob_mode:
            if KNOB_MODES[self._knob_mode][1][0] == "p":
                self._play_turn(index, track, self._tc_slot_index(index), value)
                return
            self._mode_turn(track, value)
            return
        if self._held[index]:
            self._turned_held[index] = True  # turned while pressed: the release won't launch / stop
        self._lv_turn(track, self._tc_slot_index(index), value)  # that clip's trim (heard at once if it plays)
        if not slot_playing(slot):
            return
        self._tc_vol_show = (index, time.time() + CLIP_VOLUME_SHOW)
        self._draw_all()
        self._tc_draw()

    def _tc_volume_text(self):
        try:
            index = self._tc_vol_show[0]
            return self._trim_text(self._clip_trim(self._tc_cell_track(index), self._tc_slot_index(index)))
        except Exception:
            return ""

    def _tc_draw(self):
        if self._ctl.has("clips_screen"):
            self._ctl.draw_clips()
        else:
            self._draw_labels()


    def _tc_scroll(self, index, value):
        """Shift + knob 15: tracks left / right; Shift + knob 16: clips up / down (one at a time)."""
        if index not in self._tc_scroll_acc:
            return
        if self._held[index]:
            self._turned_held[index] = True
        d = 1 if value < 64 else -1
        acc = self._tc_scroll_acc[index]
        self._tc_scroll_acc[index] = (acc if acc * d > 0 else 0) + d
        if abs(self._tc_scroll_acc[index]) < self._scroll_steps():
            return
        self._tc_scroll_acc[index] = 0
        if self._tc_song_step(rows=d if index == TC_SCROLL_KNOB else 0, cols=0 if index == TC_SCROLL_KNOB else d):
            pass  # (12 Dec) songs: steps inside the song; past its edge, the next song
        elif index == TC_SCROLL_KNOB:
            self._tc_goto(offset=self._tc_offset + d)
        else:
            self._tc_goto(t0=self._tc_t0 + d)
        self.show_message(MSG_PREFIX + "clips %s" % self._tc_title())

    def _tc_page(self, d):
        """Clips page: one clip row up / down (tablet up / down)."""
        if not self._tc_song_step(rows=d):  # (12 Dec) songs: past the song's edge, the next song
            self._tc_goto(offset=self._tc_offset + d)

    def _tc_follow_selection(self):
        """Clips page: a track selected in Live comes into view (the columns move only if needed)."""
        if self._page != PAGE_TRACK_CLIPS:
            return
        track = self.song().view.selected_track
        before = self._tc_t0
        self._tc_show_track(track)
        if self._tc_t0 != before:
            self._tc_rebuild()

    # ------------------------------------------------------------------ pages 3 / 5: track FX, master FX

    def _touch(self, track, param=None):
        """Remember the track you last worked on (any page). A change made by
        automation that is playing back doesn't count."""
        if param is not None and getattr(param, "automation_state", 0) == 1:
            return
        if track is not None:
            self._last_touched = track

    def _fx_track_from_live(self):
        """The track you last worked on (mixer, clips, device or FX page), else
        the track of the clip selected in Live, else the selected track."""
        song = self.song()
        tracks = list(song.visible_tracks)
        candidates = [self._last_touched]
        try:
            slot = song.view.highlighted_clip_slot
            if slot is not None:
                candidates.append(slot.canonical_parent)
        except Exception:
            pass
        candidates.append(song.view.selected_track)
        for track in candidates:
            if track in tracks:
                return track
        return tracks[0] if tracks else None

    def _shown_tracks(self, page):
        """(12 Dec) The tracks a page shows on its knobs (left to right); [] for pages without tracks."""
        tracks = list(self.song().visible_tracks)
        if page == PAGE_TRACK_CLIPS:
            return self._tc_shown_tracks()
        if page in CLIP_PAGES:
            return list(self._clip_tracks())
        if page == PAGE_STRIPS:
            off = max(0, int(self.__dict__.get("_strip_offset", 0) or 0))
            return tracks[off:off + 4]
        if page == PAGE_MIXER:
            return [e.track for _, e in sorted(self._mix_slots.items()) if e and e.track is not None]
        if page in (PAGE_FX, PAGE_DEVICE):
            return [self.song().view.selected_track]
        return []

    def _fx_track_from_screen(self):
        """(12 Dec, SeihQN) Trk FX opens on a track of the screen you came from: the one you last worked on if it was there, else the
        one selected in Live if it was there, else the first one shown. A page without tracks: as before (_fx_track_from_live)."""
        shown = [t for t in (self.__dict__.get("_prev_shown") or []) if t is not None]
        if shown:
            for track in (self._last_touched, self.song().view.selected_track):
                if track in shown:
                    return track
            return shown[0]
        return self._fx_track_from_live()

    def _fx_target(self):
        return self.song().master_track if self._page == PAGE_MASTER else self._fx_track

    @staticmethod
    def _find_rack(track):
        """The track's "DJ FX" rack, else the first rack (Audio Effect / Instrument / Drum Rack)."""
        try:
            for device in track.devices:
                if is_fx_rack_name(getattr(device, "name", "")) and getattr(device, "can_have_chains", False):
                    return device
            for device in track.devices:
                if getattr(device, "can_have_chains", False) and not is_freeze_rack(device):
                    return device  # (5 Dec) never the Freeze rack on the Main track
        except Exception:
            pass
        return None

    # DJ FX helper: two things Live's macro mapping can't do by itself.
    #  - Macro 1 "Filter" is centre-open: left of the middle it drives macro 7 (map the low-pass
    #    cutoff there: 0 = open), right of it macro 8 (the high-pass: 0 = open); in the middle both 0.
    #  - Each effect is switched on only while its macro is used (FX_HELPER_DEVICES), true bypass.
    # Works for any change: controller, tablet, the mouse in Live, a recalled variation.

    def _fx_lite(self, track):
        """A neighbouring track's Track FX tiles, names and values only (shown while the tablet slides)."""
        try:
            color = getattr(track, "color", None)
            tiles = [None] * NUM_KNOBS
            rack = self._find_rack(track)
            if rack is not None:
                params = list(rack.parameters)[1:]
                mapped = getattr(rack, "macros_mapped", None)
                visible = getattr(rack, "visible_macro_count", len(params))
                variations = self._variation_count_of(rack)
                for i in range(min(FX_MACROS, visible, len(params))):
                    if i == FX_VAR_KNOB and variations > 0:
                        try:
                            v = int(rack.selected_variation_index)
                        except Exception:
                            v = -1
                        names = FX_VARIATION_NAMES if is_fx_rack_name(getattr(rack, "name", "")) else ()
                        tiles[i] = {"n": "Variation", "vsel": 1, "vc": variations, "vact": v, "vnames": list(names), "vcand": -1}  # as on the page
                    elif self._macro_shown(rack, i, mapped):
                        tiles[i] = {"kl": params[i].name, "kv": self._param_text(params[i]), "kf": self._fraction(params[i]), "c": color, "p": "reset"}
                        self._seg_marks(tiles[i], params[i])
            if rack is not None and variations > 0 and tiles[FX_VAR_KNOB] is None:  # (racks with 8 macros: the loop stops before knob 12)
                try:
                    v = int(rack.selected_variation_index)
                except Exception:
                    v = -1
                names = FX_VARIATION_NAMES if is_fx_rack_name(getattr(rack, "name", "")) else ()
                tiles[FX_VAR_KNOB] = {"n": "Variation", "vsel": 1, "vc": variations, "vact": v, "vnames": list(names), "vcand": -1}
            mixer = track.mixer_device
            tiles[12] = {"kl": "Volume", "kv": self._param_text(mixer.volume), "kf": self._fraction(mixer.volume), "c": color, "p": "reset"}
            sends = list(mixer.sends)
            for k, label in ((0, "Send A"), (1, "Send B")):
                if k < len(sends):
                    tiles[13 + k] = {"kl": label, "kv": self._param_text(sends[k]), "kf": self._fraction(sends[k]), "c": color, "p": "reset"}
            tiles[MASTER_RESET_PUSH] = dict(self._rcd_fields("fx"), p="reset", rbg=1)  # (1 Dec) the reset tile, as on the page
            return {"name": track.name, "c": color, "tiles": self._tile_names(tiles)}
        except Exception:
            return None

    def _dev_lite(self, track):
        """A neighbouring track's Device page, roughly (its selected device, first 16 parameters): shown while
        the tablet slides to it, until Live has selected it and the real tiles arrive."""
        try:
            color = getattr(track, "color", None)
            devices = self._track_devices(track)
            device = getattr(track.view, "selected_device", None)
            if device is None or device not in devices:
                device = devices[0] if devices else None
            tiles = [None] * NUM_KNOBS
            if device is not None:
                for i, param in enumerate(device_parameters(device)[:DEVICE_PARAMS]):  # the same knobs the Device page will show (first bank)
                    tiles[i] = {"kl": param.name, "kv": self._param_text(param), "kf": self._fraction(param), "c": color}
                    self._seg_marks(tiles[i], param)
                    if not getattr(param, "is_quantized", False) and getattr(param, "default_value", None) is not None:
                        tiles[i]["p"] = "reset"  # as the page: a reset where Live has a default (saved ones show after landing)
            listed = self._device_list(track)  # its device bar too (slides in with the tiles)
            devs = [[d.name, 0 if d in devices else 1, 1 if getattr(d, "is_active", True) else 0,
                     1 if getattr(d, "can_have_chains", False) else 0] for d in listed]
            return {"name": track.name, "c": color, "tiles": self._tile_names(tiles), "devs": devs,
                    "dsel": listed.index(device) if device in listed else -1}
        except Exception:
            return None

    @staticmethod
    def _macro_shown(rack, i, mapped):
        """Does macro i (0-based) get a knob on Track FX / Strips? Mapped macros do. A "DJ FX" rack:
        its Filter (macro 1) too, though nothing is mapped to it (the helper drives it), and never
        macros 7 / 8 (the low- / high-pass the helper sets from the Filter)."""
        if is_fx_rack_name(getattr(rack, "name", "")):
            if i == 0:
                return True
            if i + 1 in (FX_LP_MACRO, FX_HP_MACRO):
                return False
        return mapped is None or (i < len(mapped) and bool(mapped[i]))

    def _fxh_racks(self):
        racks = []
        for track in self.song().visible_tracks:
            try:
                for device in track.devices:
                    if is_fx_rack_name(getattr(device, "name", "")) and getattr(device, "can_have_chains", False):
                        racks.append(device)
            except Exception:
                pass
        return racks

    def _fxh_scan(self, force=False):
        now = time.time()
        if not force and now < self.__dict__.get("_fxh_next", 0):
            return
        self._fxh_next = now + FX_HELPER_SCAN_S
        racks = self._fxh_racks()
        old = self.__dict__.get("_fxh_list", [])
        same = len(old) == len(racks) and all(a == b for a, b in zip(old, racks))
        if same and not force:
            return
        regs = self.__dict__.setdefault("_fxh_regs", [])
        self._forget(regs)
        self._fxh_list = racks
        for rack in racks:
            params = list(rack.parameters)
            for k in range(1, min(7, len(params))):
                try:
                    self._observe(regs, params[k], "value", self._fxh_dirty)
                except Exception:
                    pass
        if racks:
            self._fxh_dirty()

    def _fxh_dirty(self):
        """A macro moved: apply the helper a moment later (never inside Live's notification)."""
        if self.__dict__.get("_fxh_pending"):
            return
        self._fxh_pending = True
        try:
            timer = Live.Base.Timer(callback=self._fxh_apply, interval=1, repeat=False)
            self._fxh_timer = timer  # keep it alive
            timer.start()
        except Exception:
            self.schedule_message(1, self._fxh_apply)

    @staticmethod
    def _fxh_level(param):
        span = (param.max - param.min) or 1.0
        return (param.value - param.min) / span * 127.0

    @staticmethod
    def _fxh_put(param, level):
        value = param.min + (param.max - param.min) * max(0.0, min(127.0, level)) / 127.0
        if abs(param.value - value) > 1e-6:
            param.value = value

    def _fxh_apply(self):
        self._fxh_pending = False
        for rack in list(self.__dict__.get("_fxh_list", [])):
            try:
                params = list(rack.parameters)
                levels = dict((k, self._fxh_level(params[k])) for k in range(1, min(9, len(params))))
                m1 = levels.get(1, 63.5)
                if FX_HP_MACRO < len(params):
                    self._fxh_put(params[FX_LP_MACRO], max(0.0, (63.5 - m1) / 63.5 * 127.0))
                    self._fxh_put(params[FX_HP_MACRO], max(0.0, (m1 - 63.5) / 63.5 * 127.0))
                wanted = {}
                for k, words in FX_HELPER_DEVICES.items():
                    used = abs(m1 - 63.5) > 1.0 if k == 1 else levels.get(k, 0.0) > 0.5
                    wanted[words] = used
                for chain in rack.chains:
                    for device in chain.devices:
                        name = getattr(device, "name", "").lower()
                        for words, used in wanted.items():
                            if any(w in name for w in words):
                                switch = device.parameters[0]  # "Device On"
                                target = switch.max if used else switch.min
                                if switch.value != target:
                                    switch.value = target
                                break
            except Exception as error:
                self.log_message(LOG_PREFIX + "DJ FX helper on a rack: %r" % (error,))

    def _fx_lite_bind(self):
        """(5 Dec) The Main FX rack's knobs as _fx_rebuild binds them, without listeners or drawing (for the panel beside
        the section settings while the controller stays on the settings)."""
        macros, extra, rack = [None] * FX_MACROS, dict(self._fx_extra or {}), None
        try:
            track = self.song().master_track
            rack = self._find_rack(track)
            if rack is not None:
                params = list(rack.parameters)[1:]
                visible = getattr(rack, "visible_macro_count", None)
                visible = visible if isinstance(visible, int) and visible > 0 else 8
                frz = self._mfx_bind(rack, macros)  # (5 Dec) as on the controller: Main FX view or Freeze view
                if self._variation_count_of(rack) > 0 and frz is None:
                    macros[FX_VAR_KNOB] = None
                if frz is not None:
                    rack = frz
            extra[FX_VOLUME_KNOB] = track.mixer_device.volume
        except Exception as error:
            self.log_message(LOG_PREFIX + "Main FX panel: %r" % (error,))
        return rack, macros, extra

    def _fx_rebuild(self):
        """(Re)bind the FX page to its track's rack: macros 1-12 on knobs 1-12,
        volume / sends on knobs 14-16. Only mapped macros are used."""
        self._forget(self._fx_regs)
        self._fx_macros = [None] * FX_MACROS
        self._fx_extra = {}
        self._fx_rack = None
        if self._page not in (PAGE_FX, PAGE_MASTER):
            return
        track = self._fx_target()
        if track is None:
            self._redraw()
            return
        rebuild = Notify(self._schedule_fx_rebuild)
        labels = Notify(self._draw_labels, self._page)
        rack = self._find_rack(track)
        self._fx_rack = rack
        if self._page == PAGE_MASTER:  # (6 Dec) what Main FX finds, once per change (SeihQN: "no FX rack and Freeze in Main FX")
            try:
                seen = (tuple(getattr(d, "name", "?") for d in track.devices), getattr(rack, "name", None))
                if self.__dict__.get("_mfx_seen") != seen:
                    self._mfx_seen = seen
                    self.log_message(LOG_PREFIX + "Main FX: devices on Main %s, the FX rack: %s" % (list(seen[0]), seen[1]))
            except Exception:
                pass
        try:
            self._observe(self._fx_regs, track, "devices", rebuild)  # rack added / removed
            if self._page == PAGE_FX:
                self._observe(self._fx_regs, track, "name", labels)
                self._observe(self._fx_regs, track, "color", Notify(self._fx_draw_all, self._page))
        except Exception as error:
            self.log_message(LOG_PREFIX + "could not watch FX track: %r" % (error,))
        if rack is not None:
            params = list(rack.parameters)[1:]  # skip "Device On": the macros
            visible = getattr(rack, "visible_macro_count", None)
            visible = visible if isinstance(visible, int) and visible > 0 else 8
            mapped = getattr(rack, "macros_mapped", None)
            frz_rack = None
            if self._page == PAGE_MASTER:
                frz_rack = self._mfx_bind(rack, self._fx_macros)  # (5 Dec) Main FX view: macros 1-11; Freeze view: Freeze + Pro-R
            else:
                for i in range(min(FX_MACROS, visible, len(params))):
                    if self._macro_shown(rack, i, mapped):
                        self._fx_macros[i] = params[i]
            if self._page in (PAGE_FX, PAGE_MASTER) and self._variation_count_of(rack) > 0 and frz_rack is None:
                self._fx_macros[FX_VAR_KNOB] = None  # knob 12: the variation selector (both FX pages)
            if frz_rack is not None:
                self._fx_rack = frz_rack  # (5 Dec) the Freeze view: no variation selector
            if self._page in (PAGE_FX, PAGE_MASTER):  # (both FX pages have the variation selector)
                self._var_cand, self._var_ref, self._var_dirty = None, None, False
                try:
                    self._observe(self._fx_regs, rack, "variation_count", rebuild)
                except Exception:
                    pass
            for kind in ("macros_mapped", "visible_macro_count"):
                try:
                    self._observe(self._fx_regs, rack, kind, rebuild)
                except Exception:
                    pass
            try:
                self._observe(self._fx_regs, rack, "variation_count", labels)
            except Exception:
                pass
            for i, param in enumerate(self._fx_macros):
                if param is not None:
                    self._observe(self._fx_regs, param, "value", Notify(self._draw_ring, i, self._page))
                    self._observe(self._fx_regs, param, "name", labels)
        elif self._page == PAGE_MASTER and self._mfx_frz_view():
            # (6 Dec) no Main FX rack on Main: the Freeze view still works (it only needs the Freeze rack)
            frz_rack = self._mfx_bind(None, self._fx_macros)
            if frz_rack is not None:
                self._fx_rack = frz_rack
            for i, param in enumerate(self._fx_macros):
                if param is not None:
                    self._observe(self._fx_regs, param, "value", Notify(self._draw_ring, i, self._page))
        mixer = track.mixer_device
        extra = {FX_VOLUME_KNOB: mixer.volume}
        if self._page == PAGE_FX:
            sends = list(mixer.sends)
            if len(sends) > 0:
                extra[FX_SEND_A_KNOB] = sends[0]
            if len(sends) > 1:
                extra[FX_SEND_B_KNOB] = sends[1]
            # (1 Dec) no Send C on knob 16 any more: its turn = the reset's Countdown (Send C stays on Strips)
        self._fx_extra = extra
        for index, param in extra.items():
            self._observe(self._fx_regs, param, "value", Notify(self._on_fx_extra_changed, index))
        if self._page == PAGE_FX:
            self._observe(self._fx_regs, track, "mute", Notify(self._draw_ring, FX_VOLUME_KNOB, PAGE_FX))
        self._redraw()

    def _on_fx_extra_changed(self, index):
        """Volume / send moved. Turning knob 14 while its push is held means you
        are adjusting the volume: the release then won't toggle mute."""
        if self._held[index]:
            self._turned_held[index] = True
        self._draw_ring(index, self._page)

    def _schedule_fx_rebuild(self):
        self.schedule_message(1, self._fx_rebuild)

    def _fx_draw_all(self, page):
        if page == self._page:
            self._draw_all()

    def _fx_param(self, index):
        if index < FX_MACROS:
            return self._fx_macros[index]
        return self._fx_extra.get(index)

    def _fx_reset_positions(self):
        """FX pages: push -> what it puts back (0 = volume, 1 = Send A, 2 = Send B)."""
        out = {FX_VOLUME_KNOB: 0}
        if self._page == PAGE_FX:
            out[FX_SEND_A_KNOB] = 1
            out[FX_SEND_B_KNOB] = 2
        return out

    def _reset_push(self):
        """The push that arms the full reset: push 16 on track FX and master FX."""
        return MASTER_RESET_PUSH  # push 16 on both FX pages (was push 14 on track FX)

    # ------------------------------------------------------------------ Main FX: Speed and Pitch (1 Dec)
    def _mfx_data(self):
        song = self.song()
        try:
            data = dict(song.get_data(MFX_KEY, None) or {})
        except Exception:
            data = {}
        if "start" not in data:  # the set's starting point: noted once
            data["start"] = {"speed": round(float(song.tempo), 2), "pitch": 0}
            data.setdefault("saved", {})
            self._mfx_store(data)
        data.setdefault("saved", {})
        return data

    def _mfx_store(self, data):
        try:
            self.song().set_data(MFX_KEY, data)
        except Exception as error:
            self.log_message(LOG_PREFIX + "speed / pitch store: %r" % (error,))

    def _mfx_pitch_device(self):
        """The pitch device on the Main track (SoundShifter, AUNewPitch, Shifter…) and its pitch parameter."""
        try:
            for name in PITCH_DEVICES:
                for device in self.song().master_track.devices:
                    if name in (device.name or "").lower().replace(" ", "") or name in (getattr(device, "class_display_name", "") or "").lower().replace(" ", ""):
                        params = list(device.parameters)
                        pick = [p for p in params[1:] if "pitch" in (p.name or "").lower() and not any(w in p.name.lower() for w in ("mode", "window", "formant", "fine", "lfo", "env"))]
                        if pick:
                            return device, pick[0]
        except Exception:
            pass
        return None, None

    @staticmethod
    def _pitch_scale(param):
        """Parameter units per semitone: cents (range of hundreds or more) or semitones."""
        return 100.0 if (param.max - param.min) >= 400 else 1.0

    def _pitch_map(self, device, param):
        """(1 Dec) raw parameter value <-> semitones, read from the device's own display text.
        Plugins (SoundShifter) hand Live 0..1, so the raw value says nothing; the text ("+3.0 st",
        "300 cents") does. Sampled once per device, cached. None = no usable text: raw units."""
        key = (getattr(device, "name", ""), param.name, round(param.min, 4), round(param.max, 4))
        cache = self.__dict__.setdefault("_pitch_maps", {})
        if key in cache:
            return cache[key]
        table, texts = [], []
        try:
            for i in range(PITCH_MAP_SAMPLES + 1):
                raw = param.min + (param.max - param.min) * i / float(PITCH_MAP_SAMPLES)
                text = param.str_for_value(raw)
                found = re.search(r"[-+]?\d+(?:[.,]\d+)?", text or "")
                if found is None:
                    table = []
                    break
                texts.append((text or "").lower())
                table.append((raw, float(found.group(0).replace(",", "."))))
        except Exception:
            table = []
        result = None
        if len(table) > 2:
            joined = " ".join(texts)
            numbers = [x for _, x in table]
            unitless = not re.search(r"[a-z%]", joined.replace("e-", "").replace("e+", ""))
            if unitless and min(numbers) > 0.1 and max(numbers) < 10 and min(numbers) <= 1.0 <= max(numbers):
                # (1 Dec) a pitch ratio (SoundShifter: 0.5 .. 2.0, 1.0 = unchanged): semitones = 12 * log2(ratio)
                table = [(raw, 12.0 * math.log(x, 2)) for raw, x in table]
                factor = None
            elif "cent" in joined or ("st" not in joined and "semi" not in joined and max(abs(x) for x in numbers) > 48):
                factor = 0.01
            elif "oct" in joined:
                factor = 12.0
            else:
                factor = 1.0
            if factor is not None:
                table = [(raw, x * factor) for raw, x in table]   # rising raw
            if all(b[1] >= a[1] for a, b in zip(table, table[1:])) or all(b[1] <= a[1] for a, b in zip(table, table[1:])):
                result = (table, sorted(table, key=lambda e: e[1]))   # (by raw, by semitones)
        cache[key] = result
        if result:
            self.log_message(LOG_PREFIX + "pitch map %s / %s: raw %.3f..%.3f = %+.2f..%+.2f st (e.g. %r)"
                             % (key[0], param.name, param.min, param.max, result[0][0][1], result[0][-1][1], texts[len(texts) // 2]))
        else:
            self.log_message(LOG_PREFIX + "pitch map %s / %s: no usable display text, raw units used" % (key[0], param.name))
        return result

    @staticmethod
    def _map_lookup(table, x, src, dst):
        """Interpolate in a table of (raw, semitones) rising in column src: src/dst = 0 (raw) or 1 (semitones)."""
        if x <= table[0][src]:
            return table[0][dst]
        for a, b in zip(table, table[1:]):
            if x <= b[src]:
                span = b[src] - a[src]
                f = 0.0 if span == 0 else (x - a[src]) / span
                return a[dst] + (b[dst] - a[dst]) * f
        return table[-1][dst]

    def _mfx_value(self, index):
        if index == MFX_SPEED:
            return float(self.song().tempo)
        device, param = self._mfx_pitch_device()
        if param is None:
            return None
        table = self._pitch_map(device, param)
        if table:
            return self._map_lookup(table[0], float(param.value), 0, 1)
        return float(param.value) / self._pitch_scale(param)

    def _mfx_set(self, index, value):
        song = self.song()
        if index == MFX_SPEED:
            song.tempo = max(20.0, min(999.0, round(value, 2)))
            return
        device, param = self._mfx_pitch_device()
        if param is None:
            return
        value = max(-PITCH_RANGE, min(PITCH_RANGE, value))
        table = self._pitch_map(device, param)
        raw = self._map_lookup(table[1], value, 1, 0) if table else value * self._pitch_scale(param)
        param.value = max(param.min, min(param.max, raw))
        self._mfx_device_on(device, abs(value) > 0.001)

    @staticmethod
    def _mfx_device_on(device, on):
        """At pitch 0 the pitch device is switched off: the mix untouched until the knob turns."""
        try:
            switch = device.parameters[0]
            if (switch.value > 0.5) != on:
                switch.value = 1.0 if on else 0.0
        except Exception:
            pass

    def _mfx_fraction(self, index, value=None):
        value = self._mfx_value(index) if value is None else value
        if value is None:
            return None
        if index == MFX_SPEED:
            start = self._mfx_data()["start"]["speed"]
            return max(0.0, min(1.0, 0.5 + (value - start) / 40.0))  # the start in the middle, +-20 BPM to the ends
        return max(0.0, min(1.0, (value + PITCH_RANGE) / (2.0 * PITCH_RANGE)))

    def _mfx_text(self, index, value):
        if value is None:
            return "no device"
        if index == MFX_SPEED:
            return "%.1f BPM" % value
        return "%+.1f st" % (0.0 if abs(value) < 0.05 else value)

    def _mfx_tile(self, index):
        data = self._mfx_data()
        key = "speed" if index == MFX_SPEED else "pitch"
        value = self._mfx_value(index)
        tile = {"kl": "Speed" if index == MFX_SPEED else "Pitch", "kv": self._mfx_text(index, value),
                "kf": self._mfx_fraction(index, value) if value is not None else None, "c": None, "p": "reset"}
        if index == MFX_PITCH:
            tile["bip"] = 1
            device, _ = self._mfx_pitch_device()
            if device is not None:
                tile["dev"] = device.name
        start, saved = data["start"].get(key), data["saved"].get(key)
        if start is not None:
            tile["ks"] = self._mfx_fraction(index, start)
        if saved is not None and abs(saved - (start or 0)) > 0.001:
            tile["kd"] = self._mfx_fraction(index, saved)
        rq = self.__dict__.get("_mfx_rq")
        if rq and rq["index"] == index:
            tile["rq"] = rq["kind"]
        self._hold_marks(tile, index)
        return tile

    def _mfx_turn(self, index, value):
        if self._held[index]:
            self._turned_held[index] = True
        n = value if value < 64 else value - 128  # relative: faster turns, bigger steps
        if not n:
            return
        current = self._mfx_value(index)
        if current is None:
            self.show_message(MSG_PREFIX + "no pitch device on the Main track (SoundShifter, AUNewPitch or Shifter)")
            return
        step = SPEED_STEP if index == MFX_SPEED else PITCH_STEP  # (1 Dec) pitch continuous too: 0.1 semitone per click
        target = current + n * step
        if index == MFX_PITCH:
            target = round(target / PITCH_STEP) * PITCH_STEP  # on the 0.1 grid: no drift, and 0 (device off) stays reachable
        self._mfx_set(index, target)
        self.show_message(MSG_PREFIX + "%s %s" % ("Speed" if index == MFX_SPEED else "Pitch", self._mfx_text(index, self._mfx_value(index))))
        self._draw_ring(index)
        self._mo_note(index)  # (6 Dec) motion loops

    def _mfx_pressed(self, index):
        self._save_armed[index] = True
        token = self._hold_tokens.get(index, 0) + 1
        self._hold_tokens[index] = token
        ticks = max(1, int(round(self._setup["hold"] / 100.0)))
        self.schedule_message(ticks, Notify(self._mfx_hold_check, index, token))

    def _mfx_hold_check(self, index, token):
        if self._mrow_role(index) in MROW_IDENT and self.__dict__.get("_mrow_real") is None:
            return self._mrow_wrap(index, self._mfx_hold_check, index, token)  # (11 Dec) the Main row
        if token != self._hold_tokens.get(index) or not self._held[index] or self._combo_used[index] or self._turned_held[index]:
            return
        if self._is_frz(index):
            self._frz_hold(index)
            return
        if self._is_frzp(index):
            self._frzp_hold(index)
            return
        value = self._mfx_value(index)
        if value is None:
            return
        data = self._mfx_data()
        data["saved"]["speed" if index == MFX_SPEED else "pitch"] = round(value, 2)
        self._mfx_store(data)
        self._combo_used[index] = True
        self._default_saved = (index, self._page, time.time() + 1.5)
        self.show_message(MSG_PREFIX + "%s saved (%s)" % ("Speed" if index == MFX_SPEED else "Pitch", self._mfx_text(index, value)))
        self._draw_ring(index)

    def _mfx_reset_queue(self, index):
        """Push: back to the original (white), a quick second push: to the saved value (amber); lands on the reset grid, glides 1 beat."""
        now = time.time()
        entry = self.__dict__.get("_mfx_rq")
        if entry is not None and entry["index"] == index and now - entry["t"] < self._setup["double"] / 1000.0:
            if self._mfx_data()["saved"].get("speed" if index == MFX_SPEED else "pitch") is not None:
                entry["kind"] = "amber"
            return
        entry = {"index": index, "kind": "white", "t": now}
        self._mfx_rq = entry
        self._later(self._grid_landing("rsGrid", self._setup["double"] / 1000.0), lambda: self._mfx_reset_land(entry), key="mfxrs")

    def _mfx_reset_land(self, entry):
        if self._mrow_role(entry["index"]) in MROW_IDENT and self.__dict__.get("_mrow_real") is None:
            return self._mrow_wrap(entry["index"], self._mfx_reset_land, entry)  # (11 Dec) the Main row
        if self.__dict__.get("_mfx_rq") is not entry:
            return
        self._mfx_rq = None
        index, data = entry["index"], self._mfx_data()
        key = "speed" if index == MFX_SPEED else "pitch"
        target = data["saved"].get(key) if entry["kind"] == "amber" else data["start"].get(key)
        if target is None:
            return
        self._push_flash = (index, self._page, "dbl" if entry["kind"] == "amber" else "push", time.time())
        self._mfx_glide(index, float(target))
        self.show_message(MSG_PREFIX + "%s back to %s" % ("Speed" if index == MFX_SPEED else "Pitch", "the saved value" if entry["kind"] == "amber" else "the original"))

    def _mfx_glide(self, index, target, steps=10, beats=None):
        """Glide over 1 beat, or `beats` (0 = jump; at once when Live is stopped)."""
        start = self._mfx_value(index)
        if start is None:
            return
        song = self.song()
        beats = 1.0 if beats is None else float(beats)
        if not song.is_playing or beats <= 0:
            self._mfx_set(index, target)
            self._draw_ring(index)
            return
        beat_s = 60.0 / max(20.0, float(song.tempo))
        token = object()
        self.__dict__.setdefault("_mfx_glide_tokens", {})[index] = token  # (1 Dec) one per knob: Speed and Pitch can glide together
        for k in range(1, steps + 1):
            value = start + (target - start) * k / float(steps)

            def go(v=value, last=(k == steps)):
                if self.__dict__.get("_mfx_glide_tokens", {}).get(index) is not token:
                    return
                self._mfx_set(index, v)
                if last:
                    self._draw_ring(index)
            self._later(beat_s * beats * k / float(steps), go)

    # ------------------------------------------------------------------ (11 Dec, SeihQN) the Main row on the launch pages
    def _rows_n(self):
        """(11 Dec) Clip rows on the knobs of the Grid / Sections: 3 with the Main row below them, else 4."""
        return CLIP_ROWS - 1 if MAIN_ROW and self._mrow_shown() else CLIP_ROWS

    def _spp(self):
        """(11 Dec) Scenes on the Scenes page's knobs: 12 with the Main row, else 15 (push 16 = stop all)."""
        return 12 if MAIN_ROW and self._mrow_shown() else SCENES_PER_PAGE

    def _tc_n(self):
        """(11 Dec) Clips page: clip knobs, 12 (3 rows of 4 tracks) with the Main row, else 16."""
        return TC_SLOTS - TC_COLS if MAIN_ROW and self._mrow_shown() else TC_SLOTS

    def _mrow_pages(self):
        return (PAGE_SECTIONS, PAGE_CLIPS, PAGE_SCENES, PAGE_TRACK_CLIPS)

    def _mrow_on(self, page=None):
        """The launch pages show the Main row (not while their settings are open, nor inside a Main row call)."""
        return (MAIN_ROW and self._mrow_shown() and (self._page if page is None else page) in self._mrow_pages() and self._sb is None
                and self.__dict__.get("_mrow_real") is None)

    def _mrow_shown(self):
        """(11 Dec, SeihQN) The Main row is a drawer: off when Live opens (the old 4-row layout), pulled in / put away on the tablet;
        the same on all four pages. Kept in Python's builtins: a script reload keeps it, a new Live run starts off."""
        import builtins
        return bool(builtins.__dict__.get("_e16dj_mrow_shown", False))

    def _mrow_show(self, on):
        import builtins
        on = bool(on)
        if not MAIN_ROW or on == self._mrow_shown():
            return False
        builtins.__dict__["_e16dj_mrow_shown"] = on
        pending = self.__dict__.get("_rs_pending", {})
        for index in range(MROW_FIRST, NUM_KNOBS):
            pending.pop(index, None)  # a reset waiting on a knob that now does something else: dropped
            self._held[index] = False
        for clamp in (self._clamp_clip_offsets, self._tc_clamp):
            try:
                clamp()  # 3 rows <-> 4 rows: the windows stay inside the set
            except Exception:
                pass
        self._redraw()
        self.log_message(LOG_PREFIX + "Main row %s" % ("in (%s)" % MROW_SETS[self._mrow_set()][0] if on else "away"))
        self.show_message(MSG_PREFIX + "Main row %s" % ("in" if on else "away"))
        return True

    def _mvol_turn(self, index, value):
        """(11 Dec) Main Volume turned by the script (Main FX knob 13, the Main row): a turn never takes it above 0 dB."""
        if self._held[index]:
            self._turned_held[index] = True
        n = value if value < 64 else value - 128
        if not n:
            return
        try:
            param = self.song().master_track.mixer_device.volume
            current = float(param.value)
            target = current + n * MAIN_VOL_STEP
            if n > 0:
                target = min(target, max(current, MAIN_VOL_MAX))  # up stops at 0 dB (a level already above it stays until turned down)
            param.value = max(param.min, min(param.max, target))
        except Exception as error:
            self.log_message(LOG_PREFIX + "Main volume: %r" % (error,))
            return
        self._draw_ring(index)
        self._mo_note(index)

    def _mrow_set(self):
        """The Main row's set (index into MROW_SETS). Kept in the set by name (12 Dec; before: a number, 0 = Time, 1 = Shape)."""
        s = self.__dict__.get("_mrow_s")
        if s is None:
            try:
                kept = self.song().get_data(MROW_KEY, None)
            except Exception:
                kept = None
            if isinstance(kept, int):
                kept = ("Time", "Shape")[kept] if kept in (0, 1) else None  # the 11 Dec numbering
            names = [n for n, _ in MROW_SETS]
            s = names.index(kept) if kept in names else 0
            self._mrow_s = s
        return max(0, min(len(MROW_SETS) - 1, int(s)))

    def _mrow_role(self, index):
        """What knob `index` is in the Main row: vol / speed / pitch / reset / filter / space / freeze, or None."""
        if index < MROW_FIRST or index >= NUM_KNOBS or not self._mrow_on():
            return None
        return MROW_SETS[self._mrow_set()][1][index - MROW_FIRST]

    def _mrow_step(self, d):
        """A sideways swipe on the tablet's bottom row: the next / previous set (stops at the ends)."""
        s = self._mrow_set() + (1 if d > 0 else -1)
        if not 0 <= s < len(MROW_SETS) or not self._mrow_on():
            return False
        self._mrow_s = s
        try:
            self.song().set_data(MROW_KEY, MROW_SETS[s][0])  # by name
        except Exception:
            pass
        pending = self.__dict__.get("_rs_pending", {})
        for index in range(MROW_FIRST, NUM_KNOBS):
            pending.pop(index, None)  # a reset waiting on a knob that now does something else: dropped
            self._held[index] = False
            self._bind_knob(index)
            self._ring_cache.pop(index, None)
            self._draw_ring(index)
        self.log_message(LOG_PREFIX + "Main row: %s" % MROW_SETS[s][0])
        self.show_message(MSG_PREFIX + "Main row - %s" % MROW_SETS[s][0])
        return True

    def _mrow_bind(self, shape=False):
        """The Main FX rack's knobs as Main FX binds them in its Main FX view (no listeners, no drawing); shape: Filter and
        Space put on their own macro numbers (macros 1-12), the rest left out."""
        now = time.time()
        cached = self.__dict__.get("_mrow_bound")
        if cached is None or now - cached[0] > MROW_BIND_S:
            view = self.__dict__.get("_mfx_view")
            self._mfx_view = 0
            try:
                rack, macros, extra = self._fx_lite_bind()
            finally:
                self._mfx_view = view
            found = {}
            try:
                params = list(rack.parameters)[1:] if rack is not None else []
                for role, names in MROW_MACRO_NAMES.items():
                    for n, param in enumerate(params[:FX_MACROS]):
                        name = str(getattr(param, "name", "")).lower()
                        if any(k in name for k in names):
                            found[role] = (n, param)
                            break
            except Exception:
                pass
            cached = (now, rack, macros, extra, found)
            self._mrow_bound = cached
        rack, macros, extra, found = cached[1], list(cached[2]), dict(cached[3]), cached[4]
        if shape:
            macros = [None] * FX_MACROS
            for role in MROW_MACROS:
                if role in found:
                    macros[found[role][0]] = found[role][1]
        return rack, macros, extra

    def _mrow_macro(self, role):
        """Shape: (macro number, parameter) of the Main FX rack's Filter / Space macro, or (None, None)."""
        self._mrow_bind()
        return self.__dict__.get("_mrow_bound", (0, None, None, None, {}))[4].get(role, (None, None))

    def _mrow_enter(self, shape=False):
        """Act as Main FX for one call: the page, its rack's knobs, the Main FX view. Undone by _mrow_exit."""
        keep = (self._page, self._fx_rack, self._fx_macros, self._fx_extra, self.__dict__.get("_mfx_view"))
        rack, macros, extra = self._mrow_bind(shape)
        self._mrow_real = self._page
        self._page = PAGE_MASTER
        self._mfx_view = 0
        self._fx_rack, self._fx_macros, self._fx_extra = rack, macros, extra
        return keep

    def _mrow_exit(self, keep):
        self._page, self._fx_rack, self._fx_macros, self._fx_extra, self._mfx_view = keep
        self._mrow_real = None
        if self.__dict__.pop("_mrow_due", None):
            self._redraw()  # something asked for a full redraw meanwhile: now, on the real page

    def _mrow_wrap(self, index, fn, *args):
        """Run fn as Main FX when knob `index` is a Main row knob that is the same knob there (Volume, Speed, Pitch, Reset)."""
        if self._mrow_role(index) in MROW_IDENT:
            keep = self._mrow_enter()
            try:
                return fn(*args)
            finally:
                self._mrow_exit(keep)
        return fn(*args)

    def _mrow_ring(self, index, role):
        if role in MROW_IDENT:
            keep = self._mrow_enter()
            try:
                return self._fx_ring_state(index)
            finally:
                self._mrow_exit(keep)
        if role == "freeze":
            amount = self._frz_amount() if self._frz_where()[0] is not None else 0.0
            color = live_color_to_ring(getattr(self.song().master_track, "color", 0x7F7F7F)) if RING_OWNER_COLOURS else RING_MASTER
            return (index, color, max(ONE_LED, int(amount * 16383)) if amount > 0 else 0, False)
        n, param = self._mrow_macro(role)
        if param is None:
            return (index, RGB_DARK, 0, False)
        keep = self._mrow_enter(shape=True)
        try:
            state = self._fx_ring_state(n)
        finally:
            self._mrow_exit(keep)
        return (index,) + tuple(state[1:])

    def _mrow_param(self, role):
        if role == "vol":
            try:
                return self.song().master_track.mixer_device.volume  # (shown, reset and saved as on Main FX; turned by the script)
            except Exception:
                return None
        if role in MROW_MACROS:
            return self._mrow_macro(role)[1]
        return None  # Speed, Pitch, Reset, Freeze: turned by the script

    def _mrow_start(self, role):
        """Filter / Space: the macro's value in the Main track's starting point (the white tick)."""
        n, param = self._mrow_macro(role)
        try:
            start = self._start(self.song().master_track)
            if start is not None and n is not None and n < len(start[1]):
                return start[1][n]
        except Exception:
            pass
        return None

    def _mrow_saved(self, index):
        """Filter / Space, the quick second push: to the macro's saved value (amber), as on Main FX."""
        role = self._mrow_role(index)
        n, param = self._mrow_macro(role)
        if param is None:
            return
        keep = self._mrow_enter(shape=True)
        try:
            self._master_macro_push(n)
        finally:
            self._mrow_exit(keep)

    def _mrow_save(self, index):
        """Filter / Space, long push: the macro's value now = its saved value (in the Main track's snapshot)."""
        n, param = self._mrow_macro(self._mrow_role(index))
        if param is None:
            return False
        self._settle_glides([param])
        self._save_macro_default(self.song().master_track, n, param)
        return True

    def _mrow_tiles(self, tiles):
        """The Main row's tiles on a launch page: built by Main FX's own tile code."""
        shape = any(r in MROW_MACROS for r in MROW_SETS[self._mrow_set()][1])
        keep = self._mrow_enter(shape=shape)
        try:
            main = self._deck_tiles()
        finally:
            self._mrow_exit(keep)
        roles = MROW_SETS[self._mrow_set()][1]
        for k, role in enumerate(roles):
            index = MROW_FIRST + k
            if role in MROW_IDENT:
                tile = main[index]
            elif role == "freeze":
                tile = self._frz_tile(index)
            else:
                n, param = self._mrow_macro(role)
                tile = dict(main[n]) if param is not None and main[n] else {"kl": role.capitalize(), "kv": "no macro",
                                                                            "miss": "no '%s' macro on the Main FX rack" % {"filter": "Filter", "space": "Wash", "roll": "Roll"}[role]}
                for gone in ("hold", "saved", "fl", "rq"):  # those were for knob n on Main FX: this knob's own instead
                    tile.pop(gone, None)
                if param is not None:
                    tile["p"] = "reset"
                    if self._held[index] and not self._combo_used[index] and not self._turned_held[index]:
                        tile["hold"] = self._held_ms(index)
                    saved = self._default_saved
                    if saved and saved[0] == index and saved[1] == self._page and time.time() < saved[2]:
                        tile["saved"] = 1
                    flash = self.__dict__.get("_push_flash")
                    if flash and flash[0] == index and flash[1] == self._page and time.time() - flash[3] < PUSH_FLASH_S:
                        tile["fl"] = flash[2]
                    queued = self.__dict__.get("_rs_pending", {}).get(index)
                    if queued and queued["page"] == self._page:
                        tile["rq"] = queued["kind"]
            if tile is not None:
                tile = dict(tile)
                tile["mr"] = 1  # the tablet: a Main row tile (Main's colour, Main FX's look)
            tiles[index] = tile
        return tiles

    # ------------------------------------------------------------------ Main FX: macro pages and Freeze (5 Dec)
    def _mfx_macro_bind(self, rack, macros):
        """Main FX rows 1-2: the rack's macros 8 at a time (the page from the tablet swipe); knobs 9-11 stay free of macros."""
        params = list(rack.parameters)[1:]
        visible = getattr(rack, "visible_macro_count", None)
        visible = visible if isinstance(visible, int) and visible > 0 else 8
        count = min(16, visible, len(params))
        pages = max(1, (count + MFX_MACRO_PAGE - 1) // MFX_MACRO_PAGE)
        page = max(0, min(pages - 1, int(self.__dict__.get("_mfx_mpage", 0) or 0)))
        if (count, pages) != self.__dict__.get("_mfx_mlog"):
            self._mfx_mlog = (count, pages)
            self.log_message(LOG_PREFIX + "Main FX rack '%s': %d macros shown, %d page(s) of %d" % (getattr(rack, "name", "?"), count, pages, MFX_MACRO_PAGE))
        self._mfx_mpage, self._mfx_mpages = page, pages
        mapped = getattr(rack, "macros_mapped", None)
        for k in range(MFX_MACRO_PAGE):
            i = page * MFX_MACRO_PAGE + k
            if i < count and self._macro_shown(rack, i, mapped):
                macros[k] = params[i]

    def _mfx_frz_view(self):
        return int(self.__dict__.get("_mfx_view", 0) or 0) == 1 and self._frz_where()[0] is not None

    def _is_frz(self, index):
        if self._mrow_role(index) == "freeze":
            return True  # (11 Dec) the Main row, Shape: knob 16
        return index == FREEZE_KNOB and self._page == PAGE_MASTER and self._mfx_frz_view()

    def _frz_knob(self):
        """(11 Dec) Where Freeze is on the controller now: knob 16 in the Main row (Shape), else knob 1 of the Freeze view."""
        return NUM_KNOBS - 1 if self._mrow_role(NUM_KNOBS - 1) == "freeze" else FREEZE_KNOB

    def _frz_shown(self):
        return self._page == PAGE_MASTER or self._mrow_role(NUM_KNOBS - 1) == "freeze"

    def _frz_redraw(self):
        if self._frz_shown():
            self._draw_ring(self._frz_knob())

    def _is_frzp(self, index):
        return 1 <= index < FX_MACROS and self._mfx_frz_view() and self._fx_param(index) is not None

    def _mfx_bind(self, rack, macros):
        """(5 Dec) Main FX: the Main FX view (macros 1-11) or, swiped up, the Freeze view (knob 1 = Freeze, 2-12 = the Pro-R
        controls shown in Live). -> the Freeze rack in the Freeze view, else None."""
        if self._mfx_frz_view():
            for k, param in enumerate(self._frz_params()[:FX_MACROS - 1]):
                macros[k + 1] = param
            fr = self._frz_rack()
            return fr[0] if fr is not None else rack  # (an older Freeze return: no controls of its own)
        if rack is not None:
            self._mfx_macro_bind(rack, macros)
        return None

    def _mfx_view_state(self):
        """[view, views, the shown rack's name] - the name goes on the left of the Main title bar (5 Dec)."""
        view = 1 if self._mfx_frz_view() else 0
        name = ""
        try:
            fr = self._frz_rack() if view else None
            rack = fr[0] if fr is not None else self._find_rack(self.song().master_track)
            name = (rack.name if rack is not None else "") or ""
        except Exception:
            pass
        return [view, 2 if self._frz_where()[0] is not None else 1, name]

    def _mfx_set_view(self, step):
        """(5 Dec) a swipe up / down on Main FX: the Main FX view <-> the Freeze view."""
        new = 1 if step > 0 else 0
        if new == 1 and self._frz_where()[0] is None:
            return
        if new == int(self.__dict__.get("_mfx_view", 0) or 0):
            return
        self._mfx_view = new
        self.show_message(MSG_PREFIX + "Main FX - %s" % ("Freeze" if new else "Main FX rack"))
        if self._page == PAGE_MASTER:
            self._fx_rebuild()
            self._redraw()

    def _frz_params(self):
        memo = TICK_MEMO[0]  # (8 Dec) read once per tablet build, not once per tile (the rack's parameters are many)
        if memo is not None:
            if "frzp" not in memo:
                memo["frzp"] = self._frz_params_read()
            return memo["frzp"]
        return self._frz_params_read()

    def _frz_params_read(self):
        """The Pro-R controls shown in Live (Configure), in Live's order: all but Device On and Freeze.
        (Matched by name: Live hands out a new Python object on every access, so `is` never matches.)"""
        try:
            for device in self.song().master_track.devices:
                if not is_freeze_rack(device):
                    continue
                chains = list(device.chains)
                is_rev = lambda d: any(k in ((d.name or "") + "|" + (getattr(d, "class_display_name", "") or "")).lower().replace(" ", "") for k in FREEZE_DEVICES)
                wet = next((c for c in chains if "wet" in (c.name or "").lower()), None) or next((c for c in chains if any(is_rev(d) for d in c.devices)), None)
                if wet is None:
                    return []
                out, where = [], ""
                for d in wet.devices:
                    if is_rev(d) or any("freeze" in (q.name or "").lower() for q in d.parameters):
                        out = [q for q in list(d.parameters)[1:] if "freeze" not in (q.name or "").lower()]
                        break
                for c in chains:  # (5 Dec) a Utility anywhere in the Freeze rack: its Gain on the next knob
                    for d in c.devices:
                        kind = ((getattr(d, "class_name", "") or "") + "|" + (getattr(d, "class_display_name", "") or "") + "|" + (d.name or "")).lower()
                        if "utility" in kind or "stereogain" in kind:
                            gain = [q for q in d.parameters if (q.name or "").lower() in ("gain", "output")]   # (Live 12 calls it Output)
                            if gain:
                                out.insert(0, gain[0])  # (5 Dec, SeihQN) the volume first: knob 2, right after Freeze
                                where = " + Utility %s (chain '%s', knob 2)" % (gain[0].name, c.name)
                names = tuple(q.name for q in out)
                if self.__dict__.get("_frz_plog") != names:
                    first = self.__dict__.get("_frz_plog") is None
                    self._frz_plog = names
                    self.log_message(LOG_PREFIX + "freeze controls (%d): %s%s" % (len(out), ", ".join(names), where))
                    if not first:  # (6 Dec) changed in Live (Configure, order, a Utility): the knobs and the tablet follow at once
                        self.schedule_message(1, self._frz_rebind)
                return out
        except Exception as error:
            self.log_message(LOG_PREFIX + "freeze controls: %r" % (error,))
        return []

    def _frz_rebind(self):
        try:
            if self._page == PAGE_MASTER and self._mfx_frz_view():
                self._fx_rebuild()
        except Exception as error:
            self.log_message(LOG_PREFIX + "freeze controls rebind: %r" % (error,))

    def _frzp_values(self):
        """{name: (start, saved or None)}: the set's starting point noted once per control, the saved values from Reset's long push."""
        data = self._frz_data()
        start, saved, changed = dict(data.get("pstart") or {}), dict(data.get("psaved") or {}), False
        if int(data.get("pv", 0) or 0) < 2 and self._frz_params():
            start, saved, changed = {}, {}, True   # (5 Dec) SeihQN: the current settings are the defaults - noted afresh once
            data["pv"] = 2
            data.pop("psaved", None)
        for q in self._frz_params():
            if q.name not in start:
                start[q.name] = float(q.value)
                changed = True
        if changed:
            data["pstart"] = start
            try:
                self.song().set_data(FREEZE_KEY, data)
            except Exception:
                pass
        return dict((k, (v, saved.get(k))) for k, v in start.items())

    def _frzp_reset(self, start):
        """Reset all: the Pro-R controls to their start (white) or saved values (amber)."""
        vals = self._frzp_values()
        for q in self._frz_params():
            v = vals.get(q.name)
            if v is None:
                continue
            target = v[0] if start or v[1] is None else v[1]
            try:
                q.value = max(q.min, min(q.max, float(target)))
            except Exception:
                pass

    def _frzp_save_all(self):
        data = self._frz_data()
        data["psaved"] = dict((q.name, float(q.value)) for q in self._frz_params())
        try:
            self.song().set_data(FREEZE_KEY, data)
        except Exception as error:
            self.log_message(LOG_PREFIX + "freeze controls save: %r" % (error,))

    def _frzp_hold(self, index):
        q = self._fx_param(index)
        if q is None:
            return
        data = self._frz_data()
        saved = dict(data.get("psaved") or {})
        saved[q.name] = float(q.value)
        data["psaved"] = saved
        try:
            self.song().set_data(FREEZE_KEY, data)
        except Exception:
            pass
        self._combo_used[index] = True
        self._default_saved = (index, self._page, time.time() + 1.5)
        self.show_message(MSG_PREFIX + "%s saved" % q.name)
        self._draw_ring(index)

    def _frzp_queue(self, index):
        """Push = back to its start (white), a quick second push = to its saved value (amber); lands right after the double-push time."""
        now, wait = time.time(), self._setup["double"] / 1000.0
        entry = self.__dict__.get("_frzp_rq")
        if entry is not None and entry["index"] == index and now - entry["t"] < wait:
            entry["kind"] = "amber"
            return
        entry = {"index": index, "kind": "white", "t": now}
        self._frzp_rq = entry

        def land():
            if self.__dict__.get("_frzp_rq") is not entry:
                return
            self._frzp_rq = None
            q = self._fx_param(index)
            v = self._frzp_values().get(q.name) if q is not None else None
            if v is None:
                return
            target = v[1] if entry["kind"] == "amber" and v[1] is not None else v[0]
            q.value = max(q.min, min(q.max, float(target)))
            self._push_flash = (index, self._page, "dbl" if entry["kind"] == "amber" else "push", time.time())
            self._draw_ring(index)
        self._later(wait, land, key="frzp")

    def _frz_view_tiles(self, tiles):
        """The Freeze view's tiles: knob 1 = Freeze, 2-12 = the Pro-R controls with their start / saved marks."""
        if not self._mfx_frz_view():
            return
        tiles[FREEZE_KNOB] = self._frz_tile(FREEZE_KNOB)
        vals = self._frzp_values()
        rq = self.__dict__.get("_frzp_rq")
        flash = self.__dict__.get("_push_flash")
        for index in range(1, FX_MACROS):
            q = self._fx_param(index)
            if q is None:
                tiles[index] = None
                continue
            # (5 Dec) as the macros: the same tile (the Main track's colour, segments for switches), white = start, amber = saved
            tile = {"kl": q.name, "kv": self._param_text(q), "kf": self._fraction(q), "c": getattr(self.song().master_track, "color", None), "p": "reset"}
            try:
                self._seg_marks(tile, q)  # switches / choices: segments, as on every knob
            except Exception:
                pass
            v = vals.get(q.name)
            if v is not None:
                tile["ks"] = self._value_fraction(q, v[0])
                if v[1] is not None and abs(v[1] - v[0]) > 1e-6:
                    tile["kd"] = self._value_fraction(q, v[1])
            if rq and rq["index"] == index:
                tile["rq"] = rq["kind"]
            if flash and flash[0] == index and flash[1] == self._page and time.time() - flash[3] < PUSH_FLASH_S:
                tile["fl"] = flash[2]
            self._hold_marks(tile, index)
            tiles[index] = tile

    def _mfx_page_state(self):
        return [int(self.__dict__.get("_mfx_mpage", 0) or 0), int(self.__dict__.get("_mfx_mpages", 1) or 1)]

    def _mfx_macro_page(self, step):
        if self._mfx_frz_view():
            return  # the Freeze view has no macro pages
        pages = int(self.__dict__.get("_mfx_mpages", 1) or 1)
        current = int(self.__dict__.get("_mfx_mpage", 0) or 0)
        new = max(0, min(pages - 1, current + (1 if step > 0 else -1 if step < 0 else 0)))
        if new == current:
            return
        self._mfx_mpage = new
        self.show_message(MSG_PREFIX + "Main FX macros %d-%d" % (new * MFX_MACRO_PAGE + 1, (new + 1) * MFX_MACRO_PAGE))
        if self._page == PAGE_MASTER:
            self._fx_rebuild()
            self._redraw()

    def _frz_return(self):
        """The return track with Pro-R 2: (its send index, the device, its Freeze parameter or None)."""
        try:
            for n, track in enumerate(self.song().return_tracks):
                if "freeze" not in (track.name or "").lower():
                    continue  # (5 Dec) only a return meant for it (a normal reverb return is never faded / frozen)
                for device in track.devices:
                    name = ((device.name or "") + "|" + (getattr(device, "class_display_name", "") or "")).lower().replace(" ", "")
                    if any(k in name for k in FREEZE_DEVICES):
                        params = list(device.parameters)
                        key = (track.name, device.name, len(params))
                        if self.__dict__.get("_frz_logged") != key:  # what Live shows of the plugin (Configure adds parameters)
                            self._frz_logged = key
                            self.log_message(LOG_PREFIX + "freeze: '%s' on return '%s', %d parameters: %s"
                                             % (device.name, track.name, len(params), ", ".join(p.name for p in params[:80])))
                        pick = [p for p in params if "freeze" in (p.name or "").lower()]
                        return n, device, (pick[0] if pick else None)
        except Exception as error:
            self.log_message(LOG_PREFIX + "freeze: %r" % (error,))
        return None, None, None

    def _frz_rack(self):
        """(5 Dec) The Freeze rack on the Main track: a rack named "Freeze" with a Dry chain (empty) and a Wet chain
        (Pro-R 2 at 100 % wet). -> (rack, dry volume, wet volume, Freeze parameter or None), or None."""
        try:
            for device in self.song().master_track.devices:
                if not is_freeze_rack(device):
                    continue
                chains = list(device.chains)
                has_rev = lambda c: any(any(k in ((d.name or "") + "|" + (getattr(d, "class_display_name", "") or "")).lower().replace(" ", "") for k in FREEZE_DEVICES) for d in c.devices)
                wet = next((c for c in chains if "wet" in (c.name or "").lower()), None) or next((c for c in chains if has_rev(c)), None)
                dry = next((c for c in chains if "dry" in (c.name or "").lower() and c is not wet), None) or next((c for c in chains if c is not wet), None)
                if wet is None or dry is None:
                    if self.__dict__.get("_frz_rlog") != "bad":
                        self._frz_rlog = "bad"
                        self.log_message(LOG_PREFIX + "freeze rack '%s': needs a Dry and a Wet chain (has %s)" % (device.name, [c.name for c in chains]))
                    return None
                freeze = None
                for d in wet.devices:
                    params = list(d.parameters)
                    pick = [q for q in params if "freeze" in (q.name or "").lower()]
                    if pick:
                        freeze = pick[0]
                        break
                key = (device.name, dry.name, wet.name, freeze is not None)
                if self.__dict__.get("_frz_rlog") != key:
                    self._frz_rlog = key
                    self.log_message(LOG_PREFIX + "freeze rack '%s' on Main: dry chain '%s', wet chain '%s' (%s), Freeze parameter %s"
                                     % (device.name, dry.name, wet.name, ", ".join(d.name for d in wet.devices), "found" if freeze is not None else "MISSING (Configure)"))
                return device, dry.mixer_device.volume, wet.mixer_device.volume, freeze
        except Exception as error:
            self.log_message(LOG_PREFIX + "freeze rack: %r" % (error,))
        return None

    @staticmethod
    def _frz_curve(amount):
        """An equal-power crossfade: (wet 0..1, dry 0..1) for the Freeze rack."""
        # (6 Dec, SeihQN) dry, the send, then the freeze: up to 50 % the mix stays full and the wash comes from the send
        # (_frz_wash); at 50 % the Freeze catches while its chain is silent, and from there the frozen sound comes in from
        # nothing as the mix (with the wash in it) goes out - equal power, to a standstill at 100 %
        t = max(0.0, min(1.0, (amount - FREEZE_CATCH) / (1.0 - FREEZE_CATCH)))
        wet = math.sin(t * math.pi / 2)
        dry = math.cos(t * math.pi / 2)
        return wet, (0.0 if dry < 1e-6 else dry)

    def _frz_next_beat(self):
        """Seconds to the next beat (at least 30 ms away)."""
        song = self.song()
        try:
            spb = 60.0 / max(20.0, float(song.tempo))
            now = float(song.current_song_time)
            nxt = math.floor(now + 1e-9) + 1
            while (nxt - now) * spb < 0.03:
                nxt += 1
            return (nxt - now) * spb
        except Exception:
            return 0.0

    def _frz_where(self):
        """("rack" / "return" / None, the Freeze parameter or None): the rack on Main first, else Pro-R 2 on a return."""
        fr = self._frz_rack()
        if fr is not None:
            return "rack", fr[3]
        n, device, freeze = self._frz_return()
        return ("return" if n is not None else None), freeze

    def _frz_amount(self):
        self._frz_restore()
        return float(self.__dict__.get("_frz_amt", 0.0) or 0.0)

    def _frz_data(self):
        try:
            return dict(self.song().get_data(FREEZE_KEY, None) or {})
        except Exception:
            return {}

    def _frz_keep(self):
        """(5 Dec) The running freeze kept in the set (which tracks, their sends / volumes before, which it muted, the amount),
        so a script reload or a reopened set can still put everything back."""
        data = self._frz_data()
        base = self.__dict__.get("_frz_base")
        if base:
            tracks = list(self.song().tracks)
            ids = lambda t: tracks.index(t) if t in tracks else -1
            data["run"] = {"base": [[ids(t), sd, vol] for t, sd, vol in base], "muted": [ids(t) for t in self.__dict__.get("_frz_muted") or []],
                           "amt": round(self.__dict__.get("_frz_amt", 0.0) or 0.0, 3), "dry": self.__dict__.get("_frz_dry"),
                           "wn": self.__dict__.get("_frz_wn")}
        else:
            data.pop("run", None)
        try:
            self.song().set_data(FREEZE_KEY, data)
        except Exception as error:
            self.log_message(LOG_PREFIX + "freeze keep: %r" % (error,))

    def _frz_restore(self):
        """Once after a (re)load: pick up a freeze that was running; Pro-R 2's Freeze on with no record: switch it off."""
        if self.__dict__.get("_frz_restored"):
            return
        self._frz_restored = True
        run = self._frz_data().get("run")
        if run:
            tracks = list(self.song().tracks)
            pick = lambda k: tracks[k] if 0 <= k < len(tracks) else None
            self._frz_base = [(pick(k), sd, vol) for k, sd, vol in run.get("base", []) if pick(k) is not None]
            self._frz_muted = [pick(k) for k in run.get("muted", []) if pick(k) is not None]
            self._frz_amt = float(run.get("amt", 1.0 if self._frz_muted else 0.5))
            if run.get("dry") is not None:
                self._frz_dry = float(run["dry"])
            self._frz_wn = run.get("wn")
            self.log_message(LOG_PREFIX + "freeze picked up after a reload: %d %%, %d tracks" % (round(self._frz_amt * 100), len(self._frz_base)))
            return
        kind, freeze = self._frz_where()
        try:
            if freeze is not None and float(freeze.value) > freeze.min + 1e-6:
                freeze.value = freeze.min
                self.log_message(LOG_PREFIX + "freeze was on without a record (a reload): switched off")
        except Exception as error:
            self.log_message(LOG_PREFIX + "freeze restore: %r" % (error,))

    def _frz_target(self):
        saved = self.__dict__.get("_frz_saved")
        if saved is None:
            try:
                saved = float((self.song().get_data(FREEZE_KEY, None) or {}).get("saved", FREEZE_TARGET_DEFAULT))
            except Exception:
                saved = FREEZE_TARGET_DEFAULT
            self._frz_saved = saved
        return saved

    def _frz_set(self, amount):
        """(5 Dec) Freeze as a dry / wet knob, 0..1. The playing tracks: their sends to the Pro-R 2 return rise to full by 50 %,
        their volumes fade from where they were to silence at 99 % (the return's sends must be pre-fader); at 100 % Freeze on
        and those tracks muted (they keep running); below 100 % Freeze off, unmuted; at 0 volumes and sends are back."""
        amount = max(0.0, min(1.0, float(amount)))
        self._frz_restore()
        fr = self._frz_rack()
        if fr is not None:
            self._frz_set_rack(amount, fr)
            return
        n, device, freeze = self._frz_return()
        before = (bool(self.__dict__.get("_frz_base")), len(self.__dict__.get("_frz_muted") or []))
        self._frz_amt = amount
        if n is None:
            return
        base = self.__dict__.get("_frz_base")
        if base is None:
            if amount <= 0.0:
                return
            base = []
            for track in self.song().tracks:
                try:
                    if getattr(track, "is_foldable", False) or track.mute or track.playing_slot_index < 0:
                        continue
                    sends = list(track.mixer_device.sends)
                    if n < len(sends):
                        base.append((track, float(sends[n].value), float(track.mixer_device.volume.value)))
                except Exception:
                    pass
            self._frz_base, self._frz_muted = base, []
            self.log_message(LOG_PREFIX + "freeze dry / wet on %d playing tracks: %s" % (len(base), ", ".join(t.name for t, _, _ in base)))
        wet = math.sin(min(1.0, amount / FREEZE_WET_FULL) * math.pi / 2)  # (the old return: its own curve)
        dry = math.cos(min(1.0, amount / FREEZE_DRY_GONE) * math.pi / 2)
        for track, start, vol in base:
            try:
                send = track.mixer_device.sends[n]
                send.value = max(send.min, min(send.max, start + (send.max - start) * wet))
                volume = track.mixer_device.volume
                volume.value = max(volume.min, min(volume.max, volume.min + (vol - volume.min) * dry))
            except Exception:
                pass
        full = amount >= 0.999
        if freeze is not None:
            try:
                want = freeze.max if full else freeze.min
                if abs(float(freeze.value) - want) > 1e-6:
                    freeze.value = want
            except Exception as error:
                self.log_message(LOG_PREFIX + "freeze switch: %r" % (error,))
        muted = list(self.__dict__.get("_frz_muted") or [])
        if full and not muted:
            for track, _, _ in base:
                try:
                    if not track.mute:
                        track.mute = True
                        muted.append(track)
                except Exception:
                    pass
            self._frz_muted = muted
        elif not full and muted:
            for track in muted:
                try:
                    track.mute = False
                except Exception:
                    pass
            self._frz_muted = []
        if amount <= 0.0:
            self._frz_base = None
        if (bool(self.__dict__.get("_frz_base")), len(self.__dict__.get("_frz_muted") or [])) != before or \
                (self.__dict__.get("_frz_base") and time.time() - self.__dict__.get("_frz_kept", 0) > 1.0):
            self._frz_kept = time.time()
            self._frz_keep()  # on every change of state, else at most once a second

    def _db_map(self, param):
        """(5 Dec) A volume parameter's raw values <-> dB, read from Live's own display text ("-12.0 dB"); cached. None = no text."""
        key = (getattr(param, "name", ""), round(param.min, 4), round(param.max, 4))
        cache = self.__dict__.setdefault("_db_maps", {})
        if key in cache:
            return cache[key]
        table = []
        try:
            for i in range(161):
                raw = param.min + (param.max - param.min) * i / 160.0
                text = (param.str_for_value(raw) or "").lower()
                if "inf" in text:
                    table.append((raw, -200.0))
                    continue
                found = re.search(r"[-+]?\d+(?:[.,]\d+)?", text)
                if found is None:
                    table = []
                    break
                table.append((raw, float(found.group(0).replace(",", "."))))
        except Exception:
            table = []
        ok_ = len(table) > 8 and all(b[1] >= a[1] for a, b in zip(table, table[1:]))
        cache[key] = table if ok_ else None
        return cache[key]

    def _vol_db(self, param, raw):
        table = self._db_map(param)
        if not table:
            return None
        return self._map_lookup(table, raw, 0, 1)

    def _vol_raw(self, param, db, fallback):
        """The raw value for `db` (below -70 dB: the bottom); without a dB table: `fallback`."""
        table = self._db_map(param)
        if not table:
            return fallback
        if db <= -70.0:
            return param.min
        return self._map_lookup(table, db, 1, 0)

    def _frz_set_rack(self, amount, fr):
        """Freeze rack on Main (6 Dec, SeihQN's wash): one equal-power crossfade over the whole knob, the Wet chain (Pro-R 2)
        taking over from the Dry chain; at 50 % Pro-R's Freeze catches the reverb (on the next beat) and the frozen sound
        keeps rising as the mix fades, to a standstill. 100 %: the
        playing tracks muted (they keep running) and the Dry chain open again - whatever you unmute or launch now plays clean
        over the freeze. Below 100 %: the tracks it muted back; below 45 % the Freeze lets go; 0 %: Wet silent, Dry back."""
        rack, dry, wet, freeze = fr
        before = (bool(self.__dict__.get("_frz_base")), len(self.__dict__.get("_frz_muted") or []))
        self._frz_amt = amount
        base = self.__dict__.get("_frz_base")
        if base is None:
            if amount <= 0.0:
                return
            base = []
            wn = self._frz_wash_send()
            self._frz_wn = wn
            for track in self.song().tracks:
                try:
                    if not getattr(track, "is_foldable", False) and not track.mute and track.playing_slot_index >= 0:
                        sends = list(track.mixer_device.sends)
                        base.append((track, float(sends[wn].value) if wn is not None and wn < len(sends) else 0.0, 0.0))
                except Exception:
                    pass
            self._frz_base, self._frz_muted = base, []
            if self.__dict__.get("_frz_dry") is None or float(dry.value) > dry.min + 1e-6:
                self._frz_dry = float(dry.value)  # the Dry chain's own level, to come back to
            self.log_message(LOG_PREFIX + "freeze (rack) on %d playing tracks, dry at %.2f" % (len(base), self._frz_dry))
        rest = float(self.__dict__.get("_frz_dry") if self.__dict__.get("_frz_dry") is not None else FREEZE_WET_LEVEL)
        full = amount >= 0.999
        top = min(wet.max, FREEZE_WET_LEVEL)
        put = lambda q, v: setattr(q, "value", max(q.min, min(q.max, v)))
        caught = amount >= 0.999 or freeze is None or float(freeze.value) > freeze.min + 1e-6
        wf, df = self._frz_curve(amount if caught else min(amount, FREEZE_CATCH))  # (not caught yet: the frozen chain stays silent)
        self._frz_wash(amount, base)  # (6 Dec, SeihQN) 0-50 %: the send to the Pro-R return - the wash
        db = lambda g: 20.0 * math.log10(g) if g > 1e-6 else -200.0
        # (5 Dec) an equal-power crossfade in dB (not in fader position: Live's fader taper made the middle sink ~10 dB)
        top_db = self._vol_db(wet, top)
        put(wet, self._vol_raw(wet, (top_db if top_db is not None else 0.0) + db(wf), wet.min + (top - wet.min) * wf))
        rest_db = self._vol_db(dry, rest)
        dry_at = (lambda g: self._vol_raw(dry, (rest_db if rest_db is not None else 0.0) + db(g), dry.min + (rest - dry.min) * g))
        muted = list(self.__dict__.get("_frz_muted") or [])
        if full:
            self._frz_catch_arm = None
            if freeze is not None and abs(float(freeze.value) - freeze.max) > 1e-6:
                freeze.value = freeze.max
            if not muted:
                # (8 Dec, SeihQN) every track, playing or not: what the shuffles / evolve started after the freeze began
                # played through it (7 Dec: the Pad "restarted"). Tracks muted before stay out of the list: they stay muted.
                for track in self.song().tracks:
                    try:
                        if getattr(track, "is_foldable", False) or track.mute:
                            continue
                        track.mute = True
                        muted.append(track)
                    except Exception:
                        pass
                self._frz_muted = muted
            if not self.__dict__.get("_frz_dry_open"):  # open again over a bar (the returns' tails pass the Dry chain: no jump)
                self._frz_dry_open = True
                self._frz_dry_glide(dry_at, float(dry.value))
        else:
            self._frz_dry_open = False
            self.__dict__.setdefault("_mfx_glide_tokens", {})["frzdry"] = None   # stop a reopening glide
            put(dry, dry_at(df))
            self._frz_catch(amount, freeze)  # (6 Dec) Freeze on from 50 % (on the beat), off below 45 %
            if freeze is not None and not caught and float(freeze.value) > freeze.min + 1e-6:
                put(wet, wet.min)  # (just caught at once - Live stopped: the frozen sound starts from silence)
            if muted:
                for track in muted:
                    try:
                        track.mute = False
                    except Exception:
                        pass
                self._frz_muted = []
        if amount <= 0.0:
            self.__dict__.setdefault("_mfx_glide_tokens", {})["frzdry"] = None
            self._frz_dry_open = False
            put(wet, wet.min)
            put(dry, rest)
            self._frz_wash(0.0, base)  # the sends back where they were
            self._frz_base = None
        if (bool(self.__dict__.get("_frz_base")), len(self.__dict__.get("_frz_muted") or [])) != before or \
                (self.__dict__.get("_frz_base") and time.time() - self.__dict__.get("_frz_kept", 0) > 1.0):
            self._frz_kept = time.time()
            self._frz_keep()

    def _frz_wash_send(self):
        """(6 Dec, SeihQN) The send for the wash: the first return with Pro-R (a return track carrying a reverb). -> send index or None."""
        try:
            for n, track in enumerate(self.song().return_tracks):
                for device in track.devices:
                    kind = ((device.name or "") + "|" + (getattr(device, "class_display_name", "") or "")).lower().replace(" ", "")
                    if any(k in kind for k in FREEZE_DEVICES):
                        return n
        except Exception:
            pass
        return None

    def _frz_wash(self, amount, base):
        """(6 Dec, SeihQN) 0-50 %: the playing tracks' send to the Pro-R return rises from where it was to FREEZE_SEND_TOP
        (equal power), and stays there above 50 % (the wash fades out with the mix, inside the Dry chain); 0 %: back."""
        wn = self.__dict__.get("_frz_wn")
        if wn is None or not base:
            return
        g = math.sin(max(0.0, min(1.0, amount / FREEZE_CATCH)) * math.pi / 2)
        for track, before, _ in base:
            try:
                sends = list(track.mixer_device.sends)
                if wn >= len(sends):
                    continue
                q = sends[wn]
                top = max(float(before), min(float(q.max), FREEZE_SEND_TOP))
                v = float(before) + (top - float(before)) * g
                if abs(float(q.value) - v) > 1e-6:
                    q.value = max(q.min, min(q.max, v))
            except Exception:
                pass

    def _frz_catch(self, amount, freeze):
        """(6 Dec, SeihQN) Pro-R's Freeze catches the reverb as the knob passes 50 %, on the next beat (the tile blinks until
        then; Live stopped: at once). It holds while the knob stays at 45 % or more; below, it lets go. The catch doesn't
        depend on the Wet chain's level (its fader comes after Pro-R): it always catches the full reverb."""
        if freeze is None:
            return
        on = float(freeze.value) > freeze.min + 1e-6
        if amount < FREEZE_RELEASE:
            self._frz_catch_arm = None
            if on:
                freeze.value = freeze.min
                self.log_message(LOG_PREFIX + "freeze let go at %d %%" % round(amount * 100))
            return
        if on or amount < FREEZE_CATCH or self.__dict__.get("_frz_catch_arm") is not None:
            return
        if not self.song().is_playing:
            freeze.value = freeze.max
            return
        token = object()
        self._frz_catch_arm = token

        def land():
            if self.__dict__.get("_frz_catch_arm") is not token:
                return
            self._frz_catch_arm = None
            fr = self._frz_rack()
            if fr is None or fr[3] is None or float(self.__dict__.get("_frz_amt", 0.0) or 0.0) < FREEZE_RELEASE:
                return
            fr[3].value = fr[3].max
            self._frz_set(float(self._frz_amt))  # the frozen chain now follows the knob (from silence at 50 %)
            self._push_flash = (self._frz_knob(), self._page, "push", time.time())
            self.log_message(LOG_PREFIX + "freeze caught at %d %%" % round(float(self._frz_amt) * 100))
            self._frz_redraw()
        self._later(self._frz_next_beat(), land, key="frzcatch")
        self.show_message(MSG_PREFIX + "Freeze catches on the next beat")

    def _frz_dry_glide(self, dry_at, start_raw):
        """(5 Dec) At the freeze: the Dry chain back up to its own level over one bar (smooth: equal steps in gain)."""
        fr = self._frz_rack()
        song = self.song()
        if fr is None:
            return
        token = object()
        self.__dict__.setdefault("_mfx_glide_tokens", {})["frzdry"] = token
        bar = 60.0 / max(20.0, float(song.tempo)) * float(getattr(song, "signature_numerator", 4) or 4)
        if not song.is_playing:
            fr[1].value = max(fr[1].min, min(fr[1].max, dry_at(1.0)))
            return
        steps = 24
        g0 = 0.0
        for k in range(1, steps + 1):
            def go(g=k / float(steps)):
                if self.__dict__.get("_mfx_glide_tokens", {}).get("frzdry") is not token:
                    return
                f = self._frz_rack()
                if f is not None:
                    f[1].value = max(f[1].min, min(f[1].max, dry_at(g)))
            self._later(bar * k / float(steps), go)

    def _frz_reset(self):
        """(5 Dec) part of the full reset (Main FX Reset all, section Reset all with Main FX): Freeze to 0 - off, the tracks
        unmuted, their volumes and sends back (the reset's own timing has already passed when this runs)."""
        self._frz_arm = None
        self._frz_stop_moves()
        if self._frz_amount() > 0.0 or self.__dict__.get("_frz_base"):
            self._frz_set(0.0)
        kind, freeze = self._frz_where()   # Freeze off whatever the script remembers
        try:
            if freeze is not None and float(freeze.value) > freeze.min + 1e-6:
                freeze.value = freeze.min
            fr = self._frz_rack()
            if fr is not None and float(fr[2].value) > fr[2].min + 1e-6:
                fr[2].value = fr[2].min
        except Exception:
            pass
        self._frz_redraw()

    def _frz_stop_moves(self):
        self.__dict__.setdefault("_mfx_glide_tokens", {})[FREEZE_KNOB] = None
        self._frz_rq = None

    def _frz_turn(self, index, value):
        n = value if value < 64 else value - 128
        if self._held[index]:
            self._turned_held[index] = True
            self._frz_cd_turn(index, n)
            return
        if not n:
            return
        if self._frz_where()[0] is None:
            self.show_message(MSG_PREFIX + "Freeze needs a 'Freeze' rack on Main (Dry + Wet chains)")
            return
        self._frz_stop_moves()  # a turn takes over from a queued push
        amount = max(0.0, min(1.0, round((self._frz_amount() + n * FREEZE_STEP) / FREEZE_STEP) * FREEZE_STEP))
        if amount >= 0.999 and self._frz_amount() < 0.999 and self.song().is_playing:
            # (5 Dec) the click to 100 % arms the freeze; it catches the reverb on the next beat (blinks until then)
            if self.__dict__.get("_frz_arm") is None:
                self._frz_set(FREEZE_PEAK)
                token = object()
                self._frz_arm = token

                def land():
                    if self.__dict__.get("_frz_arm") is not token:
                        return
                    self._frz_arm = None
                    self._frz_set(1.0)
                    self._push_flash = (self._frz_knob(), self._page, "push", time.time())
                    self._frz_redraw()
                self._later(self._frz_next_beat(), land)
                self.show_message(MSG_PREFIX + "Freeze on the next beat")
            self._draw_ring(index)
            return
        if amount < 0.999:
            self._frz_arm = None  # turned back before the beat: no freeze
        self._frz_set(amount)
        self.show_message(MSG_PREFIX + "Freeze %d %%" % round(self._frz_amount() * 100))
        self._draw_ring(index)
        self._mo_note(index)  # (6 Dec) motion loops

    def _frz_cd_turn(self, index, n):
        steps = max(1, self._scroll_steps())
        acc = self.__dict__.get("_frz_acc", 0) + n
        whole = int(acc / steps) if abs(acc) >= steps else 0
        self._frz_acc = acc - whole * steps
        if not whole:
            return
        data = self._rcd_data()
        data[FREEZE_CD] = max(0, min(len(RESET_CD) - 1, self._reset_cd(FREEZE_CD) + (1 if whole > 0 else -1)))
        try:
            self.song().set_data(RESET_CD_KEY, data)
        except Exception as error:
            self.log_message(LOG_PREFIX + "freeze countdown: %r" % (error,))
        self._rcd_cache = (dict(data), time.time())
        self.show_message(MSG_PREFIX + "Freeze countdown %s" % RESET_CD[data[FREEZE_CD]][0])
        self._draw_ring(index)

    def _frz_hold(self, index):
        self._frz_saved = round(self._frz_amount(), 2)
        try:
            data = self._frz_data()
            data["saved"] = self._frz_saved
            self.song().set_data(FREEZE_KEY, data)
        except Exception as error:
            self.log_message(LOG_PREFIX + "freeze store: %r" % (error,))
        self._combo_used[index] = True
        self._default_saved = (index, self._page, time.time() + 1.5)
        self.show_message(MSG_PREFIX + "Freeze target saved (%d %%)" % round(self._frz_saved * 100))
        self._draw_ring(index)

    def _frz_queue(self):
        """Push = to 0 (white), a quick second push = to the saved target (amber, 100 % until saved).
        Up: it rises over the Countdown and arrives on its point; down: it drops on the point (the tracks come back on the beat)."""
        now, wait = time.time(), self._setup["double"] / 1000.0
        self._frz_arm = None
        entry = self.__dict__.get("_frz_rq")
        if entry is not None and not entry.get("go") and now - entry["t"] < wait:
            entry["kind"] = "amber"
            return
        entry = {"kind": "white", "t": now}
        self._frz_rq = entry
        self._later(wait, lambda: self._frz_start(entry), key="frzq")

    def _frz_start(self, entry):
        if self.__dict__.get("_frz_rq") is not entry:
            return
        entry["go"] = True
        amber = entry["kind"] == "amber"
        target = self._frz_target() if amber else 0.0
        start = self._frz_amount()
        song = self.song()
        delay = self._reset_cd_landing(0.0, FREEZE_CD)
        token = object()
        self.__dict__.setdefault("_mfx_glide_tokens", {})[FREEZE_KNOB] = token

        def live():
            return self.__dict__.get("_mfx_glide_tokens", {}).get(FREEZE_KNOB) is token

        def land():
            if not live():
                return
            self._frz_set(target)
            if self.__dict__.get("_frz_rq") is entry:
                self._frz_rq = None
            self._push_flash = (self._frz_knob(), self._page, "dbl" if amber else "push", time.time())
            self._frz_redraw()
        if target > start and song.is_playing:
            # (5 Dec) the build-up: from now, the reverb mixes in to 99 % over at least one whole Countdown (no countdown
            # time: 1 bar), and lands on the first point after that; there Freeze goes on and the tracks go silent
            spb = 60.0 / max(20.0, float(song.tempo))
            sig = float(getattr(song, "signature_numerator", 4) or 4)
            beats = self._reset_cd_beats(FREEZE_CD) or sig
            delay = self._frz_landing(beats, spb)
            peak = min(target, FREEZE_PEAK) if target >= 0.999 else target
            steps = max(2, min(64, int(delay / 0.05)))
            for k in range(1, steps):
                def go(v=start + (peak - start) * k / float(steps - 1)):
                    if live():
                        self._frz_set(v)
                        self._frz_redraw()
                self._later(delay * k / float(steps), go)
            self.log_message(LOG_PREFIX + "freeze build-up %.2f s (%.1f beats) to %d %%, then %d %%" % (delay, delay / spb, round(peak * 100), round(target * 100)))
        self._later(delay, land)
        self.show_message(MSG_PREFIX + "Freeze to %d %% (%s)" % (round(target * 100), RESET_CD[self._reset_cd(FREEZE_CD)][0]))

    def _frz_landing(self, beats, spb):
        """Seconds until the build-up lands: the first point of the Freeze Countdown at least `beats` away
        (Countdown 0: exactly `beats`; Global: Live's Quantization grid, none = beats)."""
        song = self.song()
        label, size, bars = RESET_CD[self._reset_cd(FREEZE_CD)]
        sig = float(getattr(song, "signature_numerator", 4) or 4)
        step = 0.0
        if label == "Global":
            try:
                kind, q = self.LIVE_QUANT_BEATS.get(int(song.clip_trigger_quantization), (None, 0))
            except Exception:
                kind, q = None, 0
            step = 0.0 if kind is None else float(q) * (sig if kind == "bars" else 1.0)
        elif label != "0":
            step = float(size) * (sig if bars else 1.0)
        if step <= 0:
            return beats * spb
        try:
            now = float(song.current_song_time)
            point = (math.floor((now + beats) / step - 1e-9) + 1) * step
            if point - now - beats > step - 1e-6:
                point -= step
            return max(beats, point - now) * spb
        except Exception:
            return beats * spb

    def _frz_tile(self, index):
        kind, freeze = self._frz_where()
        n = None if kind is None else 0
        amount = self._frz_amount()
        tile = {"kl": "Freeze", "kv": "%d %%" % round(amount * 100), "kf": amount, "c": None, "p": "reset", "ks": 0.0,
                "cdt": RESET_CD[self._reset_cd(FREEZE_CD)][0]}
        target = self._frz_target()
        if target > 0.001:
            tile["kd"] = target
        if kind == "rack":
            tile["km"] = FREEZE_CATCH  # (6 Dec) the tablet marks where the Freeze catches
        if n is None:
            tile["kv"], tile["miss"] = "no rack", "add a 'Freeze' rack on Main"
        elif freeze is None:
            tile["miss"] = "Freeze not in Live: Configure"
            if amount <= 0.0:
                tile["kv"] = "not in Live"  # the value line says it while the knob rests (Pro-R 2's Freeze: Configure it in Live)
        rq = self.__dict__.get("_frz_rq")
        if rq:
            tile["rq"] = rq["kind"]
        if self.__dict__.get("_frz_arm") is not None or self.__dict__.get("_frz_catch_arm") is not None:
            tile["rq"], tile["kv"] = "white", "freeze on beat"
        elif freeze is not None and 0.0 < amount < 0.999:
            try:
                if float(freeze.value) > freeze.min + 1e-6:
                    tile["kv"] = "%d %% \u2744" % round(amount * 100)  # (a snowflake: "frozen" didn't fit under the ring)  # (6 Dec) caught at 50 %: the mix fading under it
            except Exception:
                pass
        flash = self.__dict__.get("_push_flash")
        if flash and flash[0] == index and flash[1] == self._page and time.time() - flash[3] < PUSH_FLASH_S:
            tile["fl"] = flash[2]
        self._hold_marks(tile, index)
        return tile

    def _fx_ring_state(self, index):
        if self._page == PAGE_MASTER and self._is_frz(index):
            amount = self._frz_amount()
            color = live_color_to_ring(getattr(self.song().master_track, "color", 0x7F7F7F)) if RING_OWNER_COLOURS else RING_MASTER
            return (index, color, max(ONE_LED, int(amount * 16383)) if amount > 0 else 0, False)
        if self._page == PAGE_MASTER and index in (MFX_SPEED, MFX_PITCH):
            frac = self._mfx_fraction(index)
            color = live_color_to_ring(getattr(self.song().master_track, "color", 0x7F7F7F)) if RING_OWNER_COLOURS else RING_MASTER
            return (index, color, max(ONE_LED, int(frac * 16383)) if frac is not None else 0, index == MFX_PITCH)
        if index == self._var_knob() and self._var_mode():
            count, shown = self._variation_count(), self._var_shown()
            amount = int((shown + 1) * 16383 / count) if shown >= 0 else 0
            dim = self._var_pending() and not self._var_vblink
            return (index, (14, 0, 25) if dim else (70, 0, 127), amount, False)
        if index == self._reset_push() and self._reset_armed:
            return (index, RING_RESET, 16383 if self._blink else 0, False)
        track = self._fx_target()
        param = self._fx_param(index)
        if param is None:
            return (index, RGB_DARK, 0, False)
        if RING_OWNER_COLOURS:  # (3 Dec) the page's track (Main FX: the Main track) in its Live colour; Trk FX volume: its marks
            owner = self.song().master_track if self._page == PAGE_MASTER else track
            marks = self._track_marks(track, self._clip_playing(track)) if index == FX_VOLUME_KNOB and self._page == PAGE_FX else None
            return (index, live_color_to_ring(getattr(owner, "color", 0x7F7F7F)), self._param_amount(param), False, marks)
        if index == FX_SEND_A_KNOB:
            color = MIX_RGB_SEND_A
        elif index == FX_SEND_B_KNOB:
            color = RING_SEND_B
        elif index == FX_SEND_C_KNOB:
            color = RING_SEND_C
        elif index == FX_VOLUME_KNOB and self._page == PAGE_FX and getattr(track, "mute", False):
            color = MIX_RGB_MUTE  # muted: red, as on the mixer
        elif self._page == PAGE_MASTER:
            color = RING_MASTER
        else:
            color = live_color_to_ring(getattr(track, "color", 0))
        return (index, color, self._param_amount(param), False)

    def _fx_labels(self):
        labels = []
        for index in range(NUM_KNOBS):
            if index == self._var_knob() and self._var_mode():
                shown = self._var_shown()
                labels.append("V%d" % (shown + 1) if shown >= 0 else "Var")
                continue
            if self._page == PAGE_MASTER and self._is_frz(index):
                labels.append("Frz")
                continue
            if self._page == PAGE_MASTER and index in (MFX_SPEED, MFX_PITCH):
                labels.append("Spd" if index == MFX_SPEED else "Ptch")
                continue
            param = self._fx_param(index)
            if param is None:
                labels.append("Rst" if index == self._reset_push() else "")
            elif index == FX_VOLUME_KNOB:
                labels.append("Vol")
            elif index == FX_SEND_A_KNOB:
                labels.append("SndA")
            elif index == FX_SEND_B_KNOB:
                labels.append("SndB")
            elif index == FX_SEND_C_KNOB:
                labels.append("SndC")
            else:
                try:
                    labels.append(param_label(param.name))
                except Exception:
                    labels.append("")
        return labels

    def _fx_title(self):
        if self._title_flash:
            return self._title_flash
        if self._reset_armed:
            return "RESET ARMED"
        track = self._fx_target()
        if self._page == PAGE_MASTER:
            name = "MASTER"
        else:
            try:
                name = track_label(track.name) if track is not None else "NO TRACK"
            except Exception:
                name = "?"
        rack = self._fx_rack
        if rack is None:
            suffix = " NO RACK"
        else:
            try:
                count = rack.variation_count
                selected = rack.selected_variation_index
                suffix = " V%d" % (selected + 1) if count and 0 <= selected < count else ""
            except Exception:
                suffix = ""
        return name[: 16 - len(suffix)] + suffix

    def _fx_push_pressed(self, index):
        """Pushes 1-12: 'hold 1 s = back to variation 1'. Push 13: 'hold 2 s =
        snapshot this track'. Push 15: 'hold 2 s = snapshot everything'."""
        if index < FX_MACROS:
            return  # macro pushes are resets (a long push stores, see _arm_default_hold)
        if index == self._reset_push():
            return  # (1 Dec) push 16 on both FX pages: a reset push like the others (_arm_default_hold saves the snapshot)
        if index < FX_MACROS or index == self._reset_push():
            ticks = max(1, int(round(self._setup["hold"] / 100.0)))  # the "Long push" time, as everywhere
        else:
            return
        token = self._hold_tokens.get(index, 0) + 1
        self._hold_tokens[index] = token
        self.schedule_message(ticks, Notify(self._fx_hold_check, index, token))

    def _fx_hold_check(self, index, token):
        if token != self._hold_tokens.get(index) or not self._held[index] or self._combo_used[index]:
            return
        if self._page not in (PAGE_FX, PAGE_MASTER):
            return
        if index in (FX_TRACK_KNOB, self._reset_push()):
            if self._turned_held[index]:
                return  # turned while held: that was scrolling
            self._combo_used[index] = True  # the release won't jump tracks / arm the reset
            if index == self._reset_push():
                song = self.song()
                self._save_snapshots(self._every_track(), "SAVED ALL")  # (13 Dec, fxreset) folded members too
                if self._page == PAGE_MASTER:
                    self._frzp_save_all()  # (5 Dec) the Freeze rack's controls saved with it
            else:
                self._save_snapshots([self._fx_target()], "SAVED")
        else:
            self._combo_used[index] = True  # the release won't recall variation N as well
            self._recall_variation(0, held=True)

    def _fx_push(self, index, turned_held):
        if index == self._reset_push():
            if not turned_held:  # Send A turned while the push was held: not a reset
                self._toggle_reset(self._fx_target() if self._page == PAGE_FX else None)
        elif index == self._var_knob() and self._var_mode():
            if not turned_held:  # turned while held: that was picking
                self._var_activate()
        elif index < FX_MACROS:
            if not turned_held:
                self._master_macro_push(index)  # (both FX pages) back to its default; long push: saved
        elif index == MASTER_VAR_PUSH and self._page == PAGE_MASTER:
            if not turned_held:
                self._master_var_pick()
        elif index in self._fx_reset_positions() and not turned_held:
            # Pushes 13 / 14 / 15: volume / Send A / Send B back to its original value
            track = self._fx_target()
            if track is not None and self._long_push(index):
                self._save_value(track, self._fx_reset_positions()[index])  # long push: this is the new default
                self._draw_ring(index)
                return
            if track is not None:
                self._touch(track)
                self._reset_value(track, self._fx_reset_positions()[index])
                self.show_message(MSG_PREFIX + "%s back to the original" % {0: "volume", 1: "Send A", 2: "Send B"}[self._fx_reset_positions()[index]])

    def _fx_scroll(self, index, value):
        if self._page != PAGE_FX or index != FX_TRACK_KNOB:
            return
        if self._held[index]:
            self._turned_held[index] = True
        d = 1 if value < 64 else -1
        self._fx_scroll_acc = (self._fx_scroll_acc if self._fx_scroll_acc * d > 0 else 0) + d
        if abs(self._fx_scroll_acc) < self._scroll_steps():
            return
        self._fx_scroll_acc = 0
        tracks = list(self.song().visible_tracks)
        if self._fx_track not in tracks:
            return
        target = tracks.index(self._fx_track) + d
        if 0 <= target < len(tracks):
            # Select it in Live too; the selected-track listener moves the page.
            self.song().view.selected_track = tracks[target]

    def _fx_follow_selection(self):
        """Track FX page: follow the track selected in Live."""
        if self._page != PAGE_FX:
            return
        track = self.song().view.selected_track
        if track in list(self.song().visible_tracks) and track != self._fx_track:
            self._fx_track = track
            self._fx_rebuild()

    # ------------------------------------------------------------------ variations (with glide)

    @staticmethod
    def _variation_count_of(rack):
        try:
            return int(rack.variation_count) if rack is not None else 0
        except Exception:
            return 0

    def _var_mode(self):
        """Track FX / Master FX with a rack that has variations: a knob is the variation selector
        (Track FX knob 12, Master FX knob 15)."""
        return self._page in (PAGE_FX, PAGE_MASTER) and self._variation_count() > 0

    def _var_knob(self):
        return FX_VAR_KNOB  # knob 12 on both FX pages

    def _var_active(self):
        try:
            return int(self._fx_rack.selected_variation_index)
        except Exception:
            return -1

    def _var_shown(self):
        return self._var_cand if self._var_cand is not None else self._var_active()

    def _var_pending(self):
        return self._var_cand is not None or self._var_dirty

    def _var_redraw(self):
        self._ring_cache.pop(self._var_knob(), None)
        self._draw_ring(self._var_knob())
        self._draw_labels(self._page)

    def _var_turn(self, index, value):
        """Knob 12 turned: the next / previous variation is picked (blinks); nothing changes yet."""
        if self._held[index]:
            self._turned_held[index] = True
        d = 1 if value < 64 else -1
        acc = self._nav_acc.get("var", 0)
        acc = (acc if acc * d > 0 else 0) + d
        if abs(acc) < self._scroll_steps():
            self._nav_acc["var"] = acc
            return
        self._nav_acc["var"] = 0
        count = self._variation_count()
        if count <= 0:
            return
        base = self._var_shown()
        cand = max(0, min(count - 1, (base if base >= 0 else -1) + d))
        self._var_cand = None if (cand == self._var_active() and not self._var_dirty) else cand
        self._var_preview_until = time.time() + FX_VAR_PREVIEW_S  # the macro tiles show where it will go; it blinks this long
        self.show_message(MSG_PREFIX + "variation %d picked - push to activate" % (cand + 1))
        self._var_redraw()

    def _var_activate(self):
        """Push 12: the picked variation (or the active one, after hand-made changes) is recalled."""
        target = self._var_cand if self._var_cand is not None else (self._var_active() if self._var_dirty else None)
        if target is None or target < 0:
            return
        self._var_cand = None
        self._recall_variation(target)
        moving = dict()
        for move in (self._glide or {}).get("moves", []):
            moving[id(move[0])] = move
        ref = []
        for param in self._fx_macros:
            if param is None:
                continue
            value = float(param.value)
            for move in (self._glide or {}).get("moves", []):
                if move[0] == param:
                    value = float(move[2])  # gliding there
            ref.append((param, value))
        self._var_ref, self._var_dirty = ref, False
        self._var_preview_until = 0.0
        self._var_goal = target  # the marks stay on the macros that are still gliding there
        try:  # remember where this variation put every macro (the script can't read a variation's contents)
            moves = dict()
            for move in (self._glide or {}).get("moves", []):
                moves[id(move[0])] = move[2]
            values = []
            for param in list(self._fx_rack.parameters)[1:]:
                value = float(param.value)
                for move in (self._glide or {}).get("moves", []):
                    if move[0] == param:
                        value = float(move[2])
                values.append(value)
            self._var_learned[(self._fx_target().name, target)] = values
        except Exception:
            pass
        self._var_redraw()

    def _var_blinking(self):
        """Blinking only for a few seconds after a pick / a hand-made change; then it stays steady."""
        return time.time() < self._var_preview_until

    def _var_targets(self, number):
        """Where variation `number` puts each macro (raw values, macro 1 first), or None if unknown:
        what was seen when it was last activated, else (a "DJ FX" rack) the values stored in step 4."""
        try:
            learned = self._var_learned.get((self._fx_target().name, number))
            if learned is not None:
                return learned
            rack = self._fx_rack
            if is_fx_rack_name(getattr(rack, "name", "")) and number < len(FX_VARIATION_VALUES):
                params = list(rack.parameters)[1:]
                return [p.min + (p.max - p.min) * v / 127.0 for p, v in zip(params, FX_VARIATION_VALUES[number])]
        except Exception:
            pass
        return None

    def _var_check(self):
        """Every tick on Track FX: blink the selector while something is pending, and notice
        hand-made macro changes after an activated variation (it blinks again)."""
        if not self._var_mode():
            return
        if self._var_ref is not None and self._glide is None:
            dirty = False
            for param, value in self._var_ref:
                try:
                    span = (param.max - param.min) or 1.0
                    if abs(float(param.value) - value) > 0.004 * span:
                        dirty = True
                        break
                except Exception:
                    pass
            if dirty != self._var_dirty:
                self._var_dirty = dirty
                if dirty:
                    self._var_preview_until = time.time() + FX_VAR_PREVIEW_S  # changed by hand: blinks for a while
                self._var_redraw()
        blink = int(time.time() * 3) % 2 == 0 if (self._var_pending() and self._var_blinking()) else True
        if blink != self._var_vblink:
            self._var_vblink = blink
            self._ring_cache.pop(self._var_knob(), None)
            self._draw_ring(self._var_knob())

    def _variation_count(self):
        try:
            return int(self._fx_rack.variation_count) if self._fx_rack is not None else 0
        except Exception:
            return 0

    def _master_macro_value(self, index):
        """(param, default) of master macro `index`: the stored snapshot value, or (param, None)."""
        param = self._fx_param(index)
        if param is None:
            return None, None
        track = self.song().master_track if self._page == PAGE_MASTER else self._fx_target()
        stored = self._defaults_of(track) if track is not None else None
        if stored is not None and index < len(stored[1]):
            return param, stored[1][index]
        start = self._start(track) if track is not None else None  # no saved default: the set's starting point
        if start is not None and index < len(start[1]):
            return param, start[1][index]
        return param, None

    def _master_macro_push(self, index):
        """Master FX push 1-12: that macro back to its default (a long push stored it, see _arm_default_hold)."""
        param, value = self._master_macro_value(index)
        if param is None:
            return
        track = self.song().master_track if self._page == PAGE_MASTER else self._fx_target()
        if self._long_push(index):
            self._save_macro_default(track, index, param)
            self._draw_ring(index)
            return
        if value is None:
            self.show_message(MSG_PREFIX + "no default for this macro yet (long push saves one)")
            return
        self._touch(track)
        self._glide_one(param, value)

    def _master_var_pick(self):
        """Push 15 on master FX: the next variation is picked (the tile shows it); it is
        recalled once no new push came for MASTER_VAR_WAIT_MS."""
        count = self._variation_count()
        if count <= 0:
            self.show_message(MSG_PREFIX + "no variations stored on the master rack")
            return
        if self._var_pick is None:
            try:
                current = int(self._fx_rack.selected_variation_index)
            except Exception:
                current = -1
            self._var_pick = (current + 1) % count if current >= 0 else 0
        else:
            self._var_pick = (self._var_pick + 1) % count
        self._var_token += 1
        token = self._var_token
        self.schedule_message(max(1, int(round(MASTER_VAR_WAIT_MS / 100.0))), Notify(self._master_var_commit, token))
        self.show_message(MSG_PREFIX + "variation %d (starts when you stop pushing)" % (self._var_pick + 1))
        self._draw_ring(MASTER_VAR_PUSH)

    def _master_var_commit(self, token):
        if token != self._var_token or self._var_pick is None:
            return
        if self._held[MASTER_VAR_PUSH]:  # still held: wait for the release
            self.schedule_message(1, Notify(self._master_var_commit, token))
            return
        number, self._var_pick = self._var_pick, None
        if self._page in (PAGE_MASTER, PAGE_FX):
            self._recall_variation(number)
        self._draw_ring(MASTER_VAR_PUSH)

    def _recall_variation(self, number, held=False):
        """Recall variation `number` (0-based) of the page's rack. While Live
        plays, the macros glide there over VARIATION_GLIDE_BEATS instead of jumping.
        Variation 1 also brings volume and sends back to where they were when
        this track arrived on the page."""
        rack = self._fx_rack
        changes = []  # (param, from, to)
        if rack is None:
            if number != 0:
                self.show_message(MSG_PREFIX + "no rack on this track")
                return
        else:
            try:
                count = rack.variation_count
            except Exception:
                count = 0
            if number < count:
                macros = list(rack.parameters)[1:]
                starts = [p.value for p in macros]
                rack.selected_variation_index = number
                rack.recall_selected_variation()
                changes += [(p, a, p.value) for p, a in zip(macros, starts)]
            elif number != 0:
                self.show_message(MSG_PREFIX + "no variation %d stored" % (number + 1))
                return
        if number == 0 and RESTORE_MIX_ON_VARIATION_1:
            for param, value in self._mix_target(self._fx_target()):
                try:
                    changes.append((param, param.value, value))
                except Exception:
                    pass
        self._apply_changes(changes)
        self.show_message(MSG_PREFIX + "variation %d%s" % (number + 1, " (fallback)" if held else ""))
        self._draw_labels(self._page)

    def _apply_changes(self, changes, t0=None, beats=None):
        """Move parameters to new values: glide over VARIATION_GLIDE_BEATS (or `beats`; 0 = jump) while
        Live plays (starting at song time t0, default now), else jump."""
        song = self.song()
        self._glide = None
        beats = float(VARIATION_GLIDE_BEATS) if beats is None else float(beats)
        glide = beats > 0 and song.is_playing
        moves = []
        for param, start, target in changes:
            if start == target or not getattr(param, "is_enabled", True):
                continue  # Live 12: hidden / unmapped macros are disabled and can't be set
            try:
                if glide and not getattr(param, "is_quantized", False):
                    param.value = start  # back to where it was; glide from here
                    moves.append([param, start, target, start])
                else:
                    param.value = target
            except Exception as error:
                # One parameter that refuses must never stop the others.
                self.log_message(LOG_PREFIX + "could not set %r: %r" % (getattr(param, "name", "?"), error))
        if moves:
            self._glide = {"moves": moves, "t0": song.current_song_time if t0 is None else t0,
                           "beats": beats}
            self._glide_timer_start()

    def _glide_timer_start(self):
        """A glide in progress: Live's timer moves it every GLIDE_STEP_MS (smooth), the tick
        keeps doing it too (and alone, without the timer)."""
        timer = self._lv_timer_class()
        if timer is None or self._glide is None or getattr(self, "_glide_timer", None) is not None:
            return
        def step():
            try:
                if self._glide is not None:
                    self._glide = self._advance_glide(self._glide)
                if self._glide is None and self._glide_timer is not None:
                    self._glide_timer.stop()
                    self._glide_timer = None
            except Exception:
                pass
        try:
            self._glide_timer = timer(callback=step, interval=GLIDE_STEP_MS, repeat=True)
            self._glide_timer.start()
        except Exception:
            self._glide_timer = None

    # ------------------------------------------------------------------ baselines and the full reset

    @staticmethod
    def _mix_params(track):
        memo = TICK_MEMO[0] if live_key(track) is not None else None
        if memo is not None:
            key = ("mp", live_key(track))
            if key in memo:
                return memo[key]
        mixer = track.mixer_device
        out = [mixer.volume] + list(getattr(mixer, "sends", []))
        if memo is not None:
            memo[key] = out
        return out

    def _every_track(self):
        """(13 Dec, fxreset) Every track and the Main track, folded groups' members too: starting points, Save all and the
        resets of every track must not skip a track because its group is folded (song.visible_tracks leaves those out)."""
        song = self.song()
        try:
            tracks = list(song.tracks)
        except Exception:
            tracks = []
        return (tracks or list(song.visible_tracks)) + [song.master_track]

    def _capture_baselines(self):
        """The set's starting point (white tick): every track's (and the master's) volume,
        sends and rack macros, noted the first time and stored in the set, so a restart of
        the script reads the same values back. Tracks added later get theirs when they appear."""
        song = self.song()
        for track in self._every_track():  # (13 Dec, fxreset) folded groups' members too
            if track not in self._baseline:
                try:
                    start = self._start(track)
                    if start is None:
                        start = self._write_start(track)
                    params = self._mix_params(track)
                    mix = list(start[0]) + [float(p.value) for p in params[len(start[0]):]]  # sends added since
                    self._baseline[track] = list(zip(params, mix))
                except Exception:
                    pass
            if track not in self._mute_baseline and track is not song.master_track:
                try:
                    try:
                        m0 = track.get_data(MUTE0_KEY, None)  # (8 Dec) kept in the set: a reload doesn't move the start
                    except Exception:
                        m0 = None
                    if not (isinstance(m0, (list, tuple)) and len(m0) == 2):
                        m0 = [bool(track.mute), bool(getattr(track, "solo", False))]
                        try:
                            track.set_data(MUTE0_KEY, m0)
                        except Exception:
                            pass
                    self._mute_baseline[track] = bool(m0[0])  # the original mute state
                    self._solo_baseline[track] = bool(m0[1])  # the original solo state
                except Exception:
                    pass

    # Snapshots are stored in the Live set itself, per track (track.set_data, as
    # Push stores its settings), so they survive reloading the script or Live -
    # once the set is saved. Each holds [volume + sends], [rack macros 1-16].

    @staticmethod
    def _start(track):
        """The set's starting point for this track: [volume + sends], [rack macros], or None."""
        try:
            data = track.get_data(START_KEY, None)
            if data and len(data) == 2:
                return list(data[0]), list(data[1])
        except Exception:
            pass
        return None

    def _write_start(self, track):
        """Note this track's values as they are now as its starting point (stored in the set)."""
        mix = [float(p.value) for p in self._mix_params(track)]
        rack = self._find_rack(track)
        macros = [float(p.value) for p in list(rack.parameters)[1:]] if rack is not None else []
        try:
            track.set_data(START_KEY, [mix, macros])
        except Exception as error:
            self.log_message(LOG_PREFIX + "could not store the starting point: %r" % (error,))
        return mix, macros

    def _restart_point(self):
        """Tablet settings: take every track's values now as the set's starting point."""
        song = self.song()
        count = 0
        for track in self._every_track():  # (13 Dec, fxreset) folded groups' members too
            try:
                self._write_start(track)
                self._baseline.pop(track, None)
                count += 1
            except Exception:
                pass
        self._capture_baselines()
        self.show_message(MSG_PREFIX + "starting point taken for %d tracks - save the Live set to keep it" % count)
        return count

    def _defaults_of(self, track):
        """What a reset goes back to: the saved defaults, else the starting point."""
        stored = self._stored_snapshot(track)
        return stored if stored is not None else self._start(track)

    def _ensure_snapshot(self, track):
        """Before saving one value: a snapshot to save it into (a copy of the starting point)."""
        stored = self._stored_snapshot(track)
        if stored is None:
            start = self._start(track) or self._write_start(track)
            track.set_data(SNAPSHOT_KEY, [list(start[0]), list(start[1])])
            stored = self._stored_snapshot(track)
        return stored

    def _write_snapshot(self, track):
        """Store this track's rack macros, volume and sends in the Live set."""
        try:
            mix = [float(p.value) for p in self._mix_params(track)]
            rack = self._find_rack(track)
            macros = [float(p.value) for p in list(rack.parameters)[1:]] if rack is not None else []
            track.set_data(SNAPSHOT_KEY, [mix, macros])  # the starting point (_baseline) stays
            return True
        except Exception as error:
            self.log_message(LOG_PREFIX + "could not save snapshot: %r" % (error,))
            return False

    def _save_snapshots(self, tracks, label):
        saved = 0
        for track in tracks:
            if track is not None and self._write_snapshot(track):
                saved += 1
        self._flash_title(label)
        self.show_message(MSG_PREFIX + "snapshot saved (%d track%s) - save the Live set to keep it"
                          % (saved, "" if saved == 1 else "s"))

    @staticmethod
    def _stored_snapshot(track):
        memo = TICK_MEMO[0] if live_key(track) is not None else None
        if memo is not None:
            key = ("ss", live_key(track))
            if key in memo:
                return memo[key]
        out = None
        try:
            data = track.get_data(SNAPSHOT_KEY, None)  # (Live decodes JSON on every read)
            if data and len(data) == 2:
                out = list(data[0]), list(data[1])
        except Exception:
            pass
        if memo is not None:
            memo[key] = out
        return out

    def _mix_target(self, track):
        """(param, value) pairs to restore volume / sends to: the snapshot stored
        in the set if there is one, else the values when the script started.
        While a clip with a launch volume plays, that is the volume's default."""
        memo = TICK_MEMO[0] if live_key(track) is not None else None
        if memo is not None:
            key = ("mt", live_key(track))
            if key not in memo:
                memo[key] = self._mix_target_read(track)
            return memo[key]
        return self._mix_target_read(track)

    def _mix_target_read(self, track):
        stored = self._stored_snapshot(track)
        if stored is not None:
            out = list(zip(self._mix_params(track), stored[0]))
            out += list(self._baseline.get(track, []))[len(out):]  # sends added since: their start
        else:
            out = list(self._baseline.get(track, []))
        try:
            playing = track.playing_slot_index
            if not out and playing is not None and playing >= 0:
                out = [(p, float(p.value)) for p in self._mix_params(track)]
        except Exception:
            pass
        return out

    # ---------- launch volume: a track volume per clip, applied when that clip starts
    LV_KEY = "e16_clip_trim"  # per clip: [slot, name, trim in dB] (the older "e16_launch_vol" held fader values: ignored)

    def _lv_list(self, track):
        try:
            data = track.get_data(self.LV_KEY, None)
            return [list(e) for e in data] if isinstance(data, (list, tuple)) else []
        except Exception:
            return []

    def _lv_find(self, track, slot_index):
        """Index in the track's list for the clip in that slot: same slot and name, else the
        nearest slot with that name (scenes inserted / moved since), else None."""
        try:
            slot = track.clip_slots[slot_index]
            if not slot.has_clip:
                return None, None
            name = slot.clip.name
        except Exception:
            return None, None
        entries = self._lv_list(track)
        best = None
        for n, (i, nm, v) in enumerate(entries):
            if nm != name:
                continue
            if i == slot_index:
                return entries, n
            if best is None or abs(i - slot_index) < abs(entries[best][0] - slot_index):
                best = n
        if best is not None:
            taken = [e[0] for e in entries]
            try:  # only if that stored slot no longer holds a clip of that name
                other = track.clip_slots[entries[best][0]]
                if other.has_clip and other.clip.name == name:
                    best = None
            except Exception:
                pass
        return entries, best

    def _lv_temp_find(self, track, slot_index):
        """This session's change for the clip in that slot: (list, index) or (list, None)."""
        entries = self._lv_temp.setdefault(track, [])
        try:
            name = track.clip_slots[slot_index].clip.name
        except Exception:
            return entries, None
        for n, (i, nm, v) in enumerate(entries):
            if i == slot_index and nm == name:
                return entries, n
        return entries, None

    # Clip trim: each clip can have its own level, a trim in dB on a Utility ("E16 Trim") at the
    # end of its track, before the fader. The fader stays yours: the script never moves it for a
    # clip. A clip that starts sets the trim just before its first beat: its own trim (turned this
    # session, else saved with a long push), else 0 dB. So the same launches always sound the same.

    @staticmethod
    def _is_trim(device):
        return getattr(device, "name", "") == TRIM_NAME  # the name alone (Utility's class name may differ between versions)

    def _track_devices(self, track):
        """The track's devices as the pages show them: without the clip trim Utility."""
        try:
            return [d for d in track.devices if not self._is_trim(d)]
        except Exception:
            return []

    def _trim_param(self, track):
        """The Gain of the track's "E16 Trim" Utility, or None (no trim on this track yet).
        Found by name ("Gain"), else as the one parameter Live shows in dB."""
        try:
            for device in track.devices:
                if not self._is_trim(device):
                    continue
                params = list(device.parameters)
                for param in params:
                    if "gain" in getattr(param, "name", "").strip().lower():
                        return param
                for param in params:
                    try:
                        if param.str_for_value(param.value).strip().lower().endswith("db"):
                            return param
                    except Exception:
                        pass
        except Exception:
            pass
        return None

    @staticmethod
    def _parse_db(text):
        word = (text or "").replace(u"\u2212", "-").strip().split(" ")[0]
        if "inf" in word:
            return -999.0
        try:
            return float(word)
        except Exception:
            return None

    def _trim_table(self, param):
        """[(value, dB)] for the Utility's Gain, read from Live's own display (cached)."""
        key = (round(float(param.min), 6), round(float(param.max), 6))
        cache = self.__dict__.setdefault("_trim_tables", {})
        if key not in cache:
            table, steps = [], 1200
            for n in range(steps + 1):
                value = param.min + (param.max - param.min) * n / float(steps)
                try:
                    db = self._parse_db(param.str_for_value(value))
                except Exception:
                    db = None
                if db is not None:
                    table.append((value, db))
            cache[key] = table
        return cache[key]

    def _trim_value(self, param, db):
        """The Gain value for that many dB (nearest step, then refined between neighbours)."""
        table = self._trim_table(param)
        if not table:
            return float(db)
        best = min(range(len(table)), key=lambda n: abs(table[n][1] - db))
        v, d = table[best]
        other = best + (1 if d < db else -1)
        if 0 <= other < len(table) and table[other][1] != d:
            v2, d2 = table[other]
            if min(d, d2) <= db <= max(d, d2):
                v = v + (v2 - v) * (db - d) / (d2 - d)
        return max(param.min, min(param.max, v))

    def _trim_db(self, param):
        db = self._parse_db(param.str_for_value(param.value)) if param is not None else None
        return 0.0 if db is None else db

    def _clip_saved(self, track, slot_index):
        """The trim saved in the set for this clip (a long push), in dB, else None."""
        entries, n = self._lv_find(track, slot_index)
        if entries is not None and n is not None and entries[n][2] is not None:
            return float(entries[n][2])
        return None

    def _clip_own(self, track, slot_index):
        """The clip's own trim: turned this session, else saved; None: it has none."""
        entries, n = self._lv_temp_find(track, slot_index)
        if n is not None and entries[n][2] is not None:
            return float(entries[n][2])
        return self._clip_saved(track, slot_index)

    def _clip_trim(self, track, slot_index):
        """The trim the clip plays with, in dB: its own, else 0."""
        own = self._clip_own(track, slot_index)
        return own if own is not None else 0.0

    @staticmethod
    def _trim_fraction(db):
        return max(0.0, min(1.0, (db + TRIM_RANGE_DB) / (2.0 * TRIM_RANGE_DB)))

    @staticmethod
    def _trim_text(db):
        return "0 dB" if abs(db) < 0.05 else "%+.1f dB" % db

    def _trim_set(self, track, db):
        """Put that trim on the track's Utility now (outside notifications only)."""
        param = self._trim_param(track)
        if param is None:
            return False
        value = self._trim_value(param, db)
        if abs(float(param.value) - value) > 1e-6:
            param.value = value
        return True

    def _lv_set(self, track, slot_index, value):
        """This session's trim for the clip in that slot (None: back to its saved one / 0 dB). Never saved."""
        temp, tn = self._lv_temp_find(track, slot_index)
        if tn is not None:
            temp.pop(tn)
        if value is None:
            return
        try:
            temp.append([slot_index, track.clip_slots[slot_index].clip.name, round(float(value), 3)])
        except Exception:
            pass

    def _lv_store(self, track, slot_index, value):
        """A long push: the clip's trim as it is becomes its default, stored in the set."""
        entries, n = self._lv_find(track, slot_index)
        if entries is None:
            return
        name = track.clip_slots[slot_index].clip.name
        if n is not None:
            entries.pop(n)
        entries.append([slot_index, name, round(float(value), 2)])
        try:
            track.set_data(self.LV_KEY, entries)
        except Exception as error:
            self.log_message(LOG_PREFIX + "could not store the clip trim: %r" % (error,))
        self._lv_set(track, slot_index, None)  # the value now is the default

    def _lv_turn(self, track, slot_index, value):
        """A clip's knob (idle or playing): change that clip's trim. Playing: heard at once."""
        # as fine as the volume knobs: the E16's volume step (per mille of the range per click), in 0.1 dB steps
        clicks = value if value < 64 else value - 128
        step = self._setup.get("vol_step", 6) / 1000.0 * (2.0 * TRIM_RANGE_DB)
        delta = clicks * max(TRIM_STEP_DB, step)
        db = max(-TRIM_RANGE_DB, min(TRIM_RANGE_DB, self._clip_trim(track, slot_index) + delta))
        if abs(db) < 0.02:
            db = 0.0  # (no rounding otherwise: every click the same size; the display shows 0.1 dB)
        self._lv_set(track, slot_index, db)
        try:
            if track.playing_slot_index == slot_index and getattr(track, "fired_slot_index", -1) in (-1, slot_index):
                self._trim_set(track, db)
        except Exception:
            pass

    def _launch_beats(self, track, slot_index):
        """Beats until a queued clip starts (its launch quantisation, else the global one)."""
        song = self.song()
        try:
            q = int(track.clip_slots[slot_index].clip.launch_quantization)
            q = q - 1 if q > 0 else int(song.clip_trigger_quantization)  # clip: 0 = global, 1 = none, 2 = 8 bars...
        except Exception:
            q = int(song.clip_trigger_quantization)  # song: 0 = none, 1 = 8 bars, 2 = 4 bars...
        bar = float(song.signature_numerator) * 4.0 / float(song.signature_denominator or 4)
        length = {1: 8 * bar, 2: 4 * bar, 3: 2 * bar, 4: bar, 5: 2.0, 6: 4.0 / 3, 7: 1.0, 8: 2.0 / 3,
                  9: 0.5, 10: 1.0 / 3, 11: 0.25, 12: 1.0 / 6, 13: 0.125}.get(q)
        if not length:
            return 0.0  # no quantisation: it starts now
        t = float(song.current_song_time)
        return math.ceil(t / length - 1e-9) * length - t

    def _lv_lead(self, track, playing, param, notify=False):
        """A queued clip on this track: set its volume just before it starts. With Live's timer,
        LV_EARLY_MS ahead of the start; without it, on the last tick before the start.
        notify: called from Live's launch notification (no parameter may change there: the timer does it)."""
        song = self.song()
        fired = getattr(track, "fired_slot_index", -1)
        pre = self._lv_pre.get(track)
        if fired is None or fired < 0 or fired == playing:
            if pre is not None and playing != pre[0]:
                self._lv_pre.pop(track, None)  # nothing queued any more: forget it
                if notify:
                    return  # inside a launch notification Live is mid-switch: never judge a cancel there
                if pre[2] and playing is not None and playing >= 0:
                    self._trim_set(track, self._clip_trim(track, playing))  # the queued clip's trim was set but it never started
            return
        if pre is not None and pre[0] == fired:
            return  # already set (or scheduled)
        ms = 0.0
        if song.is_playing:
            ms = self._launch_beats(track, fired) * 60000.0 / max(1.0, float(song.tempo))
        tick = getattr(self, "_lv_tick_ms", 100.0)
        gap = getattr(self, "_lv_tick_max", tick)  # the longest recent gap between ticks
        timer = self._lv_timer_class()
        window = max(LV_LEAD_MS, 2.5 * gap) if timer else max(tick * 1.15, 0.9 * gap)  # with a timer: early is free
        if ms > window:
            return  # not yet: a later tick will do it
        if notify and not timer:
            return  # no timer: the tick does it
        value = self._clip_trim(track, fired)
        if self._trim_param(track) is None:
            self._lv_pre[track] = (fired, None, False)  # no trim Utility on this track: nothing to set
            return
        self._lv_pre[track] = (fired, value, False)
        delay = ms - LV_EARLY_MS
        if notify:
            delay = max(delay, 1.0)  # inside the notification: always through the timer
        self._lv_diag("%s: next clip %d starts in %d ms (tick %d ms, longest %d ms), %s%s" % (
            track.name, fired + 1, ms, tick, gap, "timer in %d ms" % delay if timer and (delay > 8 or notify) else "set now",
            " (at launch)" if notify else ""))
        if timer and (delay > 8 or notify):
            asked_at, asked = time.time(), delay
            def apply(track=track, fired=fired, value=value, asked_at=asked_at, asked=asked):
                try:
                    started = track.playing_slot_index == fired
                    if getattr(track, "fired_slot_index", -1) == fired or started:
                        pre = self._lv_pre.get(track)
                        if pre is not None and pre[0] == fired:
                            self._lv_pre[track] = (fired, value, True)
                        self._trim_set(track, value)
                        self._lv_diag("%s: timer fired after %d ms (asked %d)%s" % (
                            track.name, (time.time() - asked_at) * 1000.0, asked, " - clip had ALREADY STARTED" if started else ", before the start"))
                except Exception:
                    pass
            try:
                handle = timer(callback=apply, interval=int(delay), repeat=False)
                handle.start()
                self._lv_timers.append(handle)
                del self._lv_timers[:-32]
                return
            except Exception:
                self._lv_no_timer = True
        self._lv_pre[track] = (fired, value, True)
        self._trim_set(track, value)

    def _lv_diag(self, text):
        """Launch-volume timing notes in Live's log (the first LV_DIAG_LINES clip changes)."""
        count = getattr(self, "_lv_diag_n", 0)
        if count >= LV_DIAG_LINES:
            return
        self._lv_diag_n = count + 1
        if count == 0:
            self.log_message(LOG_PREFIX + "lv timing - Live timer %s" % ("available" if self._lv_timer_class() else "NOT available (tick only)"))
        self.log_message(LOG_PREFIX + "lv timing - " + text)

    def _lv_listen_fired(self):
        """Every track: hear a clip launch the moment it happens (not a tick later), so a clip
        that starts within ~0.1 s still gets its volume in time."""
        regs = self._lv_fire_regs
        self._forget(regs)
        for track in self.song().visible_tracks:
            try:
                self._observe(regs, track, "fired_slot_index", Notify(self._lv_on_fired, track))
            except Exception:
                pass

    def _lv_on_fired(self, track):
        try:
            self._lv_lead(track, track.playing_slot_index, track.mixer_device.volume, notify=True)
        except Exception:
            pass

    def _lv_timer_class(self):
        """Live's one-shot timer, if this Live has it (else None: the tick does it)."""
        if getattr(self, "_lv_no_timer", False):
            return None
        base = getattr(Live, "Base", None)
        return getattr(base, "Timer", None) if base is not None else None

    def _lv_poll(self):
        """Every tick: a queued clip with a volume of its own gets it just before it starts
        (_lv_lead), so its first beat doesn't sound at the old one; if it started anyway, now.
        Runs from the tick: Live doesn't allow changing a parameter inside its own notification."""
        seen, vols = self._lv_seen, self._lv_vols
        now_s = time.time()
        last = getattr(self, "_lv_last_tick", None)
        if last is not None and 0 < now_s - last < 1.0:  # how often the tick runs (for the look-ahead)
            gap_ms = (now_s - last) * 1000.0
            self._lv_tick_ms = 0.8 * getattr(self, "_lv_tick_ms", 100.0) + 0.2 * gap_ms
            self._lv_tick_max = max(gap_ms, 0.98 * getattr(self, "_lv_tick_max", gap_ms))  # the longest recent gap
        self._lv_last_tick = now_s
        for track in self.song().visible_tracks:
            try:
                playing = track.playing_slot_index
                param = track.mixer_device.volume
            except Exception:
                continue
            try:
                self._lv_lead(track, playing, param)
            except Exception:
                pass
            if seen.get(track) != playing:
                seen[track] = playing
                self._lv_pre.pop(track, None)
                if playing is not None and playing >= 0:
                    try:
                        trim = self._trim_param(track)
                        if trim is not None:
                            value = self._clip_trim(track, playing)
                            if abs(self._trim_db(trim) - value) > 0.05:
                                self._lv_diag("%s: clip %d STARTED before its trim was set (%.1f -> %.1f dB): late" % (track.name, playing + 1, self._trim_db(trim), value))
                                self._trim_set(track, value)
                    except Exception:
                        pass
                vols[track] = float(param.value)

    def _flash_title(self, text):
        self._title_flash = text
        self._draw_labels(self._page)
        self.schedule_message(10, self._end_title_flash)

    def _end_title_flash(self):
        self._title_flash = None
        if self._page in (PAGE_FX, PAGE_MASTER):
            self._draw_labels(self._page)

    def _toggle_reset(self, track=None):
        """Push 16: arm the reset (fires on the next bar / beat), or cancel it.
        track: only that track (track FX); None: everything (master FX)."""
        if not self._reset_armed:
            self._reset_scope = track
        if self._reset_armed:
            self._reset_armed = False
            self._reset_due = None
            self._reset_timed = False  # a scheduled timer finds it cancelled and does nothing
            self.show_message(MSG_PREFIX + "reset cancelled")
        else:
            self._reset_timed = False
            song = self.song()
            if RESET_QUANTIZE == "now" or not song.is_playing:
                self._full_reset(tracks=[track] if track is not None else None)
                return
            unit = self._bar_length() if RESET_QUANTIZE == "bar" else 1.0
            now = song.current_song_time
            self._reset_due = (int(now / unit) + 1) * unit
            self._reset_armed = True
            self.show_message(MSG_PREFIX + "%s reset armed - fires on the next %s" % ("track" if track is not None else "full", RESET_QUANTIZE))
        self._ring_cache.pop(self._reset_push(), None)
        if self._page in (PAGE_FX, PAGE_MASTER):
            self._draw_ring(self._reset_push())
            self._draw_labels(self._page)

    def _check_reset(self):
        """Every tick: fire the armed reset when its downbeat is less than half a
        tick away (so it lands within ~50 ms); the glide itself starts exactly on it."""
        if not self._reset_armed:
            return
        song = self.song()
        if not song.is_playing:
            return
        now = song.current_song_time
        timer = self._lv_timer_class()
        if timer is not None and not getattr(self, "_reset_timed", False):
            ms = (self._reset_due - now) * 60000.0 / max(1.0, float(song.tempo))
            if 8 < ms <= max(LV_LEAD_MS, 2.5 * getattr(self, "_lv_tick_max", 100.0)):  # close: Live's timer fires it on the downbeat
                due, armed_at = self._reset_due, self._reset_due
                def fire(due=due):
                    if self._reset_armed and self._reset_due == due:  # still armed (not cancelled)
                        self._reset_armed = False
                        self._reset_due = None
                        self._reset_timed = False
                        scope = getattr(self, "_reset_scope", None)
                        self._full_reset(t0=due, tracks=[scope] if scope is not None else None)
                        self._glide_timer_start()
                try:
                    handle = timer(callback=fire, interval=int(ms - LV_EARLY_MS) if ms > LV_EARLY_MS + 1 else 1, repeat=False)
                    handle.start()
                    self._lv_timers.append(handle)
                    self._reset_timed = True
                    return
                except Exception:
                    self._lv_no_timer = True
        if getattr(self, "_reset_timed", False):
            if now < self._reset_due + 0.5:
                return  # the timer fires it
            self._reset_timed = False  # it didn't: the tick does it
        half_tick = song.tempo / 60.0 * 0.05  # 50 ms in beats
        if now >= self._reset_due - half_tick:
            due = self._reset_due
            self._reset_armed = False
            self._reset_due = None
            scope = getattr(self, "_reset_scope", None)
            self._full_reset(t0=max(due, now) if now < due + 1.0 else None, tracks=[scope] if scope is not None else None)
            self._glide_timer_start()

    def _fx_reset_tracks(self):
        """(1 Dec) What the FX pages' push 16 resets: Trk FX = its track; Main FX = every track and the Main track."""
        if self._page == PAGE_FX:
            track = self._fx_target()
            return [track] if track is not None else []
        return self._every_track()  # (13 Dec, fxreset) folded groups' members too

    def _fx_full_reset(self, start):
        """(1 Dec) push 16 on the FX pages: back to the starting point (white) or the snapshot (amber).
        Main FX = everything: also Speed and Pitch (their start / saved values, the same 1-beat glide)."""
        self._mo_stop_all()  # (6 Dec) motion loops stop
        self._extra_glides = []  # (6 Dec) glides still running (FX drift) would drag the effects off again after the reset
        self.__dict__.get("_drift_touched", {}).clear()
        if self._page == PAGE_MASTER:
            try:
                self._frz_reset()  # (5 Dec) Freeze is part of the full reset
                self._frzp_reset(start)  # ...and the Freeze rack's Pro-R controls
            except Exception as error:
                self.log_message(LOG_PREFIX + "reset freeze: %r" % (error,))
        tracks = self._fx_reset_tracks()
        if not tracks:
            return
        whole = self._page == PAGE_MASTER
        if whole:
            data = self._mfx_data()
            for index, key in ((MFX_SPEED, "speed"), (MFX_PITCH, "pitch")):
                target = data["start"].get(key) if start else data["saved"].get(key, data["start"].get(key))
                try:
                    if target is not None and self._mfx_value(index) is not None:
                        self._mfx_glide(index, float(target), beats=self.__dict__.get("_rs_glide"))
                except Exception as error:
                    self.log_message(LOG_PREFIX + "reset %s: %r" % (key, error))
        if not start:
            self._full_reset(tracks=None if whole else tracks, beats=self.__dict__.get("_rs_glide"))
            return
        changes = []
        for track in tracks:
            rack = self._find_rack(track)
            begin = self._start(track) or self._stored_snapshot(track)
            if rack is not None and begin is not None and begin[1]:
                for param, value in zip(list(rack.parameters)[1:], begin[1]):
                    try:
                        changes.append((param, param.value, max(param.min, min(param.max, value))))
                    except Exception:
                        pass
            for param, _ in self._mix_target(track):
                value = self._param_lookup(self._baseline.get(track, []), param)
                if value is not None:
                    try:
                        changes.append((param, param.value, value))
                    except Exception:
                        pass
        moved = sum(1 for _p, a, b in changes if abs(float(a) - float(b)) > 1e-6)
        self.log_message(LOG_PREFIX + "%s FX reset to the start: %d values on %d tracks moved" % (
            "Main" if whole else "Trk", moved, len(tracks)))  # (13 Dec, fxreset) the log shows the reset happened
        self._apply_changes(changes, None, self.__dict__.get("_rs_glide"))
        label = "ALL TO START" if whole else "TRACK TO START"
        self._flash_title(label)
        self.show_message(MSG_PREFIX + ("every track and Main" if whole else tracks[0].name) + " back to the starting point")
        self._ring_cache = {}
        if self._page in (PAGE_FX, PAGE_MASTER):
            self._draw_all()

    def _fx_reset_amber(self):
        """(1 Dec) Does a snapshot differ from the starting point (then the amber crosshair shows)? Cached 1 s."""
        key = (self._page, self._fx_target() if self._page == PAGE_FX else None)
        cached = self.__dict__.get("_fxamb")
        now = time.time()
        if cached and cached[0] == key and now - cached[2] < 1.0:
            return cached[1]
        differs = False
        if self._page == PAGE_MASTER:   # Speed / Pitch saved away from their start
            try:
                data = self._mfx_data()
                differs = any(data["saved"].get(k) is not None and abs(float(data["saved"][k]) - float(data["start"].get(k, 0))) > 1e-4
                              for k in ("speed", "pitch"))
            except Exception:
                pass
        for track in ([] if differs else self._fx_reset_tracks()):
            try:
                stored = self._defaults_of(track)
                begin = self._start(track) or self._stored_snapshot(track)
                if stored and begin and any(abs(a - b) > 1e-4 for a, b in zip(stored[1], begin[1])):
                    differs = True
                    break
                for param, value in self._mix_target(track):
                    first = self._param_lookup(self._baseline.get(track, []), param)
                    if first is not None and abs(first - value) > 1e-4:
                        differs = True
                        break
                if differs:
                    break
            except Exception:
                pass
        self._fxamb = (key, differs, now)
        return differs

    def _full_reset(self, t0=None, tracks=None, beats=None):
        """Everything back to the snapshot stored in the set: every rack's macros
        and every volume / send, on all tracks and the master. A track without a
        snapshot: its rack goes to variation 1 and its mix to the values when the
        script started. Mutes and clips are left alone."""
        if tracks is None:
            if SCENE_SWAP:
                self._swap_end("Reset all")  # (15 Dec, 2c) a full reset ends the A / B swap
            self._mo_stop_all()  # (6 Dec) a full reset stops the motion loops (one track's reset leaves them)
            self._extra_glides = []  # (6 Dec) and the glides still running (FX drift) - they would drag the effects off again
            self.__dict__.get("_drift_touched", {}).clear()
        song = self.song()
        changes = []
        if tracks is None and "_city_ev" in self.__dict__:
            self._city_ev["reset"] += 1  # (5 Dec) the city view goes home
        for track in (tracks if tracks is not None else self._every_track()):  # (13 Dec, fxreset) folded members too
            rack = self._find_rack(track)
            stored = self._defaults_of(track)
            if rack is not None and stored is not None and stored[1]:
                macros = list(rack.parameters)[1:]
                for param, value in zip(macros, stored[1]):
                    try:
                        changes.append((param, param.value, max(param.min, min(param.max, value))))
                    except Exception:
                        pass
            elif rack is not None:
                try:
                    if rack.variation_count > 0:
                        macros = list(rack.parameters)[1:]
                        starts = [p.value for p in macros]
                        rack.selected_variation_index = 0
                        rack.recall_selected_variation()
                        changes += [(p, a, p.value) for p, a in zip(macros, starts)]
                except Exception as error:
                    self.log_message(LOG_PREFIX + "reset rack: %r" % (error,))
            for param, value in self._mix_target(track):
                try:
                    changes.append((param, param.value, value))
                except Exception:
                    pass
        self._apply_changes(changes, t0, beats)
        label = "TRACK RESET" if tracks is not None else "ALL RESET"
        self._flash_title(label)
        self.show_message(MSG_PREFIX + label)
        self._ring_cache = {}
        if self._page in (PAGE_FX, PAGE_MASTER):
            self._draw_all()


    def update_display(self):
        if self.__dict__.get("_gone"):   # (1 Dec) a shut-down copy (after a reload) does nothing
            return
        if PROFILE_MS:
            self._profiled_display()
            return
        self._update_display_body()


    def _profiled_display(self):
        """update_display with timings: each step, plus the listener calls since the last tick."""
        steps = []
        t = time.time()
        for name, fn in self._tick_steps():
            t1 = time.time()
            fn()
            steps.append((time.time() - t1, name))
        total = time.time() - t
        slow = [x for x in PROFILE_SLOW if x[0] * 1000 >= PROFILE_MS]
        if total * 1000 >= PROFILE_MS or slow:
            parts = ", ".join("%s %.0f" % (n, d * 1000) for d, n in steps if d * 1000 >= 1)
            calls = ", ".join("%s %.0f" % (n, d * 1000) for d, n in sorted(slow, reverse=True)[:6])
            self.log_message(LOG_PREFIX + "SLOW tick %.0f ms [%s]%s" % (total * 1000, parts, (" listeners: " + calls) if calls else ""))
        del PROFILE_SLOW[:]

    def _lv_poll_safe(self):
        try:
            self._lv_poll()
        except Exception:
            pass

    def _fxh_scan_safe(self):
        try:
            self._fxh_scan()
        except Exception as error:
            self.log_message(LOG_PREFIX + "DJ FX helper: %r" % (error,))

    def _tick_steps(self):
        """(13 Dec) The steps of one tick, in order - ONE list for both ways of ticking. Before, the profiled way
        (PROFILE_MS > 0, which is always on) had its own copy without the move log and the clip play modes: the move log
        only reached the file when a MARK forced it, and Once / Passes / Part never ran in Live."""
        return (("live tick", lambda: OptimizedControlSurface.update_display(self)), ("turned", self._turned_tick),
                ("lid", self._lid_tick_safe), ("sound", self._sound_watch),
                ("move log", self._mv_tick_safe),  # (11 Dec) the move log
                ("play modes", self._play_tick_safe),  # (11 Dec) clip play modes
                ("fb log", self._ctl.flush_log),  # the controller's debug notes (E16 screen timings; off)
                ("beats", self._ctl.send_metre),  # cheap: only sends when the time signature changed
                ("tablet", self._phone_poll),  # the phone page (never waits)
                ("jobs", self._task_poll),
                ("drivers", self._driver_watch),  # (15 Dec, generic step 2) a new driver file: the script restarts  # a developer job left in the script folder (off in the release: TASK_CHANNEL)
                ("trim", self._lv_poll_safe), ("fx helper", self._fxh_scan_safe), ("rest", self._update_display_rest))

    def _update_display_body(self):
        for name, fn in self._tick_steps():
            fn()

    def _send_midi(self, midi_event_bytes, *args, **kwargs):
        """Every message to the controller goes out here; its driver may hold some back (e.g. the E16 turned: none of
        the knob screens go out, they'd be sideways)."""
        ctl = self.__dict__.get("_ctl")
        if ctl is not None and ctl.drops(midi_event_bytes):
            return True
        return super(SeihQN4x4, self)._send_midi(midi_event_bytes, *args, **kwargs)

    def _turned_info(self):
        """What the turned E16's screen shows: tempo, signature, beat, play state, page, freeze."""
        song = self.song()
        num, den, t = self._bb_metre()  # (11 Dec) the box outlines follow the held metre too
        tempo = float(song.tempo)
        playing = bool(song.is_playing)
        if playing:  # Live draws ~10x a second: aim at the middle of the next tick, so a beat shows up on time on average
            t += min(TURNED_LOOKAHEAD_MAX, self.__dict__.get("_tick_dt", 0.0) / 2.0) * tempo / 60.0
        beats_per_bar = num * 4.0 / den
        beat = int((t % beats_per_bar) // (4.0 / den)) + 1
        if self._ctl.has("beat_boxes"):
            beat = 0  # v36: the E16 fills the beat boxes itself, on its own clock (the screen isn't sent every beat)
        frz = int(round(float(self.__dict__.get("_frz_amt", 0.0) or 0.0) * 100))
        return (int(round(tempo)), num, den, beat, playing, PAGE_NAMES[self._page], frz,  # (9 Dec, SeihQN) whole BPM: a new screen only per whole BPM
                self.__dict__.get("_lid_state") == "on")  # (8 Dec) LID on the screen: the Mac stays awake with the lid shut




    # ------------------------------------------------------------------ sound watch (9 Dec)

    def _sound_watch(self):
        """Peaks of the main output and Live's CPU load into the log (cheap: three reads a tick)."""
        if not SOUND_WATCH or self.__dict__.get("_gone"):
            return
        try:
            song = self.song()
            if not song.is_playing:
                self._snd_prev = 0.0
                return
            main = song.master_track
            lv = max(float(getattr(main, "output_meter_left", 0.0) or 0.0), float(getattr(main, "output_meter_right", 0.0) or 0.0))
            prev = self.__dict__.get("_snd_prev", 0.0)
            self._snd_prev = lv
            cpu_avg = cpu_peak = None
            app = self.__dict__.get("_snd_app")
            if app is None:
                try:
                    import Live
                    app = self._snd_app = Live.Application.get_application()
                except Exception:
                    app = self._snd_app = False
            if app:
                cpu_avg = getattr(app, "average_process_usage", None)
                cpu_peak = getattr(app, "peak_process_usage", None)
                # (a fraction 0..1; if Live gives percent, scaled down)
                cpu_avg = None if cpu_avg is None else (float(cpu_avg) / 100.0 if float(cpu_avg) > 1.5 else float(cpu_avg))
                cpu_peak = None if cpu_peak is None else (float(cpu_peak) / 100.0 if float(cpu_peak) > 1.5 else float(cpu_peak))
            loud = lv >= SOUND_PEAK or lv - prev >= SOUND_JUMP
            hot = cpu_peak is not None and float(cpu_peak) >= SOUND_CPU
            now = time.time()
            if (loud or hot) and now - self.__dict__.get("_snd_said", 0.0) >= SOUND_GAP_S:
                self._snd_said = now
                what = []
                if loud:
                    what.append("main %.2f (tick before %.2f)" % (lv, prev))
                if cpu_peak is not None:
                    what.append("cpu %d%% peak, %d%% avg" % (round(float(cpu_peak) * 100), round(float(cpu_avg or 0) * 100)))
                self.log_message(LOG_PREFIX + "sound %s at song %.2f: %s" % ("PEAK" if loud else "CPU", float(song.current_song_time), ", ".join(what)))
        except Exception as error:
            if not self.__dict__.get("_snd_err"):
                self._snd_err = True
                self.log_message(LOG_PREFIX + "sound watch: %r" % (error,))

    # ------------------------------------------------------------------ lid closed, keep playing (8 Dec)

    def _lid_load(self, folder):
        data = local_read(folder)
        mode = LID_DEFAULT  # not kept in the file: every Live start begins off
        try:
            import builtins
            mode = str(builtins.__dict__.get("_e16dj_lid", LID_DEFAULT))  # ... but a reload keeps it (this Live run only)
        except Exception:
            pass
        self._lid_mode = mode if mode in LID_CHOICES else LID_DEFAULT
        last = str(data.get("lid_on", "open"))
        self._lid_last_on = last if last in ("open", "play") else "open"
        self._lid_state = "?"  # on (lid-sleep blocked) / off / setup (the sudo rule is missing) / ? (not known yet)
        self._lid_want = None  # what was last asked of pmset
        self._lid_token = None
        self._lid_busy = False
        self._lid_stopped_at = None
        self._lid_beat_at = 0.0
        self._lid_check_at = 0.0

    def _lid_set(self, mode):
        if mode not in LID_CHOICES:
            return
        self._lid_mode = mode
        try:
            import builtins
            builtins.__dict__["_e16dj_lid"] = mode  # for a reload; Live's next start begins off again
        except Exception:
            pass
        if mode != "off" and mode != self._lid_last_on:
            self._lid_last_on = mode
            self._local_write(lid_on=mode)  # which "on" Shift + push 14 brings back, kept for next time
        self.log_message(LOG_PREFIX + "lid closed: %s" % {"off": "the Mac sleeps", "open": "keep playing while Live is open",
                                                        "play": "keep playing while playing"}[mode])
        self._ctl.info_changed()

    def _lid_toggle(self):
        """Shift + push 14: off <-> the last on choice (while Live is open / while playing)."""
        self._lid_set("off" if self._lid_mode != "off" else self._lid_last_on)
        self.show_message(MSG_PREFIX + "lid closed = %s" % ("Mac sleeps" if self._lid_mode == "off" else "keep playing"))

    def _lid_cell(self):
        return {"mode": self.__dict__.get("_lid_mode", LID_DEFAULT), "state": self.__dict__.get("_lid_state", "?")}

    def _lid_wanted(self, now):
        mode = self.__dict__.get("_lid_mode", "off")
        if mode == "open":
            return True
        if mode == "play":
            if self.song().is_playing:
                self._lid_stopped_at = None
                return True
            if self._lid_stopped_at is None:
                self._lid_stopped_at = now
            return now - self._lid_stopped_at < LID_PLAY_GRACE_S  # a short stop doesn't send a closed Mac to sleep
        return False

    def _lid_tick_safe(self):
        try:
            self._lid_tick()
        except Exception as error:
            if not self.__dict__.get("_lid_err_said"):
                self._lid_err_said = True
                self.log_message(LOG_PREFIX + "lid: %r" % (error,))

    def _lid_tick(self):
        if "_lid_mode" not in self.__dict__ or self.__dict__.get("_gone"):
            return
        now = time.time()
        said = self.__dict__.pop("_lid_said", None)  # (from the lid thread: Live's own calls stay on this one)
        if said:
            self.log_message(LOG_PREFIX + "" + said)
        want = self._lid_wanted(now)
        if self._lid_busy:
            return
        if want != self._lid_want:
            self._lid_want = want
            self._lid_busy = True
            self._lid_spawn(self._lid_apply, want)
        elif want and self._lid_state == "on" and now - self._lid_beat_at >= 1.0:
            self._lid_beat_at = now
            self._lid_beat()
        # (8 Dec, SeihQN heard crackles) no periodic pmset check any more: every command started from Live forks
        # Live itself (GBs, real-time audio threads), which can glitch the audio. pmset only runs on a change.

    def _lid_spawn(self, fn, *args):
        def run():
            try:
                fn(*args)
            except Exception as error:
                self._lid_note = "lid: %r" % (error,)
            finally:
                self._lid_busy = False
        thread = threading.Thread(target=run, name="seihqn4x4-lid")
        thread.daemon = True
        thread.start()

    def _lid_run(self, args, timeout=5):
        """A command, waited for (only ever in the lid thread). (returncode, output)."""
        import subprocess
        res = subprocess.run(args, capture_output=True, text=True, timeout=timeout)
        return res.returncode, (res.stdout or "") + (res.stderr or "")

    def _lid_now(self):
        """Is lid-sleep blocked right now? True / False / None (unknown)."""
        if not LID_ACTIVE:
            return None
        code, out = self._lid_run([LID_PMSET, "-g"])
        for line in out.splitlines():
            parts = line.split()
            if len(parts) >= 2 and parts[0].lower() == "sleepdisabled":
                return parts[1] == "1"
        return False if code == 0 else None

    def _lid_pmset(self, on):
        if not LID_ACTIVE:
            return True
        code, out = self._lid_run(["/usr/bin/sudo", "-n", LID_PMSET, "-a", "disablesleep", "1" if on else "0"])
        if code != 0:
            self._lid_note = out.strip()[:120]
        return code == 0

    def _lid_hb_write(self, what):
        if not LID_ACTIVE or not self._lid_token:
            return
        with open(LID_HB, "w") as handle:
            handle.write("%s %s\n" % (what, self._lid_token))

    def _lid_apply(self, want):
        old = self._lid_state
        if want:
            self._lid_token = "%08x" % random.getrandbits(32)
            self._lid_hb_write("alive")  # a new watchdog: the old one (a reload's) sees another token and leaves quietly
            if self._lid_pmset(True):
                if LID_ACTIVE:
                    import subprocess
                    subprocess.Popen(["/bin/bash", "-c", LID_WATCH, "lidwatch", self._lid_token, LID_HB, str(LID_HANG_S)],
                                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                     close_fds=True, start_new_session=True)
                self._lid_state = "on"
            else:
                self._lid_hb_gone()
                self._lid_state = "setup"
        else:
            self._lid_hb_gone()
            now = self._lid_now()
            if now is False:
                self._lid_state = "off"
            else:
                self._lid_state = "off" if self._lid_pmset(False) else ("setup" if now else "?")
        if self._lid_state != old:
            self._lid_said = {"on": "lid closed: the Mac stays awake", "off": "lid closed: the Mac sleeps",
                              "setup": "lid closed: needs the one-time sudo rule (%s)" % self.__dict__.get("_lid_note", ""),
                              "?": "lid closed: state unknown"}[self._lid_state]
            self._ctl.info_changed()

    def _lid_hb_gone(self):
        token, self._lid_token = self._lid_token, None
        if LID_ACTIVE and token:
            try:
                os.remove(LID_HB)  # the watchdog leaves quietly: the script itself switched lid-sleep back on
            except OSError:
                pass

    def _lid_beat(self):
        if LID_ACTIVE and self._lid_token:
            try:
                os.utime(LID_HB, None)
            except OSError:
                try:
                    self._lid_hb_write("alive")
                except Exception:
                    pass

    def _lid_check(self):
        """Every 10 s: what pmset says (the desktop file or Terminal may have changed it)."""
        now = self._lid_now()
        if now is None:
            return
        state = "on" if now else ("setup" if self._lid_state == "setup" else "off")
        if state != self._lid_state:
            self._lid_state = state
            self._ctl.info_changed()

    def _lid_bye(self):
        try:
            if self.__dict__.get("_lid_token") and self.__dict__.get("_lid_state") == "on":
                self._lid_hb_write("bye")
        except Exception:
            pass



    def _turned_phase_t(self, t):
        """(8 Dec) The beat boxes count Live's own bars, as the Mixer's playing clips blink (SeihQN: in step with that).
        (Counting from the section's clock was tried at 11:29 and taken back.)"""
        return t - self._bar_shift()  # (10 Dec) Live's own bar lines (its metronome), not multiples of the bar from beat 0



    def _bb_metre(self, song_pos=None):
        """(11 Dec) The metre the beat boxes show: the song's, or the old one until a new scene lands (`_bb_hold`).
        Returns (num, den, phase position) with the phase position counted from that metre's bar lines."""
        song = self.song()
        hold = self.__dict__.get("_bb_hold")
        if song_pos is None:
            song_pos = float(song.current_song_time)
        if hold is not None:
            if song.is_playing and song_pos < hold["until"] - 0.02:
                return hold["num"], hold["den"], song_pos - hold["shift"]
            self._bb_hold = None
            self.log_message(LOG_PREFIX + "beat boxes: now %d/%d, the new scene is in (song %.2f)"
                             % (int(getattr(song, "signature_numerator", 4) or 4), int(getattr(song, "signature_denominator", 4) or 4), song_pos))
        return (int(getattr(song, "signature_numerator", 4) or 4), int(getattr(song, "signature_denominator", 4) or 4),
                self._turned_phase_t(song_pos))


    def _turned_tick(self):
        """(8 Dec) First thing in every tick (before the tablet build): the turned E16's info screen, and how far apart
        Live's ticks are (the beat is drawn half a tick ahead)."""
        now = time.time()
        last = self.__dict__.get("_tick_last")
        self._tick_last = now
        if last is not None and 0.0 < now - last < 0.3:
            self._tick_dt = 0.8 * self.__dict__.get("_tick_dt", now - last) + 0.2 * (now - last)
        try:
            self._ctl.tick()  # the controller's info screen and beat boxes (E16 turned)
        except Exception as error:
            if not self.__dict__.get("_turned_err"):
                self._turned_err = True
                self.log_message(LOG_PREFIX + "turned screen: %r" % (error,))

    def _update_display_rest(self):
        try:
            self._sync_check()  # (6 Dec) diagnosis: clip positions against the clock every 4 bars
        except Exception as error:
            if not self.__dict__.get("_sync_err"):
                self._sync_err = True
                self.log_message(LOG_PREFIX + "clock check: %r" % (error,))
        st = self.__dict__.get("_mo_state")
        if st and (st["loops"] or st["rec"] is not None) and self.__dict__.get("_mo_t") is None:
            try:
                self._mo_tick()  # (6 Dec) motion loops without Live's timer: on the display tick (coarser)
            except Exception:
                pass
        if self._page == PAGE_STRIPS:
            for track in self.song().visible_tracks:  # play again remembers what each track played last
                self._remember_playing(track)
        if self._page == PAGE_TRACK_CLIPS and self._ctl.has("clips_screen"):
            self._draw_all()  # volume changed in Live (cached: only changes go out)
            self._ctl.draw_clips()  # also ends the volume shown after a turn
        if self._vol_show and time.time() >= self._vol_show[1]:
            self._vol_show = None  # back to the name
            if self._page in CLIP_PAGES:
                self._draw_grid_screen()
        self._ctl.tick_screen()  # the controller's own slow screen updates (E16: progress lines)
        self._check_reset()
        self._step_glide()
        try:
            self._var_check()
        except Exception:
            pass
        if self._reset_armed and self._page in (PAGE_FX, PAGE_MASTER):
            song = self.song()
            blink = int(song.current_song_time * 4) % 2 == 0 if song.is_playing else True
            if blink != self._blink:
                self._blink = blink
                self._draw_ring(self._reset_push())

    def _step_glide(self):
        """Every ~100 ms: move gliding parameters one step towards their targets."""
        self._glide = self._advance_glide(self._glide)
        if self._extra_glides:
            self._extra_glides = [g for g in map(self._advance_glide, self._extra_glides) if g]

    def _advance_glide(self, glide):
        """One step of one glide; returns what's left of it (or None).
        A parameter you turn yourself during the glide is left alone."""
        if not glide:
            return None
        song = self.song()
        progress = 1.0
        if song.is_playing:
            progress = (song.current_song_time - glide["t0"]) / glide["beats"]  # < 0: before the downbeat
        progress = max(0.0, min(1.0, progress))
        remaining = []
        for move in glide["moves"]:
            param, start, target, last = move
            try:
                if abs(param.value - last) > 1e-6:
                    continue  # moved by hand: stop gliding it
                value = target if progress >= 1.0 else start + (target - start) * progress
                param.value = value
                move[3] = param.value
                if progress < 1.0:
                    remaining.append(move)
            except Exception:
                pass
        return {"moves": remaining, "t0": glide["t0"], "beats": glide["beats"]} if remaining else None

    # ------------------------------------------------------------------ page 7: strips (4 tracks side by side)

    def _strip_vis(self):
        """The visible tracks (cached while a tablet state is built)."""
        memo = getattr(self, "_si_memo", None)
        if memo is not None:
            if "vis" not in memo:
                memo["vis"] = list(self.song().visible_tracks)
            return memo["vis"]
        return list(self.song().visible_tracks)

    def _strip_tracks(self):
        tracks = self._strip_vis()
        if self._strip_offset < 0:  # scrolled fully left: the group column, then tracks 1-3 (27 Nov)
            return [STRIP_GROUP] + tracks[:STRIP_TRACKS - 1]
        return tracks[self._strip_offset:self._strip_offset + STRIP_TRACKS]

    # ---------- jobs from a developer tool: a task file in this folder, a fixed list of actions, preview first
    TASK_CHANNEL = False  # (release) off: a developer tool, not part of SeihQN 4x4 (True = look for TASK_FILE every ~2 s)
    TASK_FILE, RESULT_FILE = "dev_task.json", "dev_result.json"
    TASK_ACTIONS = ("rename_clips", "overview", "add_trims", "build_fx_rack", "fx_rack_macros", "trims_last", "rename_fx_racks",
                    "scene_settings")  # (13 Dec, scenejob) launch settings for many scenes at once

    def _task_poll(self):
        if not self.TASK_CHANNEL:  # (release) the job channel is off
            return
        self._task_tick = getattr(self, "_task_tick", 0) + 1
        if self._task_tick % 20:
            return
        folder = os.path.dirname(os.path.abspath(__file__))
        path = os.path.join(folder, self.TASK_FILE)
        if not os.path.exists(path):
            return
        result = {}
        try:
            with open(path) as handle:
                task = json.load(handle)
            os.remove(path)  # each task runs once
            result = {"id": task.get("id"), "action": task.get("action"), "mode": task.get("mode", "preview")}
            if task.get("action") not in self.TASK_ACTIONS:
                raise ValueError("unknown action %r" % (task.get("action"),))
            with self.component_guard():
                if task["action"] == "overview":
                    result["done"] = self._write_overview()
                elif task["action"] == "add_trims":
                    result.update(self._task_add_trims(task))
                elif task["action"] == "build_fx_rack":
                    result.update(self._task_build_fx_rack(task))
                elif task["action"] == "fx_rack_macros":
                    result.update(self._task_fx_rack_macros(task))
                elif task["action"] == "trims_last":
                    result.update(self._task_trims_last(task))
                elif task["action"] == "rename_fx_racks":
                    result.update(self._task_rename_fx_racks(task))
                elif task["action"] == "scene_settings":
                    result.update(self._task_scene_settings(task))
                else:
                    result.update(self._task_rename_clips(task))
        except Exception as error:
            result["error"] = str(error)
        try:
            with open(os.path.join(folder, self.RESULT_FILE), "w") as handle:
                json.dump(result, handle, indent=1)
        except Exception as error:
            self.log_message(LOG_PREFIX + "could not write the task result: %r" % (error,))

    def _task_scene_settings(self, task):
        """(13 Dec, scenejob) Launch settings for many scenes at once, e.g. {"set": {"legato": 2, "again": 1},
        "scenes": "all" | [1-based scene numbers]}. Keys and option indexes as SCENE_CFG_KEYS / SCENE_CFG_OPTIONS
        (legato = Start: 0 Free, 1 Scene clock, 2 Section clock; again = Push: 1 Restart in position).
        Writes the CURRENT settings, as a turn on the controller does (_scene_cfg_set -> SCENECUR_KEY in the Song's data, so
        they survive Save + reopen). The saved (amber, long-push) settings only with "also_saved": true; the sections'
        own settings (SECDATA_KEY) only with "sections": true. mode "preview": only list; mode "apply": refuses unless
        "expect" == the number of scenes (+ sections) that change."""
        want = task.get("set")
        if not isinstance(want, dict) or not want:
            raise ValueError("no settings in \"set\"")
        values = {}
        for key, value in want.items():
            if key not in SCENE_CFG_KEYS:
                raise ValueError("unknown setting %r (keys: %s)" % (key, ", ".join(SCENE_CFG_KEYS)))
            value = int(value)
            if not 0 <= value < self._scene_cfg_count(key):
                raise ValueError("%s: %d is out of range 0-%d" % (key, value, self._scene_cfg_count(key) - 1))
            values[key] = value
        also_saved = bool(task.get("also_saved"))
        scenes = list(self.song().scenes)
        pick = task.get("scenes", "all")
        if pick == "all":
            numbers = list(range(1, len(scenes) + 1))
        elif isinstance(pick, list) and pick:
            numbers = []
            for n in pick:
                n = int(n)
                if not 1 <= n <= len(scenes):
                    raise ValueError("scene %d does not exist (1-%d)" % (n, len(scenes)))
                if n not in numbers:
                    numbers.append(n)
        else:
            raise ValueError("\"scenes\" must be \"all\" or a list of scene numbers (1-based)")
        targets = [("scene", n, scenes[n - 1], (getattr(scenes[n - 1], "name", "") or "").strip()) for n in numbers]
        if task.get("sections"):
            targets += [("section", sec.number, sec, "%s (scenes %d-%d)" % (sec.name, sec.first + 1, sec.last + 1))
                        for sec in self._sections()]

        def txt(key, value):
            return "%d %s" % (value, self._scene_cfg_text(key, value))

        rows, todo = [], []
        for kind, n, obj, name in targets:
            cur, saved = self._scene_cfg(obj), self._scene_cfg_saved(obj)
            change = any(int(cur[k]) != v for k, v in values.items())
            if also_saved:
                change = change or any(int(saved[k]) != v for k, v in values.items())
            row = {kind: n, "name": name, "change": change,
                   "now": dict((k, txt(k, int(cur[k]))) for k in values),
                   "new": dict((k, txt(k, v)) for k, v in values.items())}
            if also_saved:
                row["saved"] = dict((k, txt(k, int(saved[k]))) for k in values)
            rows.append(row)
            if change:
                todo.append((kind, n, obj, name, row))
        out = {"count": len(todo), "of": len(targets), "set": dict((k, txt(k, v)) for k, v in values.items()),
               "also_saved": also_saved, "sections": bool(task.get("sections")), "rows": rows}
        if task.get("mode") != "apply":
            self.show_message(MSG_PREFIX + "preview - %d of %d would change" % (len(todo), len(targets)))
            return out
        if int(task.get("expect", -1)) != len(todo):
            raise ValueError("expected %s to change, found %d: nothing changed (run a preview again)" % (task.get("expect"), len(todo)))
        done = 0
        for kind, n, obj, name, row in todo:
            for key, value in values.items():
                self._scene_cfg_set(obj, key, value)  # the current setting: as a turn on the controller (kept in the set)
                if also_saved:
                    self._scene_cfg_save(obj, key)  # + the saved one, as a long push on that tile
            done += 1
            self.log_message(LOG_PREFIX + "scene job: %s %d %r: %s -> %s%s" % (
                kind, n, name, ", ".join("%s %s" % (SCENE_CFG_NAMES.get(k, k), row["now"][k]) for k in values),
                ", ".join("%s %s" % (SCENE_CFG_NAMES.get(k, k), row["new"][k]) for k in values),
                " (saved too)" if also_saved else ""))
        self.log_message(LOG_PREFIX + "scene job: %d of %d changed (%s; saved %s, sections %s)" % (
            done, len(targets), ", ".join("%s = %s" % (SCENE_CFG_NAMES.get(k, k), out["set"][k]) for k in values),
            "too" if also_saved else "untouched", "too" if task.get("sections") else "untouched"))
        try:  # the controller (rings, labels) and the tablet (its next state push) show it at once
            self._ring_cache = {}
            self._draw_all()
            self._draw_labels()
        except Exception as error:
            self.log_message(LOG_PREFIX + "scene job: redraw: %r" % (error,))
        self._ws_state_at = 0.0
        out["applied"] = True
        self.show_message(MSG_PREFIX + "launch settings changed on %d scenes" % done)
        return out

    def _task_rename_clips(self, task):
        """Rename session clips with a pattern. mode "preview": only list what would change.
        mode "apply": rename, as one undo step in Live (Cmd+Z puts every name back); it refuses
        if the number of clips differs from "expect" (what the preview showed)."""
        pattern = task.get("pattern", "")
        if not pattern or len(pattern) > 200:
            raise ValueError("no usable pattern")
        rx = re.compile(pattern, re.I if "i" in task.get("flags", "i") else 0)
        replace = task.get("replace", "")
        song = self.song()
        changes = []
        for t_index, track in enumerate(song.visible_tracks):
            for s_index, slot in enumerate(track.clip_slots):
                try:
                    if not slot.has_clip:
                        continue
                    old = slot.clip.name
                    new = re.sub(r"\s{2,}", " ", rx.sub(replace, old)).strip()
                    if new != old:
                        changes.append((slot.clip, s_index + 1, t_index + 1, old, new))
                except Exception:
                    pass
        out = {"count": len(changes), "changes": [[s, t, o, n] for _, s, t, o, n in changes]}
        if task.get("mode") == "apply":
            if int(task.get("expect", -1)) != len(changes):
                raise ValueError("expected %s clips, found %d: nothing renamed (run a preview again)" % (task.get("expect"), len(changes)))
            begin, end = getattr(song, "begin_undo_step", None), getattr(song, "end_undo_step", None)
            if begin:
                begin()
            try:
                for clip, _, _, _, new in changes:
                    clip.name = new
            finally:
                if end:
                    end()
            out["applied"] = True
            out["one_undo_step"] = bool(begin)
            self.show_message(MSG_PREFIX + "renamed %d clips (Cmd+Z in Live undoes it)" % len(changes))
        else:
            self.show_message(MSG_PREFIX + "preview - %d clips would be renamed" % len(changes))
        return out

    def _task_add_trims(self, task):
        """Add the clip trim Utility ("E16 Trim", 0 dB) as the last device on every track with
        clips that has none yet. mode "preview": only list the tracks. mode "apply": add them as
        one undo step (Cmd+Z removes them all); refuses if the list differs from "expect"."""
        song = self.song()
        todo = []
        for t_index, track in enumerate(song.visible_tracks):
            try:
                if getattr(track, "is_foldable", False) or self._trim_param(track) is not None:
                    continue
                if not any(slot.has_clip for slot in track.clip_slots):
                    continue
                todo.append((track, t_index + 1, track.name))
            except Exception:
                pass
        insert = all(hasattr(track, "insert_device") for track, _, _ in todo) if todo else True
        out = {"count": len(todo), "tracks": [[n, name] for _, n, name in todo], "can_insert": insert}
        if task.get("mode") != "apply":
            self.show_message(MSG_PREFIX + "preview - a clip trim Utility would be added to %d tracks" % len(todo))
            return out
        if int(task.get("expect", -1)) != len(todo):
            raise ValueError("expected %s tracks, found %d: nothing added (run a preview again)" % (task.get("expect"), len(todo)))
        if not insert:
            raise ValueError("this Live version can't add devices from a script: add a Utility named %r at the end of each track by hand" % TRIM_NAME)
        begin, end = getattr(song, "begin_undo_step", None), getattr(song, "end_undo_step", None)
        added, problems = [], []
        if begin:
            begin()
        try:
            for track, n, name in todo:
                try:
                    count = len(track.devices)
                    device = track.insert_device("Utility", count)
                    if device is None or not hasattr(device, "parameters"):
                        device = track.devices[count]
                    device.name = TRIM_NAME
                    added.append([n, name])  # a new Utility starts at 0 dB (Live may show the new name a moment later)
                except Exception as error:
                    problems.append([n, name, str(error)])
        finally:
            if end:
                end()
        out.update({"applied": True, "added": added, "problems": problems, "one_undo_step": bool(begin)})
        self.show_message(MSG_PREFIX + "clip trim Utility added to %d tracks (Cmd+Z in Live undoes it)" % len(added))
        return out

    def _task_build_fx_rack(self, task):
        """Build the "DJ FX" Audio Effect Rack skeleton on one track (task "track": its name):
        placed before "E16 Trim", one chain with Beat Repeat (Chance 100%) in it. Plug-ins and
        the macro mappings are added by hand (a script can do neither). mode "preview": only
        report; "apply": build it as one undo step."""
        name = task.get("track", "")
        song = self.song()
        track = None
        for t in song.visible_tracks:
            if t.name == name:
                track = t
                break
        if track is None:
            raise ValueError("no track named %r" % name)
        devices = list(track.devices)
        if any(is_fx_rack_name(getattr(d, "name", "")) for d in devices):
            raise ValueError("%s already has a %r rack: nothing done" % (name, FX_RACK_NAME))
        index = len(devices)
        for n, d in enumerate(devices):
            if self._is_trim(d):
                index = n
                break
        out = {"track": name, "position": index + 1, "devices_now": [d.name for d in devices],
               "will_add": "%s (Audio Effect Rack) > chain 1 > Beat Repeat" % FX_RACK_NAME,
               "can_insert": hasattr(track, "insert_device")}
        if task.get("mode") != "apply":
            self.show_message(MSG_PREFIX + "preview - %s rack would go on %s at position %d" % (FX_RACK_NAME, name, index + 1))
            return out
        begin, end = getattr(song, "begin_undo_step", None), getattr(song, "end_undo_step", None)
        steps = []
        if begin:
            begin()
        try:
            rack = track.insert_device("Audio Effect Rack", index)
            if rack is None or not hasattr(rack, "chains"):
                rack = track.devices[index]
            try:
                rack.name = FX_RACK_NAME
                steps.append("rack added and named")
            except Exception as error:
                steps.append("rack added, naming failed: %s" % error)
            chain = None
            try:
                if not len(rack.chains):
                    rack.insert_chain(0)
                chain = rack.chains[0]
                steps.append("chain ready")
            except Exception as error:
                steps.append("could not add a chain: %s (drop Beat Repeat into the rack by hand)" % error)
            if chain is not None:
                try:
                    repeat = chain.insert_device("Beat Repeat", 0)
                    if repeat is None or not hasattr(repeat, "parameters"):
                        repeat = chain.devices[0]
                    for param in repeat.parameters:
                        if getattr(param, "name", "") == "Chance":
                            param.value = param.max
                    steps.append("Beat Repeat added (Chance 100%)")
                except Exception as error:
                    steps.append("could not add Beat Repeat: %s" % error)
        finally:
            if end:
                end()
        out.update({"applied": True, "steps": steps, "devices_after": [d.name for d in track.devices], "one_undo_step": bool(begin)})
        self.show_message(MSG_PREFIX + "%s rack built on %s (Cmd+Z in Live undoes it)" % (FX_RACK_NAME, name))
        return out

    def _task_rename_fx_racks(self, task):
        """Rename every rack with an old name to its SeihQN FX name: "DJ FX" -> FX_RACK_NAME (and FX_RACK_OLD_PREFIX, if set).
        All tracks (also inside folded groups) and the return tracks. preview / apply (one undo step)."""
        song = self.song()
        todo = []
        for track in list(getattr(song, "tracks", []) or []) + list(getattr(song, "return_tracks", []) or []):
            try:
                for d in track.devices:
                    old = getattr(d, "name", "") or ""
                    if not getattr(d, "can_have_chains", False):
                        continue
                    if old in FX_RACK_OLD_NAMES:
                        todo.append((track, d, FX_RACK_NAME))
                    elif FX_RACK_OLD_PREFIX and old.startswith(FX_RACK_OLD_PREFIX):
                        todo.append((track, d, FX_RACK_PREFIXES[0] + old[len(FX_RACK_OLD_PREFIX):]))
            except Exception:
                pass
        out = {"count": len(todo), "tracks": [t.name for t, _, _ in todo], "new_name": FX_RACK_NAME,
               "renames": ["%s: %s -> %s" % (t.name, d.name, new) for t, d, new in todo]}
        if task.get("mode") != "apply":
            return out
        if int(task.get("expect", -1)) != len(todo):
            raise ValueError("expected %s racks, found %d: nothing renamed (run a preview again)" % (task.get("expect"), len(todo)))
        begin, end = getattr(song, "begin_undo_step", None), getattr(song, "end_undo_step", None)
        done = []
        if begin:
            begin()
        try:
            for track, d, new in todo:
                d.name = new
                done.append(track.name)
        finally:
            if end:
                end()
        out.update({"applied": True, "renamed": done})
        return out

    def _task_trims_last(self, task):
        """Put "E16 Trim" back as the last device on every track where something sits after it
        (e.g. a pasted DJ FX rack). mode "preview": list them; "apply": move, one undo step."""
        song = self.song()
        todo = []
        for track in song.visible_tracks:
            try:
                devices = list(track.devices)
                for n, d in enumerate(devices):
                    if self._is_trim(d) and n < len(devices) - 1:
                        todo.append((track, d, [x.name for x in devices[n + 1:]]))
                        break
            except Exception:
                pass
        out = {"count": len(todo), "tracks": [[t.name, after] for t, _, after in todo], "can_move": hasattr(song, "move_device")}
        if task.get("mode") != "apply":
            return out
        if int(task.get("expect", -1)) != len(todo):
            raise ValueError("expected %s tracks, found %d: nothing moved (run a preview again)" % (task.get("expect"), len(todo)))
        if not hasattr(song, "move_device"):
            raise ValueError("this Live version can't move devices from a script: drag E16 Trim to the end by hand")
        begin, end = getattr(song, "begin_undo_step", None), getattr(song, "end_undo_step", None)
        moved, problems = [], []
        if begin:
            begin()
        try:
            for track, trim, _ in todo:
                try:
                    song.move_device(trim, track, len(track.devices))
                    moved.append(track.name)
                except Exception as error:
                    problems.append([track.name, str(error)])
        finally:
            if end:
                end()
        out.update({"applied": True, "moved": moved, "problems": problems,
                    "after": [[t.name, [d.name for d in t.devices]] for t, _, _ in todo]})
        return out

    def _task_fx_rack_macros(self, task):
        """Set the "DJ FX" rack's macros 1-6 on one track ("values": six numbers 0-127) and,
        with "variations": [[v1..v6], ...], store each as a macro variation (in that order, after
        the ones the rack already has), then set "values" again. mode "preview": report only."""
        name = task.get("track", "")
        rack = None
        for t in self.song().visible_tracks:
            if t.name == name:
                for d in t.devices:
                    if is_fx_rack_name(getattr(d, "name", "")) and getattr(d, "can_have_chains", False):
                        rack = d
        if rack is None:
            raise ValueError("no %r rack on a track named %r" % (FX_RACK_NAME, name))
        params = list(rack.parameters)
        values = [float(v) for v in task.get("values", [63.5, 0, 0, 0, 0, 0])][:6]
        variations = [[float(v) for v in row][:6] for row in task.get("variations", [])]
        out = {"track": name, "macros_now": [round(self._fxh_level(params[k]), 1) for k in range(1, min(9, len(params)))],
               "macro_names": [getattr(params[k], "name", "") for k in range(1, min(9, len(params)))],
               "values": values, "variations_to_store": len(variations),
               "variations_now": getattr(rack, "variation_count", None)}
        if task.get("mode") != "apply":
            return out
        song = self.song()
        begin, end = getattr(song, "begin_undo_step", None), getattr(song, "end_undo_step", None)
        if begin:
            begin()
        try:
            for row in variations:
                for k, v in enumerate(row):
                    self._fxh_put(params[k + 1], v)
                rack.store_variation()
            for k, v in enumerate(values):
                self._fxh_put(params[k + 1], v)
        finally:
            if end:
                end()
        self._fxh_dirty()
        out.update({"applied": True, "macros_after": [round(self._fxh_level(params[k]), 1) for k in range(1, min(9, len(params)))],
                    "variations_after": getattr(rack, "variation_count", None)})
        return out

    def _write_overview(self):
        """The open set's layout (tracks, scenes, clips; names, colours, lengths) as JSON in this
        script's folder: set_overview.json. Read-only: nothing in the set changes."""
        song = self.song()
        hexc = lambda c: "#%06x" % c if isinstance(c, int) else None
        beats_per_bar = float(getattr(song, "signature_numerator", 4) or 4)
        tracks = list(song.visible_tracks)
        try:
            written = time.strftime("%Y-%m-%d %H:%M:%S")
        except Exception:
            written = ""
        out = {"written": written, "tempo": round(song.tempo, 2),
               "signature": "%d/%d" % (song.signature_numerator, song.signature_denominator), "tracks": [], "returns": [], "scenes": []}
        for i, track in enumerate(tracks):
            entry = {"i": i + 1, "name": track.name, "color": hexc(getattr(track, "color", None))}
            try:
                entry["kind"] = "midi" if track.has_midi_input else "audio" if track.has_audio_input else "group"
                entry["grouped"] = bool(getattr(track, "is_grouped", False))
                entry["devices"] = [d.name for d in track.devices]
                trim = self._trim_param(track)
                entry["trim_db"] = None if trim is None else round(self._trim_db(trim), 2)
                entry["device_classes"] = [getattr(d, "class_name", "") for d in track.devices]
                for d in track.devices:
                    if self._is_trim(d):
                        entry["trim_params"] = [[getattr(q, "name", ""), str(q.str_for_value(q.value))] for q in d.parameters]
                rack = self._find_rack(track)
                if rack is not None:
                    entry["rack"] = rack.name
                    entry["macros"] = [p.name for p in list(rack.parameters)[1:9]]
                    entry["variations"] = int(getattr(rack, "variation_count", 0) or 0)
            except Exception:
                pass
            out["tracks"].append(entry)
        for track in song.return_tracks:
            try:
                out["returns"].append({"name": track.name, "devices": [d.name for d in track.devices]})
            except Exception:
                pass
        for s_index, scene in enumerate(song.scenes):
            entry = {"i": s_index + 1, "name": scene.name,
                     "color": hexc(scene.color) if getattr(scene, "color_index", None) is not None else None, "clips": {}}
            for t_index, track in enumerate(tracks):
                try:
                    slot = track.clip_slots[s_index]
                    if slot.has_clip:
                        clip = slot.clip
                        info = {"name": clip.name, "color": hexc(getattr(clip, "color", None))}
                        length = getattr(clip, "length", None)
                        if length is not None:
                            info["bars"] = round(float(length) / beats_per_bar, 2)
                        info["loop"] = bool(getattr(clip, "looping", True))
                        entry["clips"][str(t_index + 1)] = info
                    elif not slot.has_stop_button:
                        entry["clips"][str(t_index + 1)] = "no stop"
                except Exception:
                    pass
            out["scenes"].append(entry)
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "set_overview.json")
        with open(path, "w") as handle:
            json.dump(out, handle, indent=1)
        self.show_message(MSG_PREFIX + "set overview written (%d tracks, %d scenes)" % (len(tracks), len(out["scenes"])))
        return "%d tracks, %d scenes" % (len(tracks), len(out["scenes"]))

    @staticmethod
    def _track_level(track):
        """The track's output meter 0-1 (Live's own meter), or None."""
        try:
            left, right = getattr(track, "output_meter_left", None), getattr(track, "output_meter_right", None)
            if left is not None and right is not None:
                return round(max(float(left), float(right)), 2)
            level = getattr(track, "output_meter_level", None)
            return round(float(level), 2) if level is not None else None
        except Exception:
            return None

    @staticmethod
    def _track_clip_name(track):
        """(name, 1 playing / 0 queued) of the clip playing (or about to start) on the track, or ("", 0)."""
        for attr, playing in (("playing_slot_index", 1), ("fired_slot_index", 0)):
            try:
                index = getattr(track, attr, -1)
                if index is not None and index >= 0:
                    clip = track.clip_slots[index].clip
                    return ((clip.name or "").strip() or "Clip %d" % (index + 1)), playing
            except Exception:
                pass
        return "", 0

    def _strip_sends(self):
        memo = getattr(self, "_si_memo", None)
        if memo is not None and "sends" in memo:
            return memo["sends"]
        n = self._strip_sends_live()
        if memo is not None:
            memo["sends"] = n
        return n

    def _strip_sends_live(self):
        try:
            return min(len(SEND_LETTERS), len(self.song().return_tracks))
        except Exception:
            return 0

    def _strip_scroll_count(self):
        """The scrolling rows: the sends, macros 1-6, Solo, Mute, Play."""
        return len(STRIP_HEAD) + STRIP_MACROS + self._strip_sends()

    def _strip_count(self):
        return self._strip_scroll_count() + 1  # + Volume (item number = the scroll count), fixed on knobs 13-16

    def _strip_kind(self, item):
        """Item number -> ("send", n), ("macro", n) or ("play" / "vol" / "solo" / "mute", None).
        Rows top to bottom: the sends, macros 1-6, then Play, Volume, Solo, Mute (27 Nov)."""
        sends = self._strip_sends()
        if item < 0:
            return "group", None  # the group row (scrolled fully up)
        if item >= self._strip_scroll_count():
            return "vol", None  # the fixed bottom row
        if item < sends:
            return "send", item
        if item < sends + STRIP_MACROS:
            return "macro", item - sends
        return STRIP_HEAD[item - sends - STRIP_MACROS], None

    def _strip_views(self):
        return max(1, self._strip_scroll_count() - STRIP_SCROLL + 1)

    def _strip_item_label(self, item):
        kind, n = self._strip_kind(item)
        if kind == "macro":
            return "M%d" % (n + 1)
        if kind == "send":
            return "Snd" + SEND_LETTERS[n % len(SEND_LETTERS)]
        return {"play": "Play", "vol": "Vol", "mute": "Mute", "solo": "Solo", "rs": "Rst", "sync": "Clock"}[kind]

    def _strip_items(self, track):
        """What each row of a strip column is: one per send, macros 1-6 of the track's first rack
        (None if unmapped / missing), then Play, Volume, Solo, Mute."""
        memo = getattr(self, "_si_memo", None)
        if memo is not None:  # while one tablet state is built: each track's list once (Live's API is slow)
            key = ("items", track)
            try:
                if key in memo:
                    return memo[key]
            except TypeError:
                memo = None
            else:
                items = self._strip_items_live(track)
                memo[key] = items
                return items
        return self._strip_items_live(track)

    def _strip_items_live(self, track):
        items = [None] * self._strip_count()
        base = 0  # the sends first, then the macros, then Play / Volume / Solo / Mute (27 Nov)
        rack = self._find_rack(track)
        if rack is not None:
            params = list(rack.parameters)[1:]
            visible = getattr(rack, "visible_macro_count", None)
            visible = visible if isinstance(visible, int) and visible > 0 else 8
            mapped = getattr(rack, "macros_mapped", None)
            for i in range(min(STRIP_MACROS, visible, len(params))):
                if self._macro_shown(rack, i, mapped):
                    items[base + self._strip_sends() + i] = params[i]
        try:
            sends = list(track.mixer_device.sends)
        except Exception:
            sends = []
        for i in range(min(self._strip_sends(), len(sends))):
            items[base + i] = sends[i]
        head = self._strip_sends() + STRIP_MACROS
        for k, kind in enumerate(STRIP_HEAD):
            items[head + k] = kind  # solo / mute / play: a push, not a parameter
        try:
            items[self._strip_scroll_count()] = track.mixer_device.volume  # the fixed bottom row
        except Exception:
            pass
        return items

    def _strip_cell(self, index):
        """Knob index -> (track, item number 0-8, param) for rows 1-3, else (None, None, None)."""
        row, column = index // 4, index % 4
        if row >= STRIP_ROWS:
            return None, None, None
        tracks = self._strip_tracks()
        if column >= len(tracks):
            return None, None, None
        item = self._strip_view + row if row < STRIP_SCROLL else self._strip_scroll_count()  # row 4: always Volume
        track = tracks[column]
        if track is STRIP_GROUP:  # the group column: the corner (everything) or one function on every track
            if item >= self._strip_scroll_count():
                return track, item, None  # (27 Nov: no Volume group tile - the Main track's level does that)
            return track, item, self._corner_token() if item < 0 else "g_fn"  # (3 Dec) the corner: its mode's token
        if item < 0:  # the group row: everything on this track (push = reset, turn = GRAVITY)
            return track, item, "g_trk"
        return track, item, self._strip_items(track)[item]

    def _strip_rebuild(self):
        """(Re)bind knobs 1-12 to the current view of the 4 tracks, then redraw."""
        self._forget(self._strip_regs)
        self._clamp_strip()
        if self._page != PAGE_STRIPS:
            return
        rebuild = Notify(self._schedule_strip_rebuild)
        labels = Notify(self._draw_labels, PAGE_STRIPS)
        try:
            self._observe(self._strip_regs, self.song(), "return_tracks", rebuild)  # a send added / removed: rows change
        except Exception:
            pass
        for track in self._strip_tracks():
            if track is STRIP_GROUP:
                continue
            try:
                self._observe(self._strip_regs, track, "name", labels)
                self._observe(self._strip_regs, track, "color", Notify(self._fx_draw_all, PAGE_STRIPS))
                self._observe(self._strip_regs, track, "devices", rebuild)
                rack = self._find_rack(track)
                if rack is not None:
                    for kind in ("macros_mapped", "visible_macro_count"):
                        try:
                            self._observe(self._strip_regs, rack, kind, rebuild)
                        except Exception:
                            pass
            except Exception as error:
                self.log_message(LOG_PREFIX + "strips: %r" % (error,))
        for index in range(NUM_KNOBS):
            track, item, param = self._strip_cell(index)
            if isinstance(param, str) and param.startswith("g_"):
                continue  # group tiles: drawn with every redraw
            if isinstance(param, str) and param in ("rs", "sync"):
                continue  # (Sync: a value in the set, no Live listener; redrawn on its push)
            if isinstance(param, str):
                prop = {"mute": "mute", "solo": "solo", "play": "playing_slot_index"}[param]
                try:
                    self._observe(self._strip_regs, track, prop, Notify(self._draw_ring, index, PAGE_STRIPS))
                except Exception:
                    pass
                continue
            if param is not None:
                self._observe(self._strip_regs, param, "value", Notify(self._on_strip_value, index))
                self._observe(self._strip_regs, param, "name", labels)
        self._redraw()

    def _schedule_strip_rebuild(self):
        self.schedule_message(1, self._strip_rebuild)

    def _on_strip_value(self, index):
        if self._page == PAGE_STRIPS:
            track, item, param = self._strip_cell(index)
            if param is not None and not isinstance(param, str):
                self._touch(track, param)
        self._draw_ring(index, PAGE_STRIPS)

    def _strip_ring_state(self, index):
        track, item, param = self._strip_cell(index)
        if param is None:
            return (index, RGB_DARK, 0, False)
        if isinstance(param, str) and param.startswith("g_"):
            return self._strip_group_ring(index, track, item, param)
        if isinstance(param, str) and param == "rs":
            return (index, MIX_RGB_MUTE, 16383, False)  # (1 Dec) the Reset row: red, as on the tablet
        if isinstance(param, str) and RING_OWNER_COLOURS:  # (3 Dec) toggles: the track's colour (on bright / off dim) + their mark
            tc = getattr(track, "color", 0)
            if param == "mute":
                on, marks = bool(getattr(track, "mute", False)), ("muted",)
            elif param == "solo":
                on, marks = bool(getattr(track, "solo", False)), ("soloed",)
            elif param == "sync":
                on, marks = not self._track_free(track), None
            else:
                on, marks = self._remember_playing(track), ("playing",) if self.__dict__.get("_mark_on", False) else ("playing_off",)
            return (index, live_color_to_ring(tc, 1.0 if on else SCENE_DIM), 16383, False, marks if on and self._ctl.has("ring_overlays") else None)
        if isinstance(param, str):  # mute / solo / play: full ring while on
            if param == "mute":
                on, color = bool(getattr(track, "mute", False)), MIX_RGB_MUTE
            elif param == "sync":
                on, color = True, live_color_to_ring(getattr(track, "color", 0), 1.0 if not self._track_free(track) else 0.3)
            elif param == "solo":
                on, color = bool(getattr(track, "solo", False)), STRIP_SEND_COLORS[0]
            else:
                on, color = self._remember_playing(track), live_color_to_ring(getattr(track, "color", 0))
            return (index, color if on else RGB_DARK, 16383 if on else 0, False)
        kind, n = self._strip_kind(item)
        if RING_OWNER_COLOURS:  # (3 Dec) volume, sends and macros: the track's colour; the volume carries mute / solo / playing marks
            marks = self._track_marks(track, self._clip_playing(track)) if kind == "vol" else None
            return (index, live_color_to_ring(getattr(track, "color", 0)), self._param_amount(param), False, marks)
        if kind == "vol":
            color = MIX_RGB_MUTE if getattr(track, "mute", False) else live_color_to_ring(getattr(track, "color", 0))
        elif kind == "send":
            color = STRIP_SEND_COLORS[n % len(STRIP_SEND_COLORS)]
        else:
            color = live_color_to_ring(getattr(track, "color", 0))
        return (index, color, self._param_amount(param), False)

    def _strip_labels(self):
        labels = []
        for index in range(NUM_KNOBS):
            if index >= STRIP_ROWS * 4:
                labels.append("Vol" if self._strip_cell(index)[2] is not None else "")
            else:
                track, item, param = self._strip_cell(index)
                if param is None:
                    labels.append("")
                elif isinstance(param, str) and param == "g_all":  # (text checks only on text: a Live parameter compares slowly)
                    labels.append("ALL")
                elif isinstance(param, str) and param == "g_row":
                    labels.append("GRAV")
                elif isinstance(param, str) and param == "g_col":
                    labels.append("FX")
                elif isinstance(param, str) and param == "g_trk":
                    labels.append("GRAV")
                elif isinstance(param, str) and param == "g_fn":
                    labels.append(("A" + self._strip_item_label(item))[:4])
                elif self._strip_kind(item)[0] != "macro":
                    labels.append(self._strip_item_label(item))
                else:
                    try:
                        labels.append(param_label(param.name))
                    except Exception:
                        labels.append("")
        return labels

    def _strip_title(self):
        """The 4 track names over their columns: 3 letters at characters 1, 5,
        9 and 13, gaps filled (see the clips title) - exactly 15 characters."""
        tracks = self._strip_tracks()
        if not tracks:
            return "NO TRACKS"
        line = [CLIPS_TITLE_FILL] * TITLE_CHARS
        for column, track in enumerate(tracks):
            if track is STRIP_GROUP:
                continue
            try:
                name = track_label(track.name).replace(" ", "")[:3] or "?"
            except Exception:
                name = "?"
            for i, char in enumerate(name):
                position = STRIP_TITLE_COLUMNS[column] + i
                if position < TITLE_CHARS:
                    line[position] = char
        return "".join(line)

    def _arm_default_hold(self, index):
        """A reset push (the tile shows its marker flickering on the tablet): held for the
        'Long push' time, the value as it is becomes the new default - while still held."""
        try:
            kind = self._push_kind(index)
        except Exception:
            kind = None
        mixer = self._page == PAGE_MIXER and self._mix_slots.get(index) is not None
        if not mixer and (not kind or kind[0] != "reset"):
            return
        self._save_armed[index] = True  # (1 Dec: the FX reset tiles too)
        token = self._hold_tokens.get(index, 0) + 1
        self._hold_tokens[index] = token
        ticks = max(1, int(round(self._setup["hold"] / 100.0)))
        self.schedule_message(ticks, Notify(self._default_hold_check, index, token))

    def _settle_glides(self, params=None):
        """A save while a glide (reset / double push) is still on its way: the glide finishes at once, so the
        value saved is where it was going - not a point halfway (27 Nov). params None: every glide."""
        keep = []
        for glide in self._extra_glides:
            moves = []
            for move in glide.get("moves", []):
                param = move[0]
                hit = params is None
                if not hit:
                    for other in params:
                        try:
                            if other is param or other == param:
                                hit = True
                                break
                        except Exception:
                            pass
                if hit:
                    try:
                        param.value = move[2]
                    except Exception:
                        pass
                else:
                    moves.append(move)
            if moves:
                glide["moves"] = moves
                keep.append(glide)
        self._extra_glides = keep

    def _default_hold_check(self, index, token):
        if self._mrow_role(index) in MROW_IDENT and self.__dict__.get("_mrow_real") is None:
            return self._mrow_wrap(index, self._default_hold_check, index, token)  # (11 Dec) the Main row: saves as on Main FX
        if token != self._hold_tokens.get(index) or not self._held[index] or self._combo_used[index] or self._turned_held[index]:
            return
        if self._mrow_role(index) in MROW_MACROS:  # (11 Dec) the Main row, Shape: the macro's saved value
            if not self._mrow_save(index):
                return
            self._combo_used[index] = True
            self._last_reset = None
            self._default_saved = (index, self._page, time.time() + 1.5)
            self._draw_ring(index)
            return
        try:  # a glide still running on what is about to be saved: let it arrive first
            if self._page == PAGE_STRIPS and isinstance(self._strip_cell(index)[2], str) and (self._strip_cell(index)[2].startswith("g_") or self._strip_cell(index)[2] == "rs"):
                self._settle_glides()
            else:
                param = self._knob_param(index)
                if param is None and self._page == PAGE_MIXER and self._mix_slots.get(index):
                    param = self._mix_slots[index].gain
                if param is not None:
                    self._settle_glides([param])
        except Exception:
            pass
        try:
            if self._page in (PAGE_MASTER, PAGE_FX) and index < FX_MACROS:
                param = self._fx_param(index)
                track = self.song().master_track if self._page == PAGE_MASTER else self._fx_target()
                if param is None or track is None:
                    return
                self._save_macro_default(track, index, param)
            elif self._page in (PAGE_FX, PAGE_MASTER) and index == self._reset_push():
                tracks = self._fx_reset_tracks()
                if not tracks:
                    return
                self._save_snapshots(tracks, "SAVED" if self._page == PAGE_FX else "SAVED ALL")  # long push: the snapshot (macros, volume, sends)
                self.__dict__.pop("_fxamb", None)
            elif self._page in (PAGE_FX, PAGE_MASTER):
                position = self._fx_reset_positions().get(index)
                track = self._fx_target()
                if position is None or track is None:
                    return
                self._save_value(track, position)
            elif self._page == PAGE_STRIPS:
                track, item, param = self._strip_cell(index)
                if isinstance(param, str) and param.startswith("g_"):
                    self._strip_group_save(track, item, param)
                elif isinstance(param, str) and param == "rs":
                    self._strip_group_save(track, item, "g_trk")  # (1 Dec) the Reset row: this track's strip
                elif param is None or isinstance(param, str):
                    return
                else:
                    self._save_strip_default(track, item, param)
            elif self._page == PAGE_DEVICE:
                param = self._bank_params[index] if index < len(self._bank_params) else None
                if param is None or not self._dev_save(index, param):
                    return
            elif self._page == PAGE_MIXER:  # held still (a turn = Send A): the volume becomes its default; no mute on release
                entry = self._mix_slots.get(index)
                if entry is None:
                    return
                self._save_value(entry.track, 0)
            else:
                return
        except Exception as error:
            self.log_message(LOG_PREFIX + "could not store the default: %r" % (error,))
            return
        self._combo_used[index] = True  # the release won't reset it as well
        self._last_reset = None  # a save is not the first push of a double push
        self._default_saved = (index, self._page, time.time() + 1.5)  # the tablet shows it saved
        self._draw_ring(index)

    def _is_reset_knob(self, index):
        """A knob whose push resets (not Track FX / Main FX push 16: that arms the reset of everything)."""
        try:
            kind = self._push_kind(index)
        except Exception:
            kind = None
        return bool(kind) and kind[0] == "reset"  # (1 Dec: the FX pages' push 16 too)

    def _reset_context(self):
        """What the knobs point at: a queued reset is dropped if this changes before it lands."""
        try:
            sel = self.song().view.selected_track
        except Exception:
            sel = None
        return (self._page, self.__dict__.get("_strip_offset"), self.__dict__.get("_strip_view"),
                self.__dict__.get("_bank"), sel, self.__dict__.get("_device"),
                self.__dict__.get("_mrow_real"), self.__dict__.get("_mrow_s"))  # (11 Dec) the Main row: its page and set

    def _rcd_key(self, index):
        """(1 Dec) The reset tiles with their own Countdown / FX timing: Trk FX, Main FX (push 16), the Strips corner."""
        if self._page in (PAGE_FX, PAGE_MASTER) and index == self._reset_push():
            return "master" if self._page == PAGE_MASTER else "fx"
        if self._page == PAGE_STRIPS:
            try:
                track, item, token = self._strip_cell(index)
                if token in CORNER_TOKENS or token in ("g_trk", "g_fn"):
                    return "strips"  # (3 Dec) one shared reset timing on Strips, set on the corner's Reset all mode
                if token == "rs":
                    return "trk:" + self._track_key(track)  # (1 Dec) the Reset row: each track its own
            except Exception:
                pass
        return None

    def _rcd_data(self):
        """(1 Dec) The reset tiles' Countdown / FX timing, read from the set at most every 0.5 s (Live's get_data is slow;
        the tablet asks for every track's tiles)."""
        cached = self.__dict__.get("_rcd_cache")
        now = time.time()
        if cached and now - cached[1] < 0.5:
            return dict(cached[0])
        try:
            data = dict(self.song().get_data(RESET_CD_KEY, None) or {})
        except Exception:
            data = {}
        if data and int(data.get("v", 0) or 0) < 2:   # (1 Dec) FX timing got "Immediate" in front: older values move up one
            data = dict((k, (int(v) + 1 if k.startswith("fxt_") else v)) for k, v in data.items())
        data["v"] = 2
        self._rcd_cache = (data, now)
        return dict(data)

    def _reset_cd(self, key=None):
        """(1 Dec) A reset tile's Countdown (index into RESET_CD); kept in the set, stays until changed."""
        key = key or ("master" if self._page == PAGE_MASTER else "fx")
        try:
            return max(0, min(len(RESET_CD) - 1, int(self._rcd_data().get(key, 0))))
        except Exception:
            return 0

    def _reset_fxt(self, key=None):
        """(1 Dec) A reset tile's FX timing (index into RESET_FXT)."""
        key = key or ("master" if self._page == PAGE_MASTER else "fx")
        try:
            value = int(self._rcd_data().get("fxt_" + key, RESET_FXT_DEFAULT))
            if value == 3:
                value = RESET_FXT_DEFAULT  # (3 Dec) a saved Glide out (removed) becomes Glide in
            return max(0, min(len(RESET_FXT) - 1, value))
        except Exception:
            return RESET_FXT_DEFAULT

    def _rcd_fields(self, key):
        """The tablet fields of a reset tile: turn = Countdown (segmented ring), push + turn = FX timing (left)."""
        cd = self._reset_cd(key)
        label = RESET_CD[cd][0]
        when = "now" if label == "0" else label if label == "Global" else "in " + label  # (11 Dec, SeihQN) the name says what it is for
        return {"kl": "Reset", "kv": when, "kf": cd / float(len(RESET_CD) - 1),
                "kseg": len(RESET_CD), "kon": cd, "kd": 0.0, "fxt": self._reset_fxt(key),
                "cdz": 1 if self._reset_cd_beats(key) <= 0 else 0}  # no countdown time: the glides are jumps (the icon shows it)

    def _reset_cd_turn(self, index, value, key=None):
        """Turn = Countdown; push + turn = FX timing (the release then does nothing)."""
        key = key or self._rcd_key(index)
        held = bool(self._held[index])
        if held:
            self._turned_held[index] = True
        n = value if value < 64 else value - 128
        steps = max(1, self._scroll_steps())
        if held:   # (1 Dec) FX timing: only 3 options - a longer path per option, and turn speed ignored (no skipping)
            n = 1 if n > 0 else -1
            steps *= RESET_FXT_PATH
        if (held, key) != self.__dict__.get("_rcd_mode"):
            self._rcd_mode, self._rcd_acc = (held, key), 0   # a fresh start when switching between Countdown and FX timing
        acc = self.__dict__.get("_rcd_acc", 0) + n
        whole = int(acc / steps) if abs(acc) >= steps else 0
        self._rcd_acc = acc - whole * steps
        if not whole or key is None:
            return
        data = self._rcd_data()
        if held:
            name = "fxt_" + key
            data[name] = max(0, min(len(RESET_FXT) - 1, self._reset_fxt(key) + (1 if whole > 0 else -1)))
            text = "reset FX timing %s" % RESET_FXT[data[name]]
        else:
            data[key] = max(0, min(len(RESET_CD) - 1, self._reset_cd(key) + (1 if whole > 0 else -1)))
            text = "reset countdown %s" % RESET_CD[data[key]][0]
        try:
            self.song().set_data(RESET_CD_KEY, data)
        except Exception as error:
            self.log_message(LOG_PREFIX + "reset countdown: %r" % (error,))
        self._rcd_cache = (dict(data), time.time())
        self.show_message(MSG_PREFIX + text)
        self._draw_ring(index)

    def _reset_cd_beats(self, key):
        """(1 Dec) A reset tile's Countdown as a length in beats (Global = one step of Live's Quantization); 0 = no time (Now / None)."""
        label, size, bars = RESET_CD[self._reset_cd(key)]
        song = self.song()
        sig = float(getattr(song, "signature_numerator", 4) or 4)
        if label == "0":
            return 0.0
        if label == "Global":
            try:
                kind, step = self.LIVE_QUANT_BEATS.get(int(song.clip_trigger_quantization), (None, 0))
            except Exception:
                kind, step = None, 0
            return 0.0 if kind is None else float(step) * (sig if kind == "bars" else 1.0)
        return float(size) * (sig if bars else 1.0)

    def _reset_timing(self, key, wait):
        """(delay s, glide beats or None) for a reset tile. Countdown = when it lands AND how long a glide takes (1 Dec):
        Glide in = over the countdown, ending at the kick-in (starting no sooner than `wait`); Glide out = from the kick-in,
        one countdown long; Jump = at the kick-in; Immediate = at the push. No countdown time (Now / None): the glides jump."""
        delay = self._reset_cd_landing(wait, key)
        song = self.song()
        if not song.is_playing:
            return delay, None
        how = RESET_FXT[self._reset_fxt(key)]
        if how == "Immediate":
            return wait, 0.0  # at the push (right after the double-push time: white or amber is known by then)
        length = self._reset_cd_beats(key)
        if how == "Jump" or length <= 0:
            return delay, 0.0
        if how == "Glide out":
            return delay, length
        spb = 60.0 / max(20.0, float(song.tempo))
        begin = max(wait, delay - length * spb)
        return begin, max(0.0, (delay - begin) / spb)

    def _reset_cd_landing(self, wait, key=None):
        """Seconds until the reset lands: Grid = the tablet's Resets grid; Now; else the next beat / bar point
        at least `wait` away (the double-push time). Stopped: `wait`."""
        label, size, bars = RESET_CD[self._reset_cd(key)]
        if label == "Global":
            return self._grid_landing("rsGrid", wait)
        song = self.song()
        if label == "0" or not song.is_playing:
            return wait
        try:
            step = size * (float(getattr(song, "signature_numerator", 4) or 4) if bars else 1.0)
            spb = 60.0 / max(20.0, float(song.tempo))
            beat = float(song.current_song_time)
            d = self._bar_shift()  # (10 Dec) Live's bar lines after time signature changes
            target = (math.floor((beat - d) / step + 1e-9) + 1) * step + d
            while (target - beat) * spb < wait:
                target += step
            return (target - beat) * spb
        except Exception:
            return wait

    def _grid_landing(self, setting, wait):
        """Seconds from now until a queued push lands: (1 Dec) Live's global Quantization, at least `wait` away (the
        double-push time), so a second push can still change what it does. (The tablet's own grid setting is gone.)"""
        return self._live_landing(wait)

    def _reset_queue(self, index):
        """A reset push: waits for its grid point; a second push meanwhile makes it go to the saved value (amber)."""
        pending = self.__dict__.setdefault("_rs_pending", {})
        now, wait = time.time(), self._setup["double"] / 1000.0
        old = pending.get(index)
        if old and old["page"] == self._page and old["kind"] == "white" and now - old["t"] < wait:
            old["kind"] = "amber"  # the second push: to the saved value instead, at the same moment
            self._redraw()
            return
        entry = {"kind": "white", "t": now, "page": self._page, "ctx": self._reset_context()}
        pending[index] = entry
        key = self._rcd_key(index)
        if key:
            delay, entry["glide"] = self._reset_timing(key, wait)  # (1 Dec) its own Countdown and FX timing
        else:
            delay = self._grid_landing("rsGrid", wait)
        try:
            timer = Live.Base.Timer(callback=lambda: self._reset_land(index, entry), interval=max(1, int(delay * 1000)), repeat=False)
            entry["timer"] = timer  # keep it alive
            timer.start()
        except Exception:
            self.schedule_message(max(1, int(round(delay * 10))), lambda: self._reset_land(index, entry))  # (no timer: Live's ticks)
        self._redraw()

    def _reset_land(self, index, entry):
        if self._mrow_role(index) in MROW_IDENT and self.__dict__.get("_mrow_real") is None:
            return self._mrow_wrap(index, self._reset_land, index, entry)  # (11 Dec) the Main row: lands as on Main FX
        with self.component_guard():
            pending = self.__dict__.get("_rs_pending", {})
            if pending.get(index) is not entry:
                return
            del pending[index]
            if self._reset_context() != entry["ctx"]:
                self._redraw()
                return  # the knobs point elsewhere now (scrolled, other track / page): not on the wrong knob
            self._rs_glide = entry.get("glide")  # (1 Dec) a reset tile's FX timing: glide length (0 = jump; None = as always)
            try:
                if entry["kind"] == "amber":
                    self._push_flash = (index, self._page, "dbl", time.time())  # the tablet: the amber mark right of the ring blinks
                    if self._page in (PAGE_FX, PAGE_MASTER) and index == self._reset_push():
                        self._fx_full_reset(start=False)
                    elif self._mrow_role(index) in MROW_MACROS:
                        self._mrow_saved(index)  # (11 Dec) the Main row, Shape: the macro's saved value
                    elif self._page == PAGE_DEVICE:
                        self._device_push(index, False)
                    elif self._page in (PAGE_FX, PAGE_MASTER):
                        self._fx_push(index, False)
                    elif self._page == PAGE_STRIPS:
                        self._strip_push(index, False)
                else:
                    self._push_flash = (index, self._page, "push", time.time())  # ... the white crosshair in the ring
                    self._reset_to_start(index)
            except Exception as error:
                self.log_message(LOG_PREFIX + "reset %s: %r" % (entry["kind"], error))
            self._rs_glide = None
            self._redraw()

    def _reset_to_start(self, index):
        """Back to the set's starting point (the white tick)."""
        if self._page in (PAGE_FX, PAGE_MASTER) and index == self._reset_push():
            self._fx_full_reset(start=True)
            return
        if self._page == PAGE_STRIPS:
            track, item, token = self._strip_cell(index)
            if isinstance(token, str) and token.startswith("g_"):
                self._strip_group_reset(track, item, token, start=True)  # a group: all back to the starting point
                return
            if isinstance(token, str) and token == "rs":
                self._strip_group_reset(track, item, "g_trk", start=True)  # (1 Dec) the Reset row: this track
                return
        param = self._knob_param(index)
        if param is None:
            return
        value = self._param_lookup(self._mix_starts(), param)
        if value is None:
            value = self._knob_start(index, param)
        if value is None:
            return
        self._glide_one(param, float(value))
        self.show_message(MSG_PREFIX + "%s back to the starting point" % getattr(param, "name", ""))

    def _held_ms(self, index):
        """How long this push has been held, in ms (at least 1)."""
        try:
            return max(1, int((time.time() - self._pressed_at[index]) * 1000))
        except Exception:
            return 1

    def _early_release(self, index, turned_held):
        """A push that could save, held past 1/4 of the long-push time but let go before it saved:
        nothing happens (no save, no short action)."""
        armed = self._save_armed.pop(index, False)
        if not armed or turned_held:
            return False
        try:
            held = time.time() - self._pressed_at[index]
        except Exception:
            return False
        return held >= self._setup["hold"] / 4000.0

    def _long_push(self, index):
        """Was the push just released held for the 'Long push' time (E16 settings)?"""
        try:
            return time.time() - self._pressed_at[index] >= self._setup["hold"] / 1000.0
        except Exception:
            return False

    def _save_strip_default(self, track, item, param):
        """Strips rows 1-3, long push: this macro / send's value now becomes its default."""
        kind, n = self._strip_kind(item)
        if kind == "vol":
            self._save_value(track, 0)
            return
        if kind == "send":
            self._save_value(track, 1 + n)
            return
        if kind != "macro":
            return
        self._save_macro_default(track, n, param)

    def _save_macro_default(self, track, item, param):
        """Macro `item` of the track's rack: its value now becomes its default (in the snapshot)."""
        stored = self._ensure_snapshot(track)  # no snapshot yet: a copy of the starting point
        try:
            mix, macros = stored
            macros = list(macros)
            if item >= len(macros):
                macros += [float(p.value) for p in list(self._find_rack(track).parameters)[1:]][len(macros):]
            macros[item] = float(param.value)
            track.set_data(SNAPSHOT_KEY, [mix, macros])
            self.show_message(MSG_PREFIX + "%s macro %d saved as the new default - save the Live set to keep it" % (track.name, item + 1))
        except Exception as error:
            self.log_message(LOG_PREFIX + "could not save the macro: %r" % (error,))

    def _strip_list(self):
        """Strips for the tablet: all 13 rows of the 4 tracks (row = 4 tiles), so two-finger
        scrolling shows the next row at once, before Live has moved."""
        count, views = self._strip_scroll_count(), self._strip_views()
        rows = [None] * (count + 2)  # the group row, the scrolling rows, then the fixed Volume row last
        keep = self._strip_view
        self._listing_view = keep
        try:
            order = sorted({min(v, views - 1) for v in range(-1, count, STRIP_SCROLL)} - {keep}) + [keep]  # the real view last
            for view in order:
                self._strip_view = view
                tiles = self._deck_tiles()
                for row in range(STRIP_SCROLL):
                    if 0 <= view + 1 + row <= count:
                        rows[view + 1 + row] = tiles[row * 4:row * 4 + 4]
                rows[count + 1] = tiles[STRIP_SCROLL * 4:STRIP_SCROLL * 4 + 4]  # Volume (the real view's, written last)
        finally:
            self._strip_view = keep
            self._listing_view = None
        return rows

    def _strip_all(self):
        """Strips for the tablet: every track's rows, so sliding sideways never waits for Live.
        {track index: [one tile per row]}."""
        outer = getattr(self, "_si_memo", None)
        self._si_memo = outer if outer is not None else {}
        try:
            return self._strip_all_body()
        finally:
            self._si_memo = outer

    def _strip_all_body(self):
        out = {}
        tracks = list(self.song().visible_tracks)
        keep = self._strip_offset
        self._nb_listing = True
        try:
            for offset in [-1] + list(range(0, len(tracks), STRIP_TRACKS)):
                self._strip_offset = offset
                rows = self._strip_list()
                for column in range(1 if offset < 0 else STRIP_TRACKS):  # offset -1: only the group column
                    if offset + column < len(tracks):
                        out[str(offset + column)] = [(row[column] if row and column < len(row) else None) for row in rows]
        finally:
            self._strip_offset = keep
            self._nb_listing = False
        return out

    def _strip_solo(self, index):
        track = self._strip_cell(index)[0]
        if track is None:
            return
        try:
            track.solo = not track.solo
            self._touch(track)
        except Exception:
            pass
        self._draw_ring(index)

    def _strip_reset_target(self, track, item, param):
        """The value a strip push glides back to: the stored snapshot (macros), or the
        original volume / send. None if there is nothing to go back to."""
        stored = self._defaults_of(track)
        kind, n = self._strip_kind(item)
        if kind == "macro":
            if stored is not None and n < len(stored[1]):
                return stored[1][n]
            return None
        return self._param_lookup(self._mix_target(track), param)

    def _reset_text(self, index):
        """What a reset push goes back to, as Live writes the value ("-6.0 dB"), or None."""
        param, value = self._reset_info(index)
        if param is None or value is None:
            return None
        try:
            return str(param.str_for_value(value))
        except Exception:
            return "%.2f" % value

    TILE_RENAMES = {"Track Volume": "Volume", "Track Panning": "Pan"}  # (1 Dec) Live's mixer names: the owner is already in the header

    @classmethod
    def _tile_names(cls, tiles):
        for tile in tiles or []:
            if isinstance(tile, dict):
                for key in ("kl", "n"):
                    if tile.get(key) in cls.TILE_RENAMES:
                        tile[key] = cls.TILE_RENAMES[tile[key]]
        return tiles

    @staticmethod
    def _seg_marks(tile, param):
        """(30 Nov) A stepped parameter (Live: quantized, 2-12 steps): the tablet draws one ring segment per step."""
        try:
            if param is None or not getattr(param, "is_quantized", False):
                return
            items = list(getattr(param, "value_items", None) or [])
            n = len(items) or int(round(param.max - param.min)) + 1
            if 2 <= n <= 12:
                tile["kseg"] = n
                tile["kon"] = max(0, min(n - 1, int(round(param.value - param.min))))
        except Exception:
            pass

    @staticmethod
    def _value_fraction(param, value):
        try:
            span = param.max - param.min
            return round(max(0.0, min(1.0, (value - param.min) / span)), 3) if span else None
        except Exception:
            return None

    def _knob_default(self, index, param):
        """A knob's default (reset target) when it has no volume / send default: a rack macro's
        value in the saved defaults or the starting point, else the parameter's own default in Live."""
        try:
            if self._page == PAGE_MASTER and self._is_frzp(index):  # (5 Dec) a Pro-R control: its saved value (amber), if it differs
                v = self._frzp_values().get(param.name)
                return v[1] if v is not None and v[1] is not None and abs(v[1] - v[0]) > 1e-6 else None
            if self._page in (PAGE_FX, PAGE_MASTER) and index < FX_MACROS:
                track = self._fx_target() if self._page == PAGE_FX else self.song().master_track
                stored = self._defaults_of(track) if track is not None else None
                if stored is not None and index < len(stored[1]):
                    return stored[1][index]
            if self._page == PAGE_STRIPS:
                track, item, _ = self._strip_cell(index)
                kind, n = self._strip_kind(item)
                stored = self._defaults_of(track) if kind == "macro" and track is not None else None
                if stored is not None and n < len(stored[1]):
                    return stored[1][n]
            if self._page == PAGE_DEVICE:
                saved = self._dev_saved(index)
                if saved is not None:
                    return saved  # amber: its saved default
            if getattr(param, "is_quantized", False):
                return None  # switches / choices: no "default" tick
            value = getattr(param, "default_value", None)
            return float(value) if value is not None else None
        except Exception:
            return None

    def _mix_defaults(self):
        """[(volume / send param, the value its reset goes back to)] for every track."""
        memo = TICK_MEMO[0]
        if memo is not None and "md" in memo:
            return memo["md"]
        out = []
        song = self.song()
        for track in list(song.visible_tracks) + [song.master_track]:
            try:
                out.extend(self._mix_target(track))
            except Exception:
                pass
        if memo is not None:
            memo["md"] = out
        return out

    @staticmethod
    def _param_lookup(pairs, param):
        """The value paired with `param` in [(param, value)], or None. Compared as parameters,
        never by id(): Live hands out a new Python object on every access and ids get reused."""
        if param is None or not pairs:
            return None
        memo = TICK_MEMO[0]
        if memo is not None:  # (28 Nov) one table per list while a tablet state is built, instead of comparing one by one
            entry = memo.get(("pl", id(pairs)))
            if entry is None or entry[0] is not pairs:
                table, complete = {}, True
                for other, value in pairs:
                    ptr = getattr(other, "_live_ptr", None)
                    if ptr is None:
                        complete = False
                    elif ptr not in table:
                        table[ptr] = value
                entry = memo[("pl", id(pairs))] = (pairs, table, complete)  # (holds the list: its id can't be reused)
            ptr = getattr(param, "_live_ptr", None)
            if ptr is not None:
                if ptr in entry[1]:
                    return entry[1][ptr]
                if entry[2]:
                    return None
        for other, value in pairs:
            try:
                if other is param or other == param:
                    return value
            except Exception:
                pass
        return None

    def _reset_info(self, index):
        """(param, value) a reset push goes back to, or (None, None)."""
        param = value = None
        page = self._page
        if page in (PAGE_MASTER, PAGE_FX) and index < FX_MACROS:
            return self._master_macro_value(index)
        if page in (PAGE_FX, PAGE_MASTER):
            position = self._fx_reset_positions().get(index)
            track = self._fx_target()
            if position is None or track is None:
                return None, None
            targets = self._mix_target(track)
            if position < len(targets):
                param, value = targets[position]
        elif page == PAGE_DEVICE:
            return self._dev_target(index)
        elif page == PAGE_STRIPS:
            track, item, param = self._strip_cell(index)
            if param is None or isinstance(param, str):
                return None, None
            value = self._strip_reset_target(track, item, param)
        elif page in CLIP_PAGES:
            kind, target = self._clip_target(index)
            if kind == "mixer":
                track, position = target, 0
            elif kind == "send":
                track, position = target[0], 1 + target[1]
            else:
                return None, None
            targets = self._mix_target(track)
            if position < len(targets):
                param, value = targets[position]
        return param, value

    def _strip_push(self, index, turned_held):
        """Rows 1-3: that one macro / send back to its snapshot value. Row 4: mute."""
        if turned_held:
            self._strip_random_fire(index)  # push + turn on a group tile: RANDOM fires on the release (if armed)
            return
        if index >= STRIP_ROWS * 4:
            return
        track, item, param = self._strip_cell(index)
        if param is None:
            return
        if isinstance(param, str) and param.startswith("g_"):  # the group row / column
            if self._long_push(index):
                return  # saved while held (_default_hold_check)
            self._strip_group_push(track, item, param)
            self._redraw()
            return
        if isinstance(param, str) and param == "rs":   # (1 Dec) the Reset row (amber, via _reset_land): this track's saved values
            if self._long_push(index):
                return
            self._strip_group_reset(track, item, "g_trk")
            self._redraw()
            return
        if isinstance(param, str):  # Mute / Solo / Play rows
            try:
                if param == "mute":
                    track.mute = not track.mute
                elif param == "sync":
                    free = not self._track_free(track)
                    self._track_set_free(track, free)
                    self.show_message(MSG_PREFIX + "%s Clock = %s" % (track.name, "Own" if free else "Follow"))
                elif param == "solo":
                    track.solo = not track.solo
                else:
                    self._play_toggle(track)  # stop / play again what it played last
                self._touch(track)
            except Exception:
                pass
            self._draw_ring(index)
            return
        if self._long_push(index):
            self._save_strip_default(track, item, param)  # long push: this is the new default
            self._draw_ring(index)
            return
        target = self._strip_reset_target(track, item, param)
        if target is None:
            self.show_message(MSG_PREFIX + "no snapshot for this control")
            return
        self._touch(track)
        self._glide_one(param, target)

    # ---------- Strips group row / column (27 Nov): reached by scrolling up / left
    def _strip_value_cells(self, track, volume=True):
        """[(item, param)] of a track's strip that hold a value: the sends, the macros (and Volume)."""
        out = []
        try:
            for item, param in enumerate(self._strip_items(track)):
                if param is None or isinstance(param, str):
                    continue
                if not volume and self._strip_kind(item)[0] == "vol":
                    continue
                out.append((item, param))
        except Exception:
            pass
        return out

    def _strip_start_value(self, track, item, param):
        """The set's starting point (white tick) for one strip value, or None."""
        kind, n = self._strip_kind(item)
        if kind == "macro":
            start = self._start(track) or self._stored_snapshot(track)  # no starting point taken yet: the saved snapshot
            if start is not None and n < len(start[1]):
                return start[1][n]
            value = getattr(param, "default_value", None)
            return float(value) if value is not None else None
        value = self._param_lookup(self._baseline.get(track, []), param)
        if value is None:
            value = self._param_lookup(self._mix_target(track), param)
        return value

    def _strip_group_tracks(self):
        return self._strip_vis()

    def _corner_mode(self):
        """(3 Dec) The Strips corner's mode (index into CORNER_MODES), kept in the set with the reset settings."""
        try:
            return max(0, min(len(CORNER_MODES) - 1, int(self._rcd_data().get("corner", 0))))
        except Exception:
            return 0

    def _corner_token(self):
        return CORNER_MODES[self._corner_mode()][1]

    def _corner_next(self):
        """(3 Dec) Double tap on the corner tile (tablet = navigator: what the knob controls): the next mode."""
        data = self._rcd_data()
        data["corner"] = (self._corner_mode() + 1) % len(CORNER_MODES)
        try:
            self.song().set_data(RESET_CD_KEY, data)
        except Exception as error:
            self.log_message(LOG_PREFIX + "corner mode: %r" % (error,))
        self._rcd_cache = (dict(data), time.time())
        self.show_message(MSG_PREFIX + "corner = %s" % CORNER_MODES[data["corner"]][2])
        self._strip_rebuild()

    def _corner_cells(self, token, volume=True):
        """Reset all: every value of every track; Row / Column: the sends + macros of every track."""
        return [(t, i, p) for t in self._strip_group_tracks() for i, p in self._strip_value_cells(t, volume=volume and token == "g_all")]  # (3 Dec) volumes: Reset all only

    def _corner_turn(self, token, value):
        """Row: GRAVITY on every track (each from its own position); Column: every send and macro of every track."""
        d = 1 if value < 64 else -1
        if token == "g_row":
            for t in self._strip_group_tracks():
                self._gravity_turn(t, d)
            return
        for t, i, p in self._corner_cells(token, volume=False):
            try:
                if getattr(p, "is_quantized", False):
                    continue
                span = p.max - p.min
                p.value = max(p.min, min(p.max, p.value + d * span / 100.0))
                self._touch(t)
            except Exception:
                pass
        self._redraw()

    def _corner_gravity(self):
        values = [self._gravity.get(t, {}).get("g", 0.0) for t in self._strip_group_tracks()]
        return sum(values) / len(values) if values else 0.0

    def _corner_average(self):
        values = []
        for t, i, p in self._corner_cells("g_col", volume=False):
            try:
                span = p.max - p.min
                if span:
                    values.append((p.value - p.min) / span)
            except Exception:
                pass
        return sum(values) / len(values) if values else None

    def _gravity_zero(self, tracks):
        """(3 Dec) The corner in Row mode, push: GRAVITY back to 0 - every send / macro back to where it was before
        GRAVITY moved it (not to the set's starting point); a value moved by hand since then stays."""
        moved = 0
        for t in tracks:
            entry = self._gravity.pop(t, None)
            if not entry or abs(entry.get("g", 0.0)) < 1e-9:
                continue
            for item, param in self._strip_value_cells(t, volume=False):
                ref, last = entry.get("ref", {}).get(item), entry.get("last", {}).get(item)
                try:
                    span = float(param.max - param.min)
                    if ref is None or not span or (last is not None and abs(float(param.value) - last) > span * 1e-5):
                        continue
                    self._glide_one(param, param.min + ref * span)
                    moved += 1
                except Exception:
                    pass
            self._touch(t)
        self.show_message(MSG_PREFIX + "GRAVITY back to 0 on all tracks" if moved else MSG_PREFIX + "GRAVITY is already at 0")
        self._redraw()

    def _strip_group_reset(self, track, item, token, start=False):
        """Group push: back to the saved default (amber), else the starting point; start=True: the white tick."""
        if token == "g_row" and start:
            self._gravity_zero(self._strip_group_tracks())  # (3 Dec) Row: a push undoes GRAVITY only
            return
        if token == "g_fn":
            pairs = []
            for t in self._strip_group_tracks():
                try:
                    pairs.append((t, self._strip_items(t)[item]))
                except Exception:
                    pass
            cells = [(t, item, p) for t, p in pairs if p is not None and not isinstance(p, str)]
        else:
            tracks = self._strip_group_tracks() if token in CORNER_TOKENS else [track]
            cells = self._corner_cells(token) if token in CORNER_TOKENS else [(t, i, p) for t in tracks for i, p in self._strip_value_cells(t)]
            for t in tracks:
                self._gravity.pop(t, None)  # GRAVITY back to the middle
        for t, i, p in cells:
            try:
                value = self._strip_start_value(t, i, p) if start else self._strip_reset_target(t, i, p)
                if value is not None:
                    self._touch(t)
                    self._glide_one(p, float(value))
            except Exception as error:
                self.log_message(LOG_PREFIX + "group reset: %r" % (error,))
        what = "sends + macros on all tracks" if token == "g_col" else "all tracks" if token in CORNER_TOKENS else getattr(track, "name", "") if token == "g_trk" else self._strip_item_label(item) + " on all tracks"
        self.show_message(MSG_PREFIX + "%s back to %s" % (what, "the starting point" if start else "their defaults"))

    def _strip_group_push(self, track, item, token):
        kind = self._strip_kind(item)[0] if token == "g_fn" else None
        tracks = self._strip_group_tracks()
        try:
            if kind == "mute":  # any track playing out loud: mute all; all muted: unmute all
                target = not all(getattr(t, "mute", False) for t in tracks)
                for t in tracks:
                    t.mute = target
                return
            if kind == "solo":  # clear every solo in the set (27 Nov: also tracks folded in a group and returns, not only the shown ones)
                song, cleared = self.song(), 0
                for t in list(song.tracks) + list(song.return_tracks):
                    try:
                        if t.solo:
                            t.solo = False
                            cleared += 1
                    except Exception:
                        pass
                self.show_message(MSG_PREFIX + "solo cleared on %d track%s" % (cleared, "" if cleared == 1 else "s") if cleared else MSG_PREFIX + "nothing soloed")
                return
            if kind == "sync":  # (3 Dec) any track on Phrase: all Free; all Free: all Phrase
                free = not all(self._track_free(t) for t in tracks)
                for t in tracks:
                    self._track_set_free(t, free)
                self.show_message(MSG_PREFIX + "Clock = %s on all tracks" % ("Own" if free else "Follow"))
                return
            if kind == "play":  # stop all tracks
                self.song().stop_all_clips()
                return
        except Exception as error:
            self.log_message(LOG_PREFIX + "group push: %r" % (error,))
            return
        self._strip_group_reset(track, item, token)

    def _strip_group_save(self, track, item, token):
        """Group long push: the values as they are become the defaults."""
        if token == "g_trk":
            self._save_snapshots([track], "SAVED")
        elif token in CORNER_TOKENS:  # (3 Dec) every mode: save everything
            self._save_snapshots(self._strip_group_tracks(), "SAVED")
        else:
            if self._strip_kind(item)[0] in ("mute", "solo", "play", "sync"):
                return
            for t in self._strip_group_tracks():
                try:
                    p = self._strip_items(t)[item]
                    if p is not None and not isinstance(p, str):
                        self._save_strip_default(t, item, p)
                except Exception:
                    pass
            self.show_message(MSG_PREFIX + "%s saved as the default on all tracks - save the Live set to keep it" % self._strip_item_label(item))

    def _strip_group_turn(self, track, item, token, value):
        d = 1 if value < 64 else -1
        if token == "g_fn":  # one function on every track, each from its own position
            if self._strip_kind(item)[0] in ("mute", "solo", "play", "sync"):
                return
            for t in self._strip_group_tracks():
                try:
                    p = self._strip_items(t)[item]
                    if p is None or isinstance(p, str) or getattr(p, "is_quantized", False):
                        continue
                    span = p.max - p.min
                    p.value = max(p.min, min(p.max, p.value + d * span / 100.0))
                except Exception:
                    pass
            self._redraw()
            return
        self._gravity_turn(track, d)

    def _tab_setting(self, key, default):
        """A tablet setting the script also uses (kept in tablet_settings.json next to this file)."""
        cache = getattr(self, "_tab_cache", None)
        if cache is None:
            try:
                path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tablet_settings.json")
                with open(path) as handle:
                    cache = json.load(handle)
            except Exception:
                cache = {}
            self._tab_cache = cache
        return cache.get(key, default)

    def _gravity_bodies(self, track, item, param, span):
        """The white tick (starting point) and the amber tick (saved default) of one value, 0-1."""
        out = []
        for v in (self._strip_start_value(track, item, param), self._strip_reset_target(track, item, param)):
            if v is not None:
                f = (float(v) - param.min) / span
                if 0.0 < f < 1.0 and all(abs(f - o) > 1e-6 for o in out):
                    out.append(f)
        return out

    GRAVITY_ROUTE = 1000  # points on a value's route from the bottom (0) to the top (1)

    def _gravity_cfg(self):
        """GRAVITY settings (tablet settings › Strips): mode, strength, four body weights (0-100 %)."""
        def num(key, default):
            try:
                return float(self._tab_setting(key, default))
            except Exception:
                return float(default)
        mode = self._tab_setting("gMode", "pos")
        weights = [max(0.0, min(100.0, num("gW%d" % i, d))) * 0.03 for i, d in ((1, 0), (2, 33), (3, 66), (4, 99))]
        return (mode if mode in ("pos", "type") else "pos", max(0.0, min(150.0, num("gStr", 150))), tuple(weights))

    def _gravity_bodies4(self, v0, white, amber, cfg):
        """The four bodies of one value (0-1): the bottom, the white tick, the amber tick, the current position;
        weighted by type (in that order) or by position from the left (1st to 4th)."""
        mode, strength, w = cfg
        bodies = [(0.0, 0), (white, 1), (amber, 2), (v0, 3)]
        bodies = [(b, t) for b, t in bodies if b is not None]
        if mode == "type":
            return [(b, w[t]) for b, t in bodies]
        return [(b, w[min(3, i)]) for i, (b, t) in enumerate(sorted(bodies))]

    GRAVITY_ROUTE_COARSE = 200  # ... while searching the start of a value moved by hand (5x quicker)

    def _gravity_route(self, bodies, strength, m=None):
        """Time needed to reach each point of the range 0-1 (cumulative): slow around heavy bodies."""
        m = m or self.GRAVITY_ROUTE
        k = strength * 0.12
        cum = [0.0]
        for i in range(m):
            v = (i + 0.5) / m
            pull = 0.0
            for b, wt in bodies:
                if wt:
                    pull += wt / (abs(v - b) + 0.015)
            cum.append(cum[-1] + (1.0 / m) * (1.0 + k * pull))
        return cum

    def _gravity_at(self, cum, v0, g):
        """The value at GRAVITY g (-1..1) on a route: g = 0 at v0, +1 at the top, -1 at the bottom, with the same
        speed on both sides of the middle (no jump when passing it)."""
        m = len(cum) - 1
        x = max(0.0, min(1.0, v0)) * m
        i = min(m - 1, int(x))
        t0 = cum[i] + (cum[i + 1] - cum[i]) * (x - i)
        total = cum[-1]
        c = min(t0, total - t0)
        t = t0 + c * g + ((total - t0 - c) if g >= 0 else -(t0 - c)) * g * g
        lo, hi = 0, m
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if cum[mid] < t:
                lo = mid
            else:
                hi = mid
        span = (cum[hi] - cum[lo]) or 1.0
        return (lo + max(0.0, min(1.0, (t - cum[lo]) / span))) / float(m)

    def _gravity_turn(self, track, d):
        """GRAVITY (27 Nov, four bodies): the middle = the track as it is; +100% = every send / macro at the top
        of its range, -100% = at the bottom. On the way each value slows down around four bodies - the bottom,
        its white tick (starting point), its amber tick (saved default) and where it was in the middle - and
        speeds up between them. Weights and strength in the tablet settings. Turning back retraces the path."""
        entry = self._gravity.setdefault(track, {"g": 0.0, "ref": {}, "last": {}, "path": {}})
        entry.setdefault("path", {})
        g0, cfg = entry["g"], self._gravity_cfg()
        cells = []
        for item, param in self._strip_value_cells(track, volume=False):
            if getattr(param, "is_quantized", False):
                continue
            try:
                span = float(param.max - param.min)
            except Exception:
                span = 0.0
            if span > 0:
                cells.append((item, param, span))
        for item, param, span in cells:
            current = (float(param.value) - param.min) / span
            last = entry["last"].get(item)
            known = item in entry["ref"] and last is not None and abs(float(param.value) - last) <= span * 1e-5  # (Live keeps values
            # in single precision: a macro at 100 comes back up to ~0.00001 off - not a move by hand)
            if known and entry["path"].get(item, (None,))[0] == cfg:
                continue
            ticks = self._gravity_bodies(track, item, param, span)
            white = ticks[0] if len(ticks) > 0 else None
            amber = ticks[1] if len(ticks) > 1 else white
            route_for = lambda v0, m=None: self._gravity_route(self._gravity_bodies4(v0, white, amber, cfg), cfg[1], m)
            if not known and abs(g0) > 1e-9:  # moved by hand while off the middle: the start that leads here
                lo, hi = 0.0, 1.0
                for _ in range(16):
                    mid = (lo + hi) / 2.0
                    lo, hi = (mid, hi) if self._gravity_at(route_for(mid, self.GRAVITY_ROUTE_COARSE), mid, g0) < current else (lo, mid)
                v0 = (lo + hi) / 2.0
            elif not known:
                v0 = current
            else:
                v0 = entry["ref"][item]
            entry["ref"][item] = v0
            entry["path"][item] = (cfg, route_for(v0))
        g = max(-1.0, min(1.0, g0 + d * GRAVITY_STEP))
        entry["g"] = g
        for item, param, span in cells:
            try:
                f = self._gravity_at(entry["path"][item][1], entry["ref"][item], g)
                param.value = max(param.min, min(param.max, param.min + f * span))
                entry["last"][item] = float(param.value)
            except Exception:
                pass
        self._touch(track)
        self._redraw()

    RANDOM_STEP = 0.04  # push + turn on a Strips group tile: each click 4% more (or less) randomness

    def _strip_random_cells(self, track, item, token):
        """What RANDOM shakes up: a track's sends and macros (group row), or one send / macro on every
        track (group column). Never Volume, Mute, Solo or Play."""
        if token == "g_trk":
            return [(track, i, p) for i, p in self._strip_value_cells(track, volume=False)]
        if token in ("g_row", "g_col"):  # (3 Dec) the corner: every track's sends and macros
            return self._corner_cells(token, volume=False)
        if self._strip_kind(item)[0] not in ("send", "macro"):
            return []
        out = []
        for t in self._strip_group_tracks():
            try:
                p = self._strip_items(t)[item]
                if p is not None and not isinstance(p, str):
                    out.append((t, item, p))
            except Exception:
                pass
        return out

    def _strip_group_random(self, index, track, item, token, value):
        """Push + turn on a group tile: RANDOM, armed (27 Nov). Turning right while held arms it and sets how
        much (each click 4% more), left takes it back (0 = disarmed); nothing changes yet. The release fires:
        every value jumps once to a random place around where it is, within that amount."""
        d = 1 if value < 64 else -1
        pressed = self._pressed_at[index]
        state = getattr(self, "_rand", None)
        if not state or state.get("index") != index or state.get("pressed") != pressed:
            state = self._rand = {"index": index, "pressed": pressed, "amount": 0.0, "cell": (track, item, token)}
        state["amount"] = max(0.0, min(1.0, state["amount"] + d * self.RANDOM_STEP))
        self._redraw()

    def _strip_random_fire(self, index):
        """The release after push + turn: RANDOM fires if it is armed (amount above 0)."""
        import random
        state = getattr(self, "_rand", None)
        self._rand = None
        if not state or state.get("index") != index or state.get("amount", 0) <= 0:
            return False
        track, item, token = state["cell"]
        amount, touched = state["amount"], set()
        for t, i, p in self._strip_random_cells(track, item, token):
            if getattr(p, "is_quantized", False):
                continue
            try:
                span = float(p.max - p.min)
                p.value = max(p.min, min(p.max, float(p.value) + random.uniform(-1.0, 1.0) * amount * span))
                touched.add(t)
            except Exception:
                pass
        for t in touched:
            self._touch(t)
        self.show_message(MSG_PREFIX + "RANDOM %d%%" % round(amount * 100))
        self._redraw()
        return True

    def _strip_random_active(self, index):
        """RANDOM armed on this knob (held, turned right): its amount 0-1, else 0."""
        state = getattr(self, "_rand", None)
        if state and state.get("index") == index and self._held[index] and state.get("pressed") == self._pressed_at[index]:
            return state.get("amount", 0.0)
        return 0.0

    def _strip_fn_average(self, item):
        """The average of one function over all tracks, 0-1 (None if no track has it)."""
        values = []
        for t in self._strip_group_tracks():
            try:
                p = self._strip_items(t)[item]
                if p is not None and not isinstance(p, str):
                    span = p.max - p.min
                    if span:
                        values.append((p.value - p.min) / span)
            except Exception:
                pass
        return sum(values) / len(values) if values else None

    def _strip_saved_differs(self, cells):
        """Does any of these (track, item, param) have a saved default other than its starting point? Then a
        group push goes to the saved defaults (amber) and a double push to the starting point (white)."""
        memo = getattr(self, "_si_memo", None)
        for t, i, p in cells:
            key = ("diff", t, i)
            try:
                if memo is not None and key in memo:
                    hit = memo[key]
                else:
                    start, saved = self._strip_start_value(t, i, p), self._strip_reset_target(t, i, p)
                    span = float(p.max - p.min) or 1.0
                    hit = start is not None and saved is not None and abs(float(saved) - float(start)) / span >= 0.004
                    if memo is not None:
                        memo[key] = hit
                if hit:
                    return True
            except Exception:
                pass
        return False

    def _strip_group_cells(self, track, item, token):
        """Every value a group push resets: (track, item, param)."""
        if token == "g_fn":
            out = []
            for t in self._strip_group_tracks():
                try:
                    p = self._strip_items(t)[item]
                    if p is not None and not isinstance(p, str):
                        out.append((t, item, p))
                except Exception:
                    pass
            return out
        if token in CORNER_TOKENS:
            return self._corner_cells(token)
        return [(t, i, p) for i, p in self._strip_value_cells(track)]

    def _strip_group_tile(self, track, item, token):
        tile = self._strip_group_tile_base(track, item, token)
        try:  # rule 3: amber crosshair (push = the saved defaults) and the double-push mark (= the starting point)
            if tile.get("tog") is None and self._strip_saved_differs(self._strip_group_cells(track, item, token)):
                tile["amb"] = 1
        except Exception:
            pass
        return tile

    def _strip_group_tile_base(self, track, item, token):
        """A group tile for the tablet: no outline, no background (the tablet draws "grp" tiles that way)."""
        if token == "g_all":   # (1 Dec) as Main FX's reset: red background, white crosshair, Countdown / FX timing
            return dict(self._rcd_fields("strips"), grp=1, rbg=1, t="", cm="all")
        if token == "g_row":   # (3 Dec) the corner, Row mode: GRAVITY on every track (from the middle), RANDOM on push + turn
            g = self._corner_gravity()
            text = "0" if abs(g) < 0.005 else ("%+d%%" % round(g * 100)).replace("-", "\u2212")
            return {"grp": 1, "kl": "Gravity", "kv": text, "kf": None, "kb": round(g, 3), "t": "", "rnd": 1, "cm": "row"}
        if token == "g_col":   # (3 Dec) the corner, Column mode: every send and macro together
            avg = self._corner_average()
            return {"grp": 1, "kl": "All FX", "kv": "%d%%" % round(avg * 100) if avg is not None else "", "kf": round(avg, 3) if avg is not None else None,
                    "t": "", "rnd": 1, "cm": "col"}
        if token == "g_trk":
            g = self._gravity.get(track, {}).get("g", 0.0)
            text = "0" if abs(g) < 0.005 else ("%+d%%" % round(g * 100)).replace("-", "\u2212")
            return {"grp": 1, "kl": "Gravity", "kv": text, "kf": None, "kb": round(g, 3), "c": getattr(track, "color", None), "t": getattr(track, "name", ""), "rnd": 1}
        kind = self._strip_kind(item)[0]
        tracks = self._strip_group_tracks()
        if kind in ("mute", "solo", "play", "sync"):
            if kind == "mute":
                on = bool(tracks) and all(getattr(t, "mute", False) for t in tracks)
            elif kind == "sync":
                on = not (bool(tracks) and all(self._track_free(t) for t in tracks))  # on = Phrase (somewhere)
            elif kind == "solo":
                on = any(getattr(t, "solo", False) for t in tracks)
            else:
                on = any(getattr(t, "playing_slot_index", -1) >= 0 for t in tracks)
            return {"grp": 1, "tog": kind, "on": 1 if on else 0, "n": "", "t": ""}
        avg = self._strip_fn_average(item)
        label = "Volume" if kind == "vol" else ("Send " + SEND_LETTERS[self._strip_kind(item)[1] % len(SEND_LETTERS)]) if kind == "send" else self._strip_fn_name(item)
        return {"grp": 1, "kl": label, "kv": "%d%%" % round(avg * 100) if avg is not None else "", "kf": round(avg, 3) if avg is not None else None, "t": "",
                "rnd": 1 if kind in ("send", "macro") else 0}

    def _strip_fn_name(self, item):
        """A macro row's name (from the first track that has it)."""
        for t in self._strip_group_tracks():
            try:
                p = self._strip_items(t)[item]
                if p is not None and not isinstance(p, str):
                    return param_label(p.name) if len(p.name) > 10 else p.name
            except Exception:
                pass
        return self._strip_item_label(item)

    def _strip_group_ring(self, index, track, item, token):
        """The controller ring of a group knob."""
        if token == "g_all":
            return (index, MIX_RGB_MUTE, 16383, False)
        if token == "g_row":
            return (index, RING_NAV, int((self._corner_gravity() + 1.0) / 2.0 * 16383), False)
        if token == "g_col":
            avg = self._corner_average()
            return (index, RING_NAV, int((avg or 0) * 16383), False)
        if token == "g_trk":
            g = self._gravity.get(track, {}).get("g", 0.0)
            return (index, live_color_to_ring(getattr(track, "color", 0)), int((g + 1.0) / 2.0 * 16383), False)
        kind = self._strip_kind(item)[0]
        tile = self._strip_group_tile(track, item, token)
        if kind in ("mute", "solo", "play", "sync"):
            on = tile.get("on")
            color = MIX_RGB_MUTE if kind == "mute" else STRIP_SEND_COLORS[0] if kind == "solo" else RING_NAV
            return (index, color if on else RGB_DARK, 16383 if on else 0, False)
        f = tile.get("kf")
        return (index, RING_NAV, int((f or 0) * 16383), False)

    def _strip_scroll(self, index, value):
        if index not in (STRIP_TRACK_KNOB, STRIP_VIEW_KNOB):
            return
        if self._held[index]:
            self._turned_held[index] = True
        d = 1 if value < 64 else -1
        acc = self._strip_scroll_acc.get(index, 0)
        acc = (acc if acc * d > 0 else 0) + d  # reversing starts fresh
        if abs(acc) < self._scroll_steps():
            self._strip_scroll_acc[index] = acc
            return
        self._strip_scroll_acc[index] = 0
        before = (self._strip_offset, self._strip_view)
        if index == STRIP_TRACK_KNOB:
            self._strip_offset += d * STRIP_TRACKS  # whole groups of 4: 1-4, 5-8, ...
        else:
            self._strip_view += d  # turn right = one row further (macros 1-3 -> 2-4 -> ... -> sends)
        self._strip_rebuild() if self._clamp_strip() != before else None

    def _clamp_strip(self):
        tracks = list(self.song().visible_tracks)
        last_group = max(0, (len(tracks) - 1) // STRIP_TRACKS * STRIP_TRACKS)
        self._strip_offset = max(-1, min(self._strip_offset, last_group))  # -1: the group column
        self._strip_view = max(-1, min(self._strip_view, self._strip_views() - 1))  # -1: the group row
        return (self._strip_offset, self._strip_view)

    def _glide_one(self, param, target, beats=None):
        """Send one parameter to `target`, gliding (while Live plays) alongside any
        other glide that is running (beats: how long; default VARIATION_GLIDE_BEATS)."""
        if not getattr(param, "is_enabled", True):
            return
        glides = self.__dict__.get("_extra_glides")
        if glides:  # (6 Dec) a new move on this parameter replaces an older glide still running (a drift glide outliving a reset)
            for glide in glides:
                glide["moves"] = [m for m in glide["moves"] if not (m[0] == param)]
            self._extra_glides = [g for g in glides if g["moves"]]
        if param.value == target:
            return
        song = self.song()
        if beats is None:
            beats = self.__dict__.get("_rs_glide")  # (1 Dec) a reset tile's FX timing, while it lands
        try:
            if beats is not None and beats <= 0:
                param.value = target  # FX timing Jump
            elif VARIATION_GLIDE_BEATS > 0 and song.is_playing and not getattr(param, "is_quantized", False):
                self._extra_glides.append({"moves": [[param, param.value, target, param.value]],
                                           "t0": song.current_song_time, "beats": float(beats or VARIATION_GLIDE_BEATS)})
            else:
                param.value = target
        except Exception as error:
            self.log_message(LOG_PREFIX + "could not set %r: %r" % (getattr(param, "name", "?"), error))

    # ------------------------------------------------------------------ shutdown

    def disconnect(self):
        self._keep_store()  # (6 Dec) the page for the next script after a reload
        self._mc_keep()  # (13 Dec) multi: the running clocks for the next script after a reload
        self._gone = True
        self._lid_bye()  # (8 Dec) Live quits: the watchdog lets the Mac sleep again (a reload says hello within a second)
        for index in list(self.__dict__.get("_city_bound", {})):
            self._city_unbind(index)
        self._phone_stop()
        self._ctl.flush_log(now=True)
        self._mix_slots_clear()
        self._forget(self._device_regs)
        self._forget(self._track_regs)
        self._forget(self._scene_regs)
        self._forget(self._clip_regs)
        self._forget(self._fx_regs)
        self._forget(self._strip_regs)
        self._forget(self._tc_regs)
        self._forget(self.__dict__.setdefault("_fxh_regs", []))
        self._glide = None
        self._extra_glides = []
        try:
            self._set_session_highlight(-1, -1, -1, -1, False)  # remove the red box
        except Exception:
            pass
        self._drop_controls()
        self._forget(self._lv_fire_regs)
        try:
            if self._glide_timer is not None:
                self._glide_timer.stop()
        except Exception:
            pass
        self._glide_timer = None
        self._watch_song(False)
        self._ctl.disconnect()  # the controller is left dark and back in its own mode
        self._encoders, self._buttons, self._push_inputs = [], [], []
        super().disconnect()


# (15 Dec, generic step 2) LEGACY, for the tests only (goes in step 3): the E16's own state and helpers moved into its
# driver (drivers/e16.py); these names on the surface reach them there (s._fb_mode, s._fw_version, s._turned_canvas ...).
LEGACY_DRIVER_NAMES = ("_fb_mode", "_fb_on", "_fb_hold", "_fb_test", "_fast_fw", "_fw_version", "_fw_waiting", "_fw_pending",
                       "_fw_slide_mode", "_turned", "_beat_lead", "_e16_here", "_turned_bb", "_turned_sent", "_bb_q",
                       "_bb_sent", "_bb_warn_t", "_bb_stats", "_bb_owd", "_bb_lock", "_bb_last_send",
                       "_fb_ops", "_fb_render", "_fb_draw", "_fw_styled_draw", "_tc_fw_draw", "_turned_canvas",
                       "_turned_screen", "_turned_beats", "_turned_fw_beats", "_turned_set", "_beat_lead_set",
                       "_orient_write", "_bb_report", "_send_fw_settings", "_send_fw_beats", "_fb_combo", "_hello", "_fw_paced")


def _legacy(name):
    return property(lambda self: getattr(self._ctl, name), lambda self, value: setattr(self._ctl, name, value),
                    lambda self: delattr(self._ctl, name))


for _name in LEGACY_DRIVER_NAMES:
    setattr(SeihQN4x4, _name, _legacy(_name))

# LEGACY (tests): the E16 protocol names (E.FW_DRAWN, E.ring_arcs_message, E.E16_HELLO_REPLY ...), as before step 2.
# The core itself uses none of them (it would not see a change made here: they live in drivers/e16.py).
for _name, _value in list(vars(_drv_e16).items()):
    if not _name.startswith("__") and _name not in globals():
        globals()[_name] = _value

