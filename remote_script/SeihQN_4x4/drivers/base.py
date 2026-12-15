"""SeihQN 4x4: the abstract 4x4 controller the core talks to (generic step 2, 15 Dec).

The core (seihqn4x4.py: pages, tiles, clocks, songs, settings, mixer, tablet, move log ...) knows only this:

  inputs   16 knobs that turn (relative: 1-63 = right / up, 65-127 = left / down), 16 pushes (down 127 / up 0),
           one Shift button (down / up). The driver makes the Live elements; the core listens to them.
  outputs  per knob a RING STATE (the ring language below), optionally a title + 16 short LABELS, optionally the
           controller's own SCREEN (it draws it from the page content), optionally BEAT BOXES and a metre.
  caps     what the controller can show (has()); the core asks before it relies on one.
  events   the driver tells the core when the controller answered (first time / back after a replug), when its
           stored settings arrived, and when its rings were lost (must be drawn again).

A driver never decides what a page does; the core never builds a MIDI / SysEx byte. See README.md next to this file.
"""

import json
import os
import re

NUM_KNOBS = 16

# (15 Dec, generic step 1) SeihQN 4x4 = the product (any 4x4 controller; this version drives the OXI E16). Its name in
#   Live's status bar and in Live's Log.txt; "E16" stays only where the OXI E16 itself is meant (its hello, firmware,
#   screen tests and the settings stored on it). (Step 2: here, so the drivers write the same prefixes.)
MSG_PREFIX = "SeihQN 4x4: "  # every status-bar message of the script starts with this (was "E16: ")
LOG_PREFIX = "seihqn4x4: "  # every line the script writes into Live's Log.txt starts with this (was "e16_dj: ")

# ------------------------------------------------------------------ the script's small local settings file
# (15 Dec, generic step 3) LOCAL_FILE next to the script keeps the controller's own keys (E16: "turned", "beat_lead") and
#   the core's "lid_on". It was called e16_orientation.json: when LOCAL_FILE is missing and the old file is there, the old
#   one is copied once, content unchanged (the old file stays, unused). Read by the core and the drivers alike.
LOCAL_FILE = "controller_local.json"
LOCAL_FILE_OLD = "e16_orientation.json"


def local_path(folder):
    """LOCAL_FILE in folder; the first time, copied from LOCAL_FILE_OLD if only that one is there (if the copy cannot be
    written, the old file's path, so nothing is lost)."""
    path = os.path.join(folder, LOCAL_FILE)
    if not os.path.exists(path):
        old = os.path.join(folder, LOCAL_FILE_OLD)
        if os.path.isfile(old):
            try:
                with open(old, "rb") as handle:
                    data = handle.read()
                with open(path + ".tmp", "wb") as handle:
                    handle.write(data)
                os.replace(path + ".tmp", path)
            except Exception:
                return old
    return path


def local_read(folder):
    """Everything in LOCAL_FILE (a dict; empty when it is missing or broken)."""
    try:
        with open(local_path(folder)) as handle:
            data = json.load(handle)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}

# ------------------------------------------------------------------ small helpers on Live's data (the core and drivers)
_TRACK_NUMBERING = re.compile(r"\s*#?\d+\s*[-_.:)]\s*")  # a number in front of a track name: "10-", "#3 .", "07_ "


def track_label(name):
    """'10-Kontakt 8' -> 'Kontakt 8' (the label shows the first 4 characters)."""
    name = name or ""
    numbering = _TRACK_NUMBERING.match(name)
    if numbering:
        name = name[numbering.end():]
    return name.lstrip(" #-_.:()[]")


def slot_playing(slot):
    """Is the clip in this slot playing? Read from the clip, as Live's own
    controller scripts do (the slot doesn't always report it)."""
    try:
        return bool((slot.clip if slot.has_clip else slot).is_playing)
    except Exception:
        return False


def slot_triggered(slot):
    """Launched (or stopping) and waiting for the next bar/beat."""
    try:
        return bool((slot.clip if slot.has_clip else slot).is_triggered)
    except Exception:
        return False

# ------------------------------------------------------------------ the ring language (shared by the core and every driver)
# A ring state is a tuple   (knob 0-15, (red, green, blue) 0-127, amount, kind[, marks])
#   kind False / True  an arc of `amount` 0-16383 from the start / from the centre (bipolar)
#   kind "box" / "cross" / "sides"   a pattern (RING_PATTERNS) in that colour; `amount` then only makes a change
#                      redraw (the core puts the ring-turn setting there)
#   marks              None or a sequence of overlay marks drawn on top of the arc: a name from RING_OVERLAYS, or
#                      (leds, (r, g, b)) - a mark is a set of the 16 positions round the ring (0 = bottom, clockwise as
#                      the E16 counts: 7-8 = top, 3-4 / 11-12 = the sides)
# A driver that cannot show a kind or a mark leaves it out (has("ring_patterns") / has("ring_overlays") say which).
RING_SWAP_MARK = ((7, 8, 15, 0), (127, 127, 127))  # (2c) a scene in an A / B swap: 2 white LEDs at the top and 2 at the bottom

