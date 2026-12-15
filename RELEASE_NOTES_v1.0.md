# SeihQN 4x4 v1.0

The first public release of SeihQN 4x4: a way to play Ableton Live 12 live with **any 4×4 MIDI controller** and a **tablet**. The tablet is the navigator (it shows the set and decides what the 16 knobs reach; a tap never changes the music); the controller is the manipulator (it plays). A generic core plus a **controller driver** per device: v1.0 is implemented and tested for the **OXI E16** only; other controllers have not been tested.

## What v1.0 does

- **Seven pages:** Sections, Scenes (with the Scene overview), Mixer, Main FX, Strips, Trk FX, Device.
- **A map of the set on the tablet**, with songs (`SONG:` groups), sections (scene colour runs) and a white square that shows exactly what the knobs reach.
- **Clocks:** every section and scene keeps its own clock; the **clock button** decides where a launched clip comes in (Off / Scene / Section); clips already playing never jump. Clock marks on tiles and on the map.
- **Scene and section settings** per scene, stored in the set: Countdown, Push (9 options, incl. One per push and Adds, swaps, removes), FX on launch, shuffles, Unsync, FX drift, presets, Reset all.
- **A / B swap:** hold one scene and push another, and the two take turns.
- **Mixer per song:** push = mute, push + turn = solo, double push = stop, long push = save.
- **Main row** (Filter, Wash, Roll, Freeze / Volume, Speed, Pitch, Reset) on the launch pages; Freeze into a Pro-R return.
- **One ring language on the controller:** empty, stop button, stopped, waiting, playing on the beat, muted, soloed, in a swap.
- **One gesture language:** push, double push, push + turn, long push = save, each shown in a fixed place on every tablet tile.
- **Move log:** what you played, with Live's bar.beat, in `movelog/` next to the script.
- **Tablet over USB or Wi-Fi**, behind a private link code made at random per install; helper scripts for USB on the Mac.
- **Optional E16 Live firmware v39** (source + ready `e16_live.bin`, md5 `858283e4e9f3a37cb158526361b5156f`): faster screens, richer rings, the turned E16's BPM and beat boxes. Tested with E16 Live; OXI's stock firmware not tested yet.

## Install

Copy `remote_script/SeihQN_4x4` into `~/Music/Ableton/User Library/Remote Scripts/`, choose `SeihQN_4x4` as Control Surface with the E16 as input and output, then connect the tablet. Full steps in the [README](README.md).

## Needs

Ableton Live 12 (tested 12.4, macOS), an OXI E16 (the supported controller in v1.0), an Android tablet with Chrome.

## Known limits
- Right after a launch "in position", a clip whose start marker lies before its loop can come in a few beats off the clock; the clock check puts it back within a few seconds. A fix is planned.

macOS only tested; plain-HTTP tablet link protected by the link code; clip trims need a Utility named `E16 Trim` per track, added by hand. See the README.

Source and issues: https://github.com/SeihQN/SeihQN-4x4
