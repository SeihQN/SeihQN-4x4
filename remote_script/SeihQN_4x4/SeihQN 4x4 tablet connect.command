#!/bin/bash
# SeihQN 4x4 tablet connect: the SeihQN 4x4 page on the Android tablet over the USB cable (no Wi-Fi needed).
# (15 Dec, generic step 3: was "E16 tablet connect.command"; Google's platform tools now go to ~/Library/SeihQN_4x4)
# Double-click this file. Leave the window open during the set: if the cable comes loose and
# goes back in, the connection is restored by itself. Close the window when you're done.

PORT=8016
LIB="$HOME/Library/SeihQN_4x4"
TOOLS="$LIB/platform-tools"

say() { printf '%s\n' "$*"; }

# 1. find adb (Android's USB tool), or download Google's platform tools once (about 15 MB)
ADB=""
for c in "$(command -v adb 2>/dev/null)" /opt/homebrew/bin/adb /usr/local/bin/adb \
         "$HOME/Library/Android/sdk/platform-tools/adb" "$TOOLS/adb" "$HOME/Library/E16/platform-tools/adb"; do   # (the last: downloaded by the older E16 helper)
  if [ -n "$c" ] && [ -x "$c" ]; then ADB="$c"; break; fi
done
if [ -z "$ADB" ]; then
  say "First time: downloading Google's Android platform tools..."
  mkdir -p "$LIB" && cd "$LIB" || exit 1
  if ! curl -fL --progress-bar -o pt.zip https://dl.google.com/android/repository/platform-tools-latest-darwin.zip; then
    say "Download failed. Check the internet connection and try again."; read -r -p "Press Enter to close."; exit 1
  fi
  unzip -qo pt.zip && rm -f pt.zip
  ADB="$TOOLS/adb"
fi

# 2. the page's address: from Live's log (the line "phone page at http://.../code"), else worked out like the script does
CODE=""
LOG=$(ls -t "$HOME"/Library/Preferences/Ableton/Live*/Log.txt 2>/dev/null | head -1)
if [ -n "$LOG" ]; then
  CODE=$(grep -o "phone page at http://[^ ]*" "$LOG" | tail -1 | sed 's#.*/##')
fi
if [ -z "$CODE" ]; then   # (release) else the code the script keeps in tablet_code.txt
  for f in "$(dirname "$0")/tablet_code.txt" "$HOME/Music/Ableton/User Library/Remote Scripts/SeihQN_4x4/tablet_code.txt"; do
    if [ -f "$f" ]; then CODE=$(tr -dc '0-9a-f' < "$f" | cut -c1-8); break; fi
  done
fi
[ -z "$CODE" ] && { say "No link code found yet: start Live with the SeihQN_4x4 control surface once."; read -r -p "Press Enter to close."; exit 1; }
URL="http://localhost:$PORT/$CODE/tablet"

say ""
say "SeihQN 4x4 tablet connect"
say "Page on the tablet: $URL"
say "Plug in the tablet. Leave this window open; close it when you're done."
say ""

"$ADB" start-server >/dev/null 2>&1
STATE=""
OPENED=""
while true; do
  DEV=$("$ADB" devices | awk 'NR>1 && $2!="" {print $2; exit}')
  if [ "$DEV" = "device" ]; then
    if ! "$ADB" reverse --list 2>/dev/null | grep -q "tcp:$PORT"; then
      if "$ADB" reverse tcp:$PORT tcp:$PORT >/dev/null 2>&1; then
        say "$(date +%H:%M:%S)  connected"
        if [ -z "$OPENED" ]; then   # the first time: open the page on the tablet
          "$ADB" shell am start -a android.intent.action.VIEW -d "'$URL'" >/dev/null 2>&1
          OPENED=1
        fi
      fi
    fi
    STATE="device"
  elif [ "$DEV" = "unauthorized" ]; then
    [ "$STATE" != "unauthorized" ] && say "On the tablet: tap 'Allow' (tick 'Always allow from this computer')."
    STATE="unauthorized"
  else
    [ "$STATE" = "device" ] && say "$(date +%H:%M:%S)  tablet unplugged - waiting..."
    [ -z "$STATE" ] && say "Waiting for the tablet (USB debugging on, cable plugged in)..."
    STATE="none"
  fi
  sleep 2
done
