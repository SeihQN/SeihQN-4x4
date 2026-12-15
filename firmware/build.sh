#!/bin/bash
# Build E16 Live from source (no cmake needed). Result: build/e16_live.bin and build/e16_live.syx.
# Needs: arm-none-eabi-gcc on the PATH (Arm GNU Toolchain; tested with 14.2.1) and OXI's E16 SDK in ./E16-SDK:
#   git clone --recursive https://github.com/OXI-Instruments/E16-SDK.git E16-SDK
set -e
cd "$(dirname "$0")"
command -v arm-none-eabi-gcc >/dev/null || { echo "arm-none-eabi-gcc not found on the PATH"; exit 1; }
[ -d E16-SDK/bsp ] || { echo "E16-SDK not found here: git clone --recursive https://github.com/OXI-Instruments/E16-SDK.git E16-SDK"; exit 1; }
OUT="${OUT:-$PWD/build}" ./make_fw.sh
(md5 -q build/e16_live.bin 2>/dev/null || md5sum build/e16_live.bin | cut -d' ' -f1) | sed 's/^/build\/e16_live.bin md5: /'
echo "Compare with the e16_live.bin md5 in firmware/README.md (same compiler + SDK = byte for byte the same)."
