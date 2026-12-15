# SeihQN 4x4

**SeihQN 4x4 is a way to play Ableton Live 12 live with any 4×4 MIDI controller (16 push encoders) and a tablet.** This release implements it for the **OXI E16**.

- The **tablet is the navigator**: it shows the whole set as a map (songs, sections, scenes, clips) and decides what the 16 knobs reach. A tap on the tablet never changes the music.
- The **controller is the manipulator**: its 16 knobs and pushes launch, stop, turn, reset and save. Everything you hear changing comes from the controller.
- **One language on both:** the same tile on the tablet and the same ring on the knob mean the same thing (playing, waiting, muted, on the clock…), on every page.

How it is built:
- A **Remote Script** for Ableton Live (Python) with a generic **SeihQN 4x4 core**: pages, tiles, clocks, songs and sections, scene settings, the tablet's state.
- A **controller driver** that connects the core to one piece of hardware: how turns and pushes come in, and how rings, labels and an optional screen go out. v1.0 ships the **OXI E16 driver**, and the E16 is the only controller it has been tested with. Other 4×4 controllers would need their own driver; none has been written or tested yet.
- A **tablet page** that the script serves itself over the local network or USB.
- For the E16, an optional custom firmware (**"E16 Live"**) that makes it faster and adds more on its rings and screen.


Repository: https://github.com/SeihQN/SeihQN-4x4

---

## What you need

- **Ableton Live 12** (made and tested with Live 12.4 on macOS).
- An **OXI E16** (16 push encoders): the only controller SeihQN 4x4 has been tested with. Other 4×4 controllers are not supported yet (they would need their own driver). The script works with OXI's own firmware; the optional **E16 Live** firmware makes it faster and adds more on the rings and screen (see [Firmware](#firmware-optional)).
- An **Android tablet** with Chrome (e.g. a Samsung Galaxy Tab), connected over **USB** (with `adb`) or over the same **Wi-Fi** as the computer. Any recent browser on a tablet should work; Android over USB is what is used every day.
- A **Mac** for the helper scripts (`.command` files) and the "lid closed" mode. The Remote Script itself is plain Python inside Live.

## Install