# Ring patterns: LED numbers counted from the LED the "Ring turn" setting points at; 16 positions round the ring.
RING_PATTERNS = {
    "box": (1, 2, 5, 6, 9, 10, 13, 14),   # 2 LEDs at each corner: a square (clip slot with a stop button)
    "cross": (15, 0, 7, 8),                # the 2 LEDs at the top and the 2 at the bottom (empty slot)
    "sides": (3, 4, 11, 12),               # (15 Dec, ring language) 2 LEDs left and 2 right: an empty slot with a stop button
}
RING_OVERLAYS = {"muted": ((7, 8), (127, 0, 0)),           # (3 Dec) the 2 top LEDs, red (on the E16, LEDs 7-8 are at the top)
                 "soloed": ((3, 4, 11, 12), (0, 30, 127)),  # (3 Dec) 2 LEDs left and right, blue
                 "playing": ((15, 0), (0, 127, 0)),         # (3 Dec) the 2 bottom LEDs, green - blinking on the beat
                 "playing_off": ((15, 0), (0, 22, 0)),      # (6 Dec) ...its off half dark green (was: the ring's own colour showing)
                 "swap": RING_SWAP_MARK}                    # (15 Dec, 2c) a scene in an A / B swap

# ------------------------------------------------------------------ capabilities
# Static ones are in CAPS; firmware-dependent ones are answered by has() (they may change at the controller's hello).
CAP_NAMES = (
    "rgb_rings",        # rings take any (r, g, b) colour
    "ring_patterns",    # ring kinds "box" / "cross" / "sides"
    "ring_overlays",    # marks on top of a ring (2 layers: muted + playing)
    "ring_overlays_3",  # ... a third layer (soloed)
    "labels",           # a title + 16 short labels can be shown (send_labels)
    "screen",           # the controller has a screen of its own
    "grid_screen",      # it draws the clip-grid pages (Scenes / Sections) itself from the page content (draw_grid)
    "clips_screen",     # it draws the Clips page itself (draw_clips) and paces screens ('drawn' answers)
    "sliding_screen",   # its screen slides when the view scrolls: the screen goes out before the rings
    "detent_turns",     # one turn message per detent (scroll knobs count the settings' clicks)
    "device_settings",  # settings are stored on the controller (save / forget / undo on the tablet)
    "beat_clock",       # it is told the beats per bar
    "beat_boxes",       # it runs beat boxes on its own clock (the info screen's beat comes from there)
    "power_combos",     # Shift + push 11 / 12 held 2 s: its own update mode / off (shown in the Shift overlay)
    "turned_screen",    # it is turned on the desk: its screen shows the info screen instead of the knob screens
    "fast_firmware",    # its own fast firmware answered (screens cost next to nothing)
)


