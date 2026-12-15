# SeihQN 4x4 controller drivers

SeihQN 4x4 is a way to play Ableton Live 12 live with a 4×4 MIDI controller (16 push encoders) and a tablet.
The tablet is the **navigator**: it shows the set and decides what the knobs reach; a tap on it never changes the
music. The controller is the **manipulator**: its knobs and pushes change Live. The script is a generic **core**
(`seihqn4x4.py`: pages, tiles, clocks, songs and sections, launch settings, mixer, tablet server, move log) plus one
**driver** per controller (this folder).

This version is implemented and tested for the **OXI E16** only (`e16.py`). Other 4×4 controllers have not been
tested and would need their own driver, written against the interface below.

## Files

| File | What |
|---|---|
| `base.py` | `ControllerDriver` (the interface, with safe defaults), the capability names, the **ring language** (`RING_PATTERNS`, `RING_OVERLAYS`), the product prefixes, small helpers on Live's data (`track_label`, `slot_playing`, `slot_triggered`). |
| `e16.py` | `E16Driver`: the OXI E16 with the E16 Live firmware - MIDI mapping, SysEx protocol, firmware versions, label screen, styled clip screens and frame buffer, the turned info screen, beat boxes, settings stored on the E16, its screen tests. |
| `__init__.py` | marks the folder as a package. |

The core picks the driver with `CONTROLLER = "e16"` (a key of `DRIVERS` in `seihqn4x4.py`). A new driver: a new file
here, its class added to `DRIVERS` and its file name to `DRIVER_FILES` (both in `seihqn4x4.py`).

## The abstract 4×4 controller

**Inputs** (Live elements the driver makes in `make_controls(encoder_cls, button_cls)`, knob position 0 = top left as
the player sees the controller):

