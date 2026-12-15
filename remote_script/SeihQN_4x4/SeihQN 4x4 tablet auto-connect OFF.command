#!/bin/bash
# Turns the automatic USB connection off (and removes it from the login items).
# (15 Dec, generic step 3: was "E16 tablet auto-connect OFF.command", agent com.e16.tablet-usb)
LABEL="com.seihqn.4x4.tablet-usb"
mkdir -p "$HOME/Library/SeihQN_4x4"
launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null
mv "$HOME/Library/LaunchAgents/$LABEL.plist" "$HOME/Library/SeihQN_4x4/$LABEL.plist.off" 2>/dev/null
echo "Auto-connect is OFF. (\"SeihQN 4x4 tablet connect.command\" still works by hand.)"
read -r -p "Press Enter to close."