1. Download the release zip and unpack it.
2. Copy the folder `remote_script/SeihQN_4x4` into Live's User Library, in `Remote Scripts`:
   `~/Music/Ableton/User Library/Remote Scripts/SeihQN_4x4` (create `Remote Scripts` if it isn't there). Keep the folder name: Live loads it as a Python module, so no spaces or dashes.
3. Plug in the E16 and open Live. In **Settings › Link, Tempo & MIDI**:
   - **Control Surface:** `SeihQN_4x4` (Live may show it as "SeihQN 4x4")
   - **Input** and **Output:** the E16's port (with E16 Live firmware it is called "E16 Live"; macOS may keep the first name it saw).
   - Use only one E16 script at a time, and remove any old manual MIDI mappings (Cmd+M) to the E16: they win over the script.
4. Live's status bar shows the tablet link ("SeihQN 4x4: tablet page: http://…"). Connect the tablet (next section).

Updating: replace `seihqn4x4.py`, `__init__.py`, `tablet.html` and the `drivers/` folder in that folder. The script notices a new `seihqn4x4.py` (or a changed file in `drivers/`) and reloads by itself within about 2 seconds ("SeihQN 4x4 script reloaded" in the status bar); the tablet reloads itself when `tablet.html` changes. A changed `__init__.py` (the loader that does the reloading) is only picked up when you set the Control Surface to None and back to `SeihQN_4x4` once (or restart Live). Your settings files next to the script stay.

## Connecting the tablet

The script runs a small web server on **port 8016**. The page sits behind a **private link code**: 8 letters and digits, made at random the first time the script runs, kept in `tablet_code.txt` next to the script. The address looks like `http://<address>:8016/<code>`; Live shows it in its status bar for a while after starting, and writes it to Live's `Log.txt` (line `phone page at …`).

**Over USB (recommended):**
1. On the tablet: Settings › About › Software information › tap "Build number" 7 times, then Developer options › **USB debugging** on.
2. Plug the tablet into the Mac. Double-click **`SeihQN 4x4 tablet connect.command`** (in the `SeihQN_4x4` folder). The first time it downloads Google's Android platform tools (adb, about 15 MB) if adb isn't installed. On the tablet tap **Allow** (tick "Always allow from this computer").
3. The page opens on the tablet at `http://localhost:8016/<code>/tablet`. Leave the window open during the set; it reconnects when the cable comes back.
4. Or run **`SeihQN 4x4 tablet auto-connect ON.command`** once: from then on, plugging in the tablet connects and opens the page by itself, also after a restart. `… OFF.command` turns that off.

**Over Wi-Fi:** tablet and Mac on the same network; open the address from Live's status bar in Chrome. The tablet's settings (Connection) show the Mac's addresses.

In Chrome, "Add to Home screen" installs the page as a full-screen app. More about the tablet page, its settings and the link: [docs/tablet.md](docs/tablet.md).

**Keep the link code private:** anyone on the same network with the code can see and steer the tablet page. The connection is plain HTTP, meant for your own network or the USB cable. To get a new code: quit Live, delete `tablet_code.txt`, start Live.

## Try it: the demo set

The package has a small demo set, `demo/SeihQN 4x4 Demo.als`, made only with Live's own devices (Drift, a Core Library drum kit, and the FX rack below), so it opens in any Live 12 edition without extra plug-ins:
- **Two songs** (`SONG: Demo A`, `SONG: Demo B`), each with six tracks (drums, bass, chords, lead, pad, FX).
- **Three sections per song** (Intro, Groove, Break): runs of scenes in one colour, 17 scenes in all.
- **64 short clips at 124 BPM**, some tracks with a few alternatives per section, and empty slots with and without stop buttons, so every ring and tile state shows up.
- On every track the **SeihQN FX Rack** `demo/SeihQN FX - Live.adg` (macros Filter, Drive, Roll, Crush, Pump, Wash, all Live devices) and the clip trim Utility `E16 Trim`.

Open it, pick `SeihQN_4x4` as Control Surface, connect the tablet, and try: push a scene on the Scenes page, turn the clock button, hold one scene and push another (A / B swap), open a scene's settings. To use the FX rack on your own tracks, drag `SeihQN FX - Live.adg` into Live and save it as a preset.

## Pages

Pick a page on the tablet's page bar or with **Shift + push 1–7** on the controller.

<p>
<img src="docs/img/page-scenes.png" width="260" alt="Scenes page: the map of the set on top, the page bar with the clock button, clip and scene tiles below">
<img src="docs/img/page-strips.png" width="260" alt="Strips page: four tracks side by side with sends and volume">
<img src="docs/img/page-trk-fx.png" width="260" alt="Trk FX page: one track's SeihQN FX Rack macros">
</p>

*The tablet (portrait) on the Scenes, Strips and Trk FX pages. Screenshots of every page: [docs/pages.md](docs/pages.md).*

| # | Page | What the knobs do |
|---|---|---|
| 1 | **Sections** | One row per section (scenes next to each other with the same colour). Columns 1–3 are clip pools (push + turn picks the next clip), column 4 launches sections. Always on the section clock. |
| 2 | **Scenes** | 3 tracks × clip rows, scenes in column 4: launch and stop clips and scenes. Hold one scene and push another for an A / B swap. Pinch on the tablet for the **Scene overview** (scene tiles only). |
| 3 | **Mixer** | Per song: knobs 1–15 its tracks, 16 its group fader. Push = mute, push + turn = solo, double push = stop the track's clip. |
| 4 | **Main FX** | The Main track's effect rack macros, Variation, Main Volume, Speed (tempo), Pitch, Reset all. Swipe up on the tablet for the Freeze view. |
| 5 | **Strips** | 4 tracks side by side: sends, macros, clock, solo, mute, play, volume, plus GRAVITY on the group row. |
| 6 | **Trk FX** | One track's SeihQN FX Rack: macros, Variation, Volume, Sends, Reset. |
| 7 | **Device** | The selected device, 16 parameters per bank. |

On Sections, Scenes and the Scene overview, the bottom row (knobs 13–16) can hold the **Main row**: two fingers swiped left on the bottom row slide it in, to the right slide it away. It has two sets (one finger sideways switches): **Shape** = Filter · Wash · Roll · Freeze, **Time** = Volume · Speed · Pitch · Reset.

More detail per page: [docs/pages.md](docs/pages.md).

## Knobs and gestures

The same gesture means the same thing everywhere, and every tile on the tablet shows its gestures in fixed places:

| Gesture | Shown on the tile | Does |
|---|---|---|
| Turn | the ring and the value under it | the value (trim, volume, macro, Countdown …) |
| Push | the symbol in the ring | launch / stop, fire, mute, back to the start (white) |
| Double push | right of the ring | back to your saved value (amber), or stop |
| Push + turn | left of the ring | the second function: solo, pick a clip, open a scene's settings … |
| Long push | sweep in the ring, green check | save |
| Tablet double tap | fingerprint, upper right | open settings (scene tiles), next mode (Strips corner) |

**White** = back to where the set started, **amber** = back to your saved value. Resets and Mixer mutes land on Live's global quantization.

**Shift layer:** Shift + push 1–7 = pages · Shift + push 13 = stop all · Shift + push 14 = "lid closed: keep playing" on / off · Shift + turn 1 = clip knob mode (Trim, Play, Filter, Drive, Roll, Crush, Pump, Wash, Send A, Volume) · Shift + turn 15 / 16 = move over tracks / scenes · Shift + push 11 or 12 held 2 s = E16 update mode / E16 off (E16 Live firmware).

Full list: [docs/gestures.md](docs/gestures.md).

### The clock button
At the right end of the tablet's page bar is one round **clock** button. It decides **from where** a clip starts when you launch it on the Scenes page (the scene's Countdown decides **when**):
- **Off** — from the clip's own start, never lined up.
- **Scene** — in position on its scene's clock.
- **Section** (default) — in position on its section's clock, so it sounds like one phrase carrying on.