- 16 knobs, relative turns (1-63 = right / up, 65-127 = left / down; the map mode the core binds parameters with is
  the driver's choice);
- 16 pushes (127 = down, 0 = up);
- Shift (down / up). Shift + push N = page N; Shift + knob 15 / 16 navigate.

**Outputs** (all optional except rings):

- **Rings**: `send_rings(states)` gets only the rings that changed. A state is
  `(knob, (r, g, b) 0-127, amount, kind[, marks])`:
  - `kind` `False` / `True`: an arc of `amount` 0-16383 from the start / from the centre;
  - `kind` `"box"` / `"cross"` / `"sides"`: a pattern (`RING_PATTERNS`, 16 positions round the ring) in that colour;
  - `marks`: overlay marks on top (names from `RING_OVERLAYS`, or `(leds, (r, g, b))`).
  A driver shows what its hardware can (an arc as a value, a pattern as an empty ring, no marks ...).
  `hold_rings()` may return True while the controller is busy (the driver sends them later).
- **Labels**: `show_labels(title, labels, fill, grid)` (a page's title + 16 labels of up to 4 characters) and
  `send_labels(title, labels)` (plain). The base class only mirrors them to the tablet.
- **Page screens**: `draw_grid()` / `draw_clips()` / `beat_redraw()` / `tick_screen()` - only for a controller that
  draws the clip pages itself (capabilities `grid_screen`, `clips_screen`).
- **Info screen, beat boxes, metre**: `tick()` (first thing in every 100 ms tick), `send_metre()`, `info_changed()`.

**Link and events**: `connect()` at start-up, `ports_changed()` when Live's MIDI ports change, `handle_sysex(bytes)`
(return True when it was the controller's), `disconnect()`, `drops(bytes)` (hold back an outgoing message),
`page_changed()`, `screen_stale(full)`. The driver tells the core: `host._ctl_answered(back)`,
`host._ctl_rings_lost(later)`, `host._ctl_settings_loaded(values)`, `host._setup_status(text)`.

**Settings**: `settings_state()` (extra keys for the tablet's settings page), `set_setting(key, value)` (a tablet
setting the driver owns), `setting_changed(key, values)`, `send_settings / save_settings / forget_settings` (only
with `device_settings`).

**Shift overlay and tests**: `shift_marks()` ({push: tablet key} of the controller's own Shift + push functions),
`TEST_COMBOS` + `test_combo(index)` (push 16 held + push N, only while `FB_TEST_COMBOS` is on in the core).

**Other**: `scroll_clicks(default)` (knob clicks per scroll step), `note(text)` / `flush_log(now)` (debug notes),
`firmware` (shown on the tablet; 0 = none), `name`, `key`, `short_name`, `setup_name`.

## Capabilities

`has(cap)` answers; `caps()` lists them; the tablet gets `{"name", "key", "caps"}` as the state key `ctl` and hides
what the controller can't do (no `ctl` key = an older script: the tablet shows everything, as for the E16).

| Capability | Meaning | E16 |
|---|---|---|
| `rgb_rings` | rings take any colour | always |
| `ring_patterns` | ring kinds box / cross / sides | firmware v30 |
| `ring_overlays`, `ring_overlays_3` | marks on the rings (2 layers; 3 with soloed) | v31, v33 |
| `labels`, `screen` | title + labels; a screen of its own | always |
| `grid_screen`, `clips_screen`, `sliding_screen` | it draws the clip pages itself; screens slide | v4, v16, v16 |
| `detent_turns` | one message per detent | E16 Live |
| `device_settings` | settings stored on the controller | v24 |
| `beat_clock`, `beat_boxes` | beats per bar; beat boxes on its own clock | v27; turned + v36 |
| `power_combos` | Shift + push 11 / 12 held: update mode / off | v36 |
| `turned_screen` | turned on the desk: info screen instead of knob screens | orientation |
| `fast_firmware` | its own fast firmware answered | E16 Live |

## Content queries (drivers that draw page screens)

The E16 draws the clip pages from the page content. It reads, on the host: `_page`, `_sb`, `_grid_page()`,
`_clips_page()`, `CLIPS_PAGE`, `_clip_tracks()`, `_clip_scenes()`, `_clip_target(i)`, `_clip_cell(i)`,
`_scene_index(i)`, `_scene_playing(scene)`, `_clip_playing(track)`, `_grp_state(...)`, `_row_entry(row)`,
`_clip_track_offset`, `_clip_scene_offset`, `_clips_position()`, `_clip_volume(i)`, `_clip_volume_level(...)`,
`_rounded(...)`, `_vol_show`, `_track_number(track)`, `_bar_length()`, `_bar_pos(t)`, the Clips page's `_tc_track`,
`_tc_n()`, `_tc_slot(i)`, `_tc_slot_index(i)`, `_tc_grp_cell(i)`, `_tc_shown_tracks()`, `_tc_vol_show`,
`_tc_volume_text()`, and for the info screen `_turned_info()` and `_bb_metre(t)`; it mirrors its screen to the
tablet with `_phone_screen_set(...)`. A controller without a screen needs none of these.

## Writing a driver for another controller

1. Subclass `ControllerDriver`; set `key`, `name`, `CAPS`.
2. `make_controls`: 16 encoders (relative), 16 pushes, a Shift (any button the controller has spare).
3. `send_rings`: map the ring state to the controller's LEDs (value arcs at least; colour if it has RGB).
4. `connect` / `disconnect` / `handle_sysex` if it needs a hand-shake; nothing else is required.
5. Add it to `DRIVERS` and `DRIVER_FILES` in `seihqn4x4.py`, set `CONTROLLER`.

`tests/test_driver.py` runs the core with a minimal driver of this kind (no screen, no labels, simple rings) and
checks the core behaves exactly as with the E16 and never sends it SysEx or screen work.

## Loading and reloading in Live

Live loads the script folder as a package; `seihqn4x4.py` imports `drivers.base` and `drivers.e16` relatively (the tests
load `seihqn4x4.py` as a plain module next to this folder) and **reloads them each time `seihqn4x4.py` is (re)loaded**.
`__init__.py` watches only `seihqn4x4.py`: the core itself watches the files in `DRIVER_FILES` (once a second) and, when one
changed and compiles, touches `seihqn4x4.py`, so the loader reloads the script and with it the drivers. A driver file with
an error is refused (logged) and the running script stays. Deploy the driver files before `seihqn4x4.py` when both change.
