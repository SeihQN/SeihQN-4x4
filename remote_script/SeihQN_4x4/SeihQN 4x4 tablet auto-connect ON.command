#!/bin/bash
# Turns on the automatic USB connection: from now on, plugging in the tablet connects the SeihQN 4x4 page
# and opens it on the tablet - no window to keep open. It also starts by itself after a restart.
# "SeihQN 4x4 tablet auto-connect OFF.command" turns it off again.
# (15 Dec, generic step 3) was "E16 tablet auto-connect ON.command" (agent com.e16.tablet-usb, ~/Library/E16): an agent
# of that older helper is switched off here first (as its OFF did), so only one runs.
HERE="$(cd "$(dirname "$0")" && pwd)"
LABEL="com.seihqn.4x4.tablet-usb"
LIB="$HOME/Library/SeihQN_4x4"; AGENT="$HOME/Library/LaunchAgents/$LABEL.plist"
mkdir -p "$LIB" "$HOME/Library/LaunchAgents"

# adb (Android's USB tool): use one that's there, else download Google's platform tools once (about 15 MB)
ADB=""
for c in /opt/homebrew/bin/adb /usr/local/bin/adb "$HOME/Library/Android/sdk/platform-tools/adb" "$LIB/platform-tools/adb" \
         "$HOME/Library/E16/platform-tools/adb"; do
  [ -x "$c" ] && { ADB="$c"; break; }
done
if [ -z "$ADB" ]; then
  echo "Downloading Google's Android platform tools..."
  cd "$LIB" && curl -fL --progress-bar -o pt.zip https://dl.google.com/android/repository/platform-tools-latest-darwin.zip && unzip -qo pt.zip && rm -f pt.zip \
    || { echo "Download failed - check the internet connection."; read -r -p "Press Enter to close."; exit 1; }
fi

# the older E16 helper's agent off (it did the same job for the e16_dj_fb folder): never two at once
if [ -f "$HOME/Library/LaunchAgents/com.e16.tablet-usb.plist" ]; then
  launchctl bootout "gui/$(id -u)/com.e16.tablet-usb" 2>/dev/null
  mv "$HOME/Library/LaunchAgents/com.e16.tablet-usb.plist" "$LIB/com.e16.tablet-usb.plist.off"   # (kept, not deleted)
  echo "The older E16 auto-connect is switched off (this one replaces it)."
fi

# the copy gets this folder as SCRIPTS, so it finds tablet_code.txt wherever this folder is
sed "s#^SCRIPTS=.*#SCRIPTS=\"$HERE\"#" "$HERE/seihqn4x4-tablet-usb.sh" > "$LIB/seihqn4x4-tablet-usb.sh" && chmod +x "$LIB/seihqn4x4-tablet-usb.sh"
cat > "$AGENT" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key><array><string>/bin/bash</string><string>$LIB/seihqn4x4-tablet-usb.sh</string></array>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>StandardOutPath</key><string>$LIB/usb.log</string>
  <key>StandardErrorPath</key><string>$LIB/usb.log</string>
</dict></plist>
PLIST
launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null
launchctl bootstrap "gui/$(id -u)" "$AGENT" && echo "Auto-connect is ON. Plug in the tablet: the SeihQN 4x4 page opens by itself." \
  || echo "Could not start it (see above)."
read -r -p "Press Enter to close."