Each tap moves it on (Off → Scene → Section). Clips already playing never jump; only new launches follow it. The Sections page always uses the section clock. A clip that follows a clock shows a small clock on its tile and on the map.

### A / B swap
On the Scenes page, **hold scene A and push scene B** (same section, same song): the two scenes take turns by themselves, each for its own Countdown. A push on A or B ends it; a push on another scene ends it and launches that one. Both tiles show ⇄; both E16 rings show 2 + 2 white LEDs.

### Motion takes (recording knob moves)
Record what your hands do on the knobs and let it play back in a loop, in time with the song:
1. **Double tap Shift while Live plays.** The status bar shows "REC"; recording starts at the **next bar line**.
2. **Turn any knobs**, on any page: their movements are recorded.
3. The take **ends by itself** on the bar line after the knobs have rested for one beat (or at once with another Shift double tap). Its length is rounded up to **1, 2, 4 or 8 bars**.
4. From then on, **every knob you turned plays its movement back in a loop**; its tile shows a loop mark.
5. **A push or a real turn on a looping knob ends its loop** (the knob stays where it is). Stop all ends all loops.

### Push options
Each scene or section decides what a push on it does (its settings, knob 15 "Push"): Restart · Restart in position · Play next · Do nothing · Next, loop section · Play previous · Random in section · **One per push** (each push adds the next clip) · **Adds, swaps, removes** (each push changes the set of playing clips by one). Open a scene's settings with push + turn right on its knob, or a double tap on the tablet tile.

### Controller rings
On the launch pages the rings speak one language: dark = empty slot · 2 + 2 faint LEDs = empty slot with a stop button · dimmed trim ring = stopped clip · blinking = waiting to start · clip colour alternating with green on the beat = playing · full red = muted · full blue = soloed · 2 + 2 white = in an A / B swap.

## How to build a set for it

SeihQN 4x4 works with any Live set; these conventions unlock more:

