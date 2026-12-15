import importlib
import os
import time
import traceback

from . import seihqn4x4 as _core_module

# Auto-reload (1 Dec): when seihqn4x4.py changes on disk (a deploy), the running script shuts
# down cleanly and the new version starts, without toggling the Control Surface slot.
# A file with an error is not loaded: the running script keeps going, the error goes to Log.txt.
AUTO_RELOAD = True
CHECK_EVERY_S = 1.0      # how often the file is looked at
SETTLE_S = 0.5           # the file must be unchanged this long (still being copied otherwise)

# (15 Dec, generic step 3) the core module was E16.py (folder e16_dj_fb); the drivers in drivers/ are watched by the core
# itself, which touches this file when one changes (see seihqn4x4.py _driver_watch).
CORE_FILE = "seihqn4x4.py"
LOG_PREFIX = "seihqn4x4: "  # the loader's own lines in Live's Log.txt (the same prefix as the core's)
MSG_NAME = "SeihQN 4x4 script"  # the loader's own status-bar messages
_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), CORE_FILE)


def _stamp():
    try:
        st = os.stat(_PATH)
        return (st.st_mtime, st.st_size)
    except OSError:
        return None


class _Reloader(object):
    """What Live talks to: passes everything on to the current SeihQN 4x4 script (the core, seihqn4x4.py)."""

    def __init__(self, c_instance):
        self._c = c_instance
        self._stamp = _stamp()
        self._seen = None
        self._next = 0.0
        self._inst = _core_module.SeihQN4x4(c_instance)

    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)
        inst = self.__dict__.get("_inst")
        if inst is None:   # (1 Dec) mid-swap, Live may ask something (e.g. can_lock_to_devices): a quiet "no"
            return lambda *args, **kwargs: None
        return getattr(inst, name)

    def _log(self, text):
        try:
            self._c.log_message(LOG_PREFIX + text)
        except Exception:
            pass

    def _check(self):
        now = time.time()
        if now < self._next:
            return
        self._next = now + CHECK_EVERY_S
        stamp = _stamp()
        if stamp is None or stamp == self._stamp:
            self._seen = None
            return
        if self._seen is None or self._seen[0] != stamp:
            self._seen = (stamp, now)          # changed: wait until it stays the same
            return
        if now - self._seen[1] < SETTLE_S:
            return
        self._stamp = stamp
        self._seen = None
        self._reload()

    def _reload(self):
        t0 = time.time()
        try:
            with open(_PATH, "rb") as handle:
                compile(handle.read(), _PATH, "exec")
        except Exception:
            self._log("new %s not loaded, it has an error (the running script stays):\n" % CORE_FILE + traceback.format_exc())
            self._message("%s NOT reloaded: error in %s (see Log.txt)" % (MSG_NAME, CORE_FILE))
            return
        old, self._inst = self._inst, None
        try:
            if old is not None:
                old.disconnect()
        except Exception:
            self._log("disconnect before reload failed:\n" + traceback.format_exc())
        try:
            importlib.reload(_core_module)
            self._inst = _core_module.SeihQN4x4(self._c)
        except Exception:
            self._inst = None
            self._log("reload failed, the script is stopped until %s is fixed:\n" % CORE_FILE + traceback.format_exc())
            self._message("%s reload FAILED (see Log.txt)" % MSG_NAME)
            return
        try:
            self._c.request_rebuild_midi_map()
        except Exception:
            pass
        self._log("reloaded %s in %.2f s" % (CORE_FILE, time.time() - t0))
        self._message("%s reloaded" % MSG_NAME)

    def _message(self, text):
        try:
            self._c.show_message(text)
        except Exception:
            pass

    # what Live calls regularly / on shutdown
    def update_display(self):
        if AUTO_RELOAD:
            try:
                self._check()
            except Exception:
                self._log("reload check failed:\n" + traceback.format_exc())
        if self._inst is not None:
            self._inst.update_display()

    def disconnect(self):
        if self._inst is not None:
            self._inst.disconnect()
            self._inst = None

    def build_midi_map(self, midi_map_handle):
        if self._inst is not None:
            self._inst.build_midi_map(midi_map_handle)

    def receive_midi(self, midi_bytes):
        if self._inst is not None:
            self._inst.receive_midi(midi_bytes)


def create_instance(c_instance):
    # Reload seihqn4x4.py each time Live loads the script, so setting the Control
    # Surface slot to None and back picks up edits without restarting Live.
    importlib.reload(_core_module)
    return _Reloader(c_instance)
