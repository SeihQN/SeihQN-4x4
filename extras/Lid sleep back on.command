#!/bin/bash
# SEIHQN 4x4: lid-sleep back on (closing the MacBook's lid puts it to sleep again).
# For when the "Lid closed: keep playing" mode is still on and Live isn't there to switch it back.
rm -f /tmp/seihqn_lid_heartbeat
if sudo -n /usr/bin/pmset -a disablesleep 0 2>/dev/null || sudo /usr/bin/pmset -a disablesleep 0; then
  echo "Lid sleep is back on: closing the lid puts the Mac to sleep again."
fi
echo "(If Live is still open with the mode on, switch the mode off on the tablet or with Shift + push 14.)"
