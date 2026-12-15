#!/bin/bash
# SeihQN 4x4 tablet over USB - background helper (started by "SeihQN 4x4 tablet auto-connect ON.command", which
# installs a copy in ~/Library/SeihQN_4x4 with SCRIPTS set to the folder it was started from).
# Waits for the tablet on the USB cable; when it is plugged in, connects the SeihQN 4x4 page
# (adb reverse) and opens it on the tablet. Runs quietly; a log goes to ~/Library/SeihQN_4x4/usb.log.
# (15 Dec, generic step 3: was e16-tablet-usb.sh, agent com.e16.tablet-usb, ~/Library/E16)

PORT=8016
SCRIPTS="$HOME/Music/Ableton/User Library/Remote Scripts/SeihQN_4x4"
ADB=""
for c in /opt/homebrew/bin/adb /usr/local/bin/adb "$HOME/Library/Android/sdk/platform-tools/adb" "$HOME/Library/SeihQN_4x4/platform-tools/adb" \
         "$HOME/Library/E16/platform-tools/adb"; do
  if [ -x "$c" ]; then ADB="$c"; break; fi
done
[ -z "$ADB" ] && { echo "$(date) adb not found" ; sleep 60; exit 1; }

code() {   # the page's fixed code (kept by the script in tablet_code.txt), else from Live's log
  local c=""
  [ -f "$SCRIPTS/tablet_code.txt" ] && c=$(tr -dc '0-9a-f' < "$SCRIPTS/tablet_code.txt" | cut -c1-8)
  if [ -z "$c" ]; then
    local log; log=$(ls -t "$HOME"/Library/Preferences/Ableton/Live*/Log.txt 2>/dev/null | head -1)
    [ -n "$log" ] && c=$(grep -o "phone page at http://[^ ]*" "$log" | tail -1 | sed 's#.*/##')
  fi
  printf '%s' "$c"
}

"$ADB" start-server >/dev/null 2>&1
LAST=""
while true; do
  SER=$("$ADB" devices | awk 'NR>1 && $2=="device" {print $1; exit}')
  if [ -n "$SER" ]; then
    if ! "$ADB" -s "$SER" reverse --list 2>/dev/null | grep -q "tcp:$PORT"; then
      if "$ADB" -s "$SER" reverse tcp:$PORT tcp:$PORT >/dev/null 2>&1; then
        echo "$(date +%H:%M:%S) connected $SER"
        if [ "$LAST" != "$SER" ]; then   # newly plugged in: open the page on the tablet
          C=$(code)
          [ -n "$C" ] && "$ADB" -s "$SER" shell am start -a android.intent.action.VIEW -d "'http://localhost:$PORT/$C/tablet'" >/dev/null 2>&1
        fi
      fi
    fi
    LAST="$SER"
  else
    [ -n "$LAST" ] && echo "$(date +%H:%M:%S) unplugged"
    LAST=""
  fi
  sleep 2
done
