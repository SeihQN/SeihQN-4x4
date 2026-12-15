# The tablet page

The script serves the page itself (HTTP and WebSocket on port 8016). Live pushes changes to the tablet within about 40 ms; the tablet only sends navigation back (page, square position, scrolling, settings).

## The link code
- Made at random the first time the script runs; kept in `tablet_code.txt` next to the script.
- Shown in Live's status bar for a while after start ("SeihQN 4x4: tablet page: http://<address>:8016/<code>") and written to Live's `Log.txt` (`phone page at …`).
- Anyone on your network who has it can open the page: keep it to yourself. New code: quit Live, delete `tablet_code.txt`, start Live.

## USB (adb reverse)
`SeihQN 4x4 tablet connect.command` finds adb (Homebrew, Android Studio, or downloads Google's platform tools once into `~/Library/SeihQN_4x4`), forwards port 8016 over the cable and opens `http://localhost:8016/<code>/tablet` on the tablet. `SeihQN 4x4 tablet auto-connect ON.command` installs a small login agent (`com.seihqn.4x4.tablet-usb`, log in `~/Library/SeihQN_4x4/usb.log`) that does the same whenever the tablet is plugged in; `OFF` removes it.

Tablet side: USB debugging on (Developer options), and allow this computer the first time.

## Wi-Fi
Same network, open `http://<Mac address>:8016/<code>` in Chrome. The settings' Connection section shows the Mac's network name and addresses.

## Settings (gear on the tablet)
- **Navigation:** one- or two-finger scrolling, swipe boost, map flick, map row height per page, map text size, section names on the map.
- **E16:** orientation (normal / turned 90° left), Delay offset for the beat boxes on the turned E16's screen, "Lid closed: keep playing" (Off / While Live is open / While playing).
- **Set:** re-read names and colours, write a set overview (`set_overview.json` next to the script), clear all clip trims, take the current values as the set's starting point.

The page reloads itself when `tablet.html` changes, and reports its own JavaScript errors to Live's `Log.txt` (`TABLET ERROR`).

## Install as an app
Chrome › menu › Add to Home screen: it opens full screen, in landscape.
