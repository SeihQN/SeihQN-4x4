# E16 Live firmware (optional)

> **E16 Live is not official OXI firmware.** It is an independent, community-made firmware built with OXI's open E16 SDK. OXI Instruments does not provide support for custom firmware: for questions about E16 Live, use this project's issues, not OXI's support. You can always go back to the official firmware: with the E16 switched off, hold encoders 15 and 16 and press Shift to enter bootloader mode, then install the official update. This works whatever firmware is installed.

Custom firmware for the **OXI E16**, made for SeihQN 4x4, built with OXI Instruments' open [E16 SDK](https://github.com/OXI-Instruments/E16-SDK). Version **v39**.

**Tested with the E16 Live firmware.** OXI's stock firmware should work with fewer extras on the rings and screen, but has not been tested yet.
The script asks the E16 which firmware it runs and only uses what it finds. With OXI's own firmware all pages, turns, pushes and the tablet work; these extras need E16 Live:

- whole screens drawn at once (about 0.5 ms instead of ~0.4 s), smooth text, one scroll step per detent;
- more on the rings: mute, solo and playing marks at the same time, patterned rings, clip tiles flipping on the beat;
- the turned E16's screen: big BPM, beat boxes running on the E16's own clock, a Freeze bar;
- the setup page's settings stored on the E16;
- Shift + push 11 held 2 s = restart into update (bootloader) mode; Shift + push 12 held 2 s = switch the E16 off (Shift switches it on).

It talks like the E16's remote mode: knobs = relative CC 1–16 on channel 1 (faster turns, bigger steps), pushes = notes 0–15, Shift = note 16. Its USB name is "E16 Live".

## Files

| File | What |
|---|---|
| `e16_live.bin` | the ready firmware, v39 — md5 `858283e4e9f3a37cb158526361b5156f`, sha256 in `SHA256SUMS` |
| `e16_live_fw/` | source: `main.c`, `proto.c` / `proto.h` (messages and drawing, no hardware calls), `font_bold.h`, `generated/` (USB driver files from the SDK build: TinyUSB, modified), `CMakeLists.txt`, `e16_upload.py` (OXI's upload tool), `requirements.txt` |
| `make_fw.sh`, `build.sh` | build without cmake |
| `LICENSE-OXI` | OXI's MIT licence for the SDK parts |

## Before you flash: what is safe

- **Reversible.** The E16's bootloader is never touched; the key combination below always works, whatever firmware is installed, and OXI's official firmware can always go back on.
- **Your data stays.** E16 Live writes to the E16's flash only when you push Save on its setup page, and only into one 4 KB block that was unused (or already holds these settings). Before going back to the official firmware, push **Forget** (push 15 on the setup page) to clear that block.
- While E16 Live is installed, the official E16 functions (its own modes, presets, the OXI app) are not available.
- OXI Instruments does not support custom firmware: see the disclaimer in the SDK's README. Flash at your own risk.

## Flash it (Mac)

Once, in Terminal, in this `firmware` folder:
```sh
python3 -m venv .venv
.venv/bin/pip install -r e16_live_fw/requirements.txt
```
(`e16_upload.py` is OXI's tool, unchanged: its own help text says `tools/requirements.txt`, the path in the SDK; in this package the file is `e16_live_fw/requirements.txt`.)
Check the file: `md5 -q e16_live.bin` must print `858283e4e9f3a37cb158526361b5156f`.

Then:
1. Quit Live, or set its Control Surface for the E16 to None.
2. Put the E16 in **bootloader mode**: switch it off, hold **knobs 15 and 16**, press **Shift** to switch it on. It appears as "OXI E16 FW Update". (With E16 Live already on it: Shift + push 11 held 2 s.)
3. Upload:
   ```sh
   .venv/bin/python e16_live_fw/e16_upload.py upload e16_live.bin
   ```
   (`e16_upload.py ports` lists the MIDI ports if it can't find the E16.)
4. The E16 restarts with the E16 LIVE start screen, "waiting for Live" (the start screen still says v38; the script reads the real version when it connects).
5. In Live, pick the E16's port as input / output again if its name changed ("E16 Live"). Live's status bar shows "E16 Live firmware detected".

## Back to OXI's firmware

1. On the E16 Live setup page push **Forget** (see above).
2. Download the official E16 firmware from OXI Instruments.
3. Bootloader mode (step 2 above), then `.venv/bin/python e16_live_fw/e16_upload.py upload <official file>.syx`, or OXI's own update method.

## Build it yourself

You need the Arm GNU Toolchain (`arm-none-eabi-gcc`, built with 14.2.1) and the E16 SDK with its submodules, cloned into this folder:
```sh
git clone --recursive https://github.com/OXI-Instruments/E16-SDK.git E16-SDK
./build.sh            # -> build/e16_live.bin, build/e16_live.syx
```
Or with cmake: `cmake -S e16_live_fw -B build -DE16_SDK=$PWD/E16-SDK && cmake --build build`.

The SDK pins its submodules (TinyUSB 0.21.0, cmsis_core v5.9.0_20250520, cmsis_device_f4 v2.6.9, stm32f4xx_hal_driver v1.8.5). With the same compiler and SDK, `build.sh` reproduces `e16_live.bin` byte for byte.
Built with OXI's E16 SDK as it was in December 2026.
