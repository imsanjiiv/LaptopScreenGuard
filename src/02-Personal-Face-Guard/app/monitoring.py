"""Optional eyes-close monitoring with persistent opt-in and blink debounce."""
import json
import logging
import os
from pathlib import Path
import tempfile
import threading

SETTINGS_FILE = "monitoring-settings.json"
EYES_CLOSED_SECONDS = 1.5
FACE_ABSENT_SECONDS = 2.0


def load_eyes_enabled(base):
    """Missing, invalid or older settings never opt users into eye detection."""
    try:
        data = json.loads((Path(base) / SETTINGS_FILE).read_text(encoding="utf-8"))
        return isinstance(data, dict) and data.get("eyes_enabled") is True
    except (OSError, ValueError):
        return False


def save_eyes_enabled(base, enabled):
    """Replace atomically so interrupted writes leave the previous setting intact."""
    base = Path(base)
    fd, name = tempfile.mkstemp(prefix=".monitoring-", suffix=".tmp", dir=base)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump({"eyes_enabled": bool(enabled)}, stream)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, base / SETTINGS_FILE)
    finally:
        Path(name).unlink(missing_ok=True)


class FacePresence:
    """Share recognition state safely between the camera worker and Qt thread."""
    def __init__(self, eyes_enabled=False):
        self._lock = threading.Lock()
        self.eyes_enabled = bool(eyes_enabled)
        self.last_seen = float("-inf")
        self.closed_since = None

    def set_eyes_enabled(self, enabled):
        with self._lock:
            self.eyes_enabled = bool(enabled)
            self.closed_since = None
            # Require a fresh camera observation after a mode change.
            self.last_seen = float("-inf")

    def observe(self, stamp, authorized, open_authorized, closed_authorized):
        with self._lock:
            if not self.eyes_enabled:
                self.closed_since = None
                if authorized:
                    self.last_seen = stamp
            elif open_authorized:
                # Any authorized open-eyed face wins in the multi-user edition.
                self.last_seen = stamp
                self.closed_since = None
            elif closed_authorized:
                if self.closed_since is None:
                    self.closed_since = stamp
            else:
                # Missing/ambiguous landmarks do not count as continuous closure.
                self.closed_since = None

    def away(self, now):
        with self._lock:
            if self.eyes_enabled and self.closed_since is not None:
                return now - self.closed_since >= EYES_CLOSED_SECONDS
            return now - self.last_seen >= FACE_ABSENT_SECONDS