- **Songs:** a top-level group named `SONG: <title>` is a song (a plain top-level track with that name works as a marker too). Songs stack on the map; the Mixer works per song; launching a scene stops clips playing in other songs. No song groups = one big set.
- **Sections:** scenes next to each other with the **same colour** form a section (named after its first scene).
- **Scene settings** (Countdown, Push, FX, shuffles …) are stored in the Live set: save the set to keep them.
- **SeihQN FX Rack:** an Audio Effect Rack whose name starts with `SeihQN FX` (for example `SeihQN FX Rack`) on a track feeds Strips (macros 1–6) and Trk FX (macros 1–11, Variation).
- **Main FX:** the first rack on the Main track. Its macros named Filter, Wash (or Space) and Roll are the Main row's Shape set.
- **Clip trims:** a Utility named `E16 Trim` at the end of a track carries the per-clip trim (knob mode Trim). Add it by hand.
- **Freeze:** a return track with FabFilter Pro-R (2); the Freeze knob sends the playing tracks into it and freezes the tail.
- **Pitch:** a pitch device on the Main track (e.g. Live's Shifter).

Details: [docs/set-conventions.md](docs/set-conventions.md).

## Firmware (optional)

The `firmware/` folder holds **E16 Live**, a custom firmware for the OXI E16, built with OXI's open E16 SDK: source, a ready `e16_live.bin`, and safe flashing steps. With it the E16 draws whole screens at once, shows more on its rings (mute, solo and playing together), a big BPM with beat boxes when turned on its side, and stores the setup page on the device.

**Tested with the E16 Live firmware.** OXI's stock firmware should work with fewer extras on the rings and screen, but has not been tested yet.

**E16 Live is not official OXI firmware**, and OXI Instruments does not support custom firmware: please ask questions about it here, not at OXI. Flashing is reversible: with the E16 switched off, hold encoders 15 and 16 and press Shift to enter bootloader mode, then install OXI's official update; this works whatever firmware is installed. Read [firmware/README.md](firmware/README.md) first.

## Known limits

- Tested on **macOS** with **Live 12.4**. Windows is untested (the helper scripts and the lid mode are Mac only).
- One controller per Live; the tablet page allows up to 3 tablets at once.
- The tablet link is plain HTTP protected only by the link code: use it on your own network or over USB.
- The script writes small files next to itself: `tablet_code.txt`, `tablet_settings.json`, `controller_local.json` (the controller's orientation and timing, the lid choice), `clock_selector.json`, `set_overview.json` (on request) and `movelog/` (what you played). Delete them to start fresh.
- It writes a lot of diagnostic lines (prefix `seihqn4x4`) into Live's `Log.txt`; useful in bug reports.
- "Lid closed: keep playing" needs a one-time `sudo` rule that lets exactly two `pmset` commands run without a password. Run this once in Terminal (it is also in the tablet's settings help):
  ```sh
  echo "$USER ALL=(root) NOPASSWD: /usr/bin/pmset -a disablesleep 0, /usr/bin/pmset -a disablesleep 1" | sudo tee /etc/sudoers.d/seihqn-lid && sudo chmod 440 /etc/sudoers.d/seihqn-lid
  ```
  Without it the mode stays off. To undo: `sudo rm /etc/sudoers.d/seihqn-lid`. `extras/Lid sleep back on.command` switches lid sleep back on by hand.
- Known issue: right after a launch "in position", a clip whose start marker lies before its loop can come in a few beats off the clock; the clock check puts it back within a few seconds. A fix is planned.
- OXI's stock E16 firmware has not been tested yet (see [Firmware](#firmware-optional)).
- The script is one large Python file (`seihqn4x4.py`) plus its controller driver (`drivers/`); the tablet page is one HTML file.

## Contributing

Issues are welcome: what you did, what you expected, what happened, and the `seihqn4x4` lines from Live's `Log.txt` around that moment.

Ideas and bug reports are welcome. For code changes, please open an issue first so we can talk about it before you build.

## Credits and licence

- SeihQN 4x4 © 2026 SeihQN, [MIT licence](LICENSE).
- Thanks to [billwolfhub/OXIe16](https://github.com/billwolfhub/OXIe16), the first E16 remote script, which showed that an E16 in remote mode could drive Live. The remote-mode protocol comes from OXI's "OXI REMOTE" sheet and the E16 Live firmware's own message handling (`firmware/e16_live_fw/proto.h`).
- The firmware is built with OXI Instruments' **E16 SDK** (MIT, © 2026 OXI Instruments, see [firmware/LICENSE-OXI](firmware/LICENSE-OXI)) and TinyUSB (MIT, notices in the source files).
- OXI E16 is a product of OXI Instruments. SeihQN 4x4 is an independent project, not made or supported by OXI Instruments or Ableton.