class ControllerDriver(object):
    """The interface between the core and one 4x4 controller. Every method has a safe default here, so a driver only
    writes what its hardware has. `host` (self.h) is the control surface (the core); a driver uses only these of it:
      host._send_midi(bytes)            the one way out (tests capture it)
      host.show_message / log_message / schedule_message / component_guard / song   (Live's)
      host._now()                       the clock (tests replace it)
      host._script_folder()             where the script's files live
      host._local_write(**changes)      keys in the script's small local settings file (LOCAL_FILE)
      host._request_restart()           the script reloads itself (e.g. after an orientation change)
      host._setup                       the settings values (the tablet's settings page; SETUP_ITEMS in the core)
      host._phone_set(title, labels)    mirror what the controller shows to the tablet
      host._ctl_answered(back)          the controller answered a hello (back=True: after a miss / replug: redraw all)
      host._ctl_rings_lost(later)       its rings were cleared: draw them all again (later=True: on the next tick)
      host._ctl_settings_loaded(values) its stored settings arrived; host._setup_status(text): a save / forget answer
      host._draw_all() / _draw_labels() / _redraw()   draw the page again
    A driver that draws whole page screens itself (has grid_screen / clips_screen, like the E16) also reads the page
    content through the content queries listed in README.md (host._grid_page(), _clips_page(), _clip_tracks() ...)."""

    key = "none"           # CONTROLLER value that selects this driver
    name = "no controller"
    short_name = "4x4"     # in short status texts and the move log's mark source
    setup_name = "Controller setup"  # status-bar prefix of the settings page
    CAPS = frozenset()     # static capabilities (see CAP_NAMES)
    TEST_COMBOS = ()       # pushes that, with push 16 held, run the driver's own screen tests (FB_TEST_COMBOS in the core)
    firmware = 0           # the controller's firmware version, 0 = unknown / not relevant (the tablet shows it)

    def __init__(self, host, folder=None, load_settings=True):
        self.h = host
        self.folder = folder
        self.load_settings = load_settings

    # ---------------------------------------------------------------- capabilities
    def has(self, cap):
        return cap in self.CAPS

    def caps(self):
        """All capabilities the controller has now (static + firmware-dependent), sorted - for the tablet state."""
        return sorted(cap for cap in CAP_NAMES if self.has(cap))

    def tablet_info(self):
        """The deck state's "ctl" key: which controller, and what it can show (the tablet hides what it can't)."""
        return {"name": self.name, "key": self.key, "caps": self.caps()}

    # ---------------------------------------------------------------- set-up and the link
    def make_controls(self, encoder_cls, button_cls):
        """Create and return (encoders[16], pushes[16], shift) Live elements, knob position 0 = top left as the player
        sees the controller. The core hands over the framework's element classes (so tests can record them)."""
        raise NotImplementedError

    def connect(self):
        """The script started: greet the controller (the core redraws everything shortly after)."""

    def ports_changed(self):
        """Live's MIDI ports changed (a replug, new firmware): greet it again."""

    def handle_sysex(self, midi_bytes):
        """A SysEx message from Live. Return True when it was the controller's."""
        return False

    def disconnect(self):
        """The script stops: leave the controller dark / in its own mode."""

    def drops(self, midi_bytes):
        """True: this outgoing message must not go out (e.g. knob screens while the controller is turned)."""
        return False

    def page_changed(self):
        """The page changed: whatever the controller's screen showed is stale."""

    def screen_stale(self, full=True):
        """What the controller's screen shows is stale (e.g. the launch settings opened / closed): draw it whole next."""

    # ---------------------------------------------------------------- output
    def send_rings(self, states):
        """Draw these ring states (only the changed ones come here; the core caches them)."""

    def hold_rings(self):
        """True: the controller is busy drawing a screen; the rings follow when it is done (the driver remembers)."""
        return False

    def send_labels(self, title, labels):
        """A plain title + 16 labels (no page screen of the driver's own)."""

    def show_labels(self, title, labels, fill="_", grid=False):
        """A page's title + labels: the driver shows them its own way (or not at all). Returns nothing; the driver
        mirrors what it shows to the tablet with host._phone_set(title, labels)."""
        self.h._phone_set(title, labels)

    def draw_grid(self):
        """has("grid_screen"): draw the clip-grid page now (sent only when something changed)."""

    def draw_clips(self):
        """has("clips_screen"): draw the Clips page now (sent only when something changed)."""

    def beat_redraw(self):
        """Live plays and a beat moved on: return True when the driver redrew its page screen for it."""
        return False

    def scrolling(self):
        """A scroll knob turned on a clip page."""

    def scroll_clicks(self, default):
        """Knob clicks per scroll step."""
        return default

    def info_changed(self):
        """Something on the info screen changed (e.g. the lid mode): send it again."""

    def note(self, text):
        """A timing note for the driver's own debug log (screens / rings)."""

    def flush_log(self, now=False):
        """Write the driver's debug notes to Live's log."""

    # ---------------------------------------------------------------- per tick (100 ms), in the core's tick order
    def tick(self):
        """First thing in a tick: info screen, beat boxes."""

    def send_metre(self):
        """The beats per bar, if the controller wants them (sent only when they change)."""

    def tick_screen(self):
        """Late in a tick: the page screen's slow updates (progress lines ...)."""

    # ---------------------------------------------------------------- settings stored on the controller
    def settings_state(self):
        """Extra keys for the tablet's settings page (orientation, firmware ...)."""
        return {}

    def set_setting(self, key, value):
        """A tablet setting the driver owns (return True when it was one)."""
        return False

    def setting_changed(self, key, values):
        """A controller setting changed on the tablet: send it to the controller if it keeps it."""

    def send_settings(self, values):
        """Send all settings (e.g. after Undo)."""

    def save_settings(self, values):
        """Store them on the controller (it answers saved / not)."""

    def forget_settings(self):
        """The controller forgets its stored settings."""

    # ---------------------------------------------------------------- the Shift overlay and tests
    def shift_marks(self):
        """{push index: tablet key} for the driver's own Shift + push functions (shown in the Shift overlay)."""
        return {}

    def test_combo(self, index):
        """Push 16 held + push `index` (one of TEST_COMBOS): the driver's own screen test."""
