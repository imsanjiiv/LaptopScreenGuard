"""Atomic local face profiles, backward compatible with owner-face.npz."""
import hashlib
import hmac
import os
from pathlib import Path
import threading
import uuid
import numpy as np

MAX_FACES = 4

class FaceStore:
    def __init__(self, path):
        self.path = Path(path)
        self.lock = threading.RLock()

    @staticmethod
    def digest(pin, salt):
        return hashlib.scrypt(pin.encode(), salt=salt, n=16384, r=8, p=1)

    def load(self):
        with self.lock:
            if not self.path.exists():
                return [], None, None
            with np.load(self.path, allow_pickle=False) as saved:
                salt, digest = bytes(saved['salt']), bytes(saved['digest'])
                if 'features' in saved:
                    features, names, ids = saved['features'], saved['names'], saved['ids']
                else:
                    features = np.asarray(saved['feature']).reshape(1, -1)
                    names, ids = ['Primary user'], ['primary']
                if not 1 <= len(features) <= MAX_FACES or len(names) != len(features) or len(ids) != len(features):
                    raise ValueError('Invalid face profile count')
                profiles = []
                for key, name, feature in zip(ids, names, features):
                    f = np.asarray(feature, dtype=np.float32).reshape(1,-1)
                    if f.shape != (1,128) or not np.isfinite(f).all() or np.linalg.norm(f) == 0:
                        raise ValueError('Invalid face embedding')
                    profiles.append((str(key), str(name), f.copy()))
                if len({p[0] for p in profiles}) != len(profiles):
                    raise ValueError('Duplicate profile IDs')
                return profiles, salt, digest

    def photos(self):
        """Return small display thumbnails; never used for recognition."""
        with self.lock:
            if not self.path.exists():
                return {}
            with np.load(self.path, allow_pickle=False) as saved:
                return {key[6:]: saved[key].astype(np.uint8).tobytes()
                        for key in saved.files if key.startswith('photo_')
                        and saved[key].dtype == np.uint8 and saved[key].ndim == 1
                        and 0 < saved[key].size <= 100_000}

    def save_change(self, pin, feature=None, name='', replace_id=None, remove_id=None, photo=None):
        with self.lock:
            profiles, salt, digest = self.load()
            photos = self.photos()
            if profiles:
                if not hmac.compare_digest(self.digest(pin, salt), digest):
                    raise ValueError('Incorrect app PIN.')
            else:
                if not (6 <= len(pin) <= 128 and pin.isascii() and pin.isdecimal()):
                    raise ValueError('Use at least six digits for your PIN.')
                salt = os.urandom(16)
                digest = self.digest(pin, salt)
            if remove_id is not None:
                if len(profiles) <= 1:
                    raise ValueError('Keep at least one registered face.')
                if not any(p[0] == remove_id for p in profiles):
                    raise ValueError('Face no longer exists.')
                profiles = [p for p in profiles if p[0] != remove_id]
                photos.pop(remove_id, None)
            else:
                name = name.strip()
                if not name or len(name) > 40:
                    raise ValueError('Enter a name between 1 and 40 characters.')
                f = np.asarray(feature, dtype=np.float32).reshape(1,-1)
                if f.shape != (1,128) or not np.isfinite(f).all() or np.linalg.norm(f) == 0:
                    raise ValueError('Invalid face sample. Capture again.')
                if replace_id is None:
                    if len(profiles) >= MAX_FACES:
                        raise ValueError('This edition allows one face. Use Replace to change it.')
                    replace_id = uuid.uuid4().hex
                    profiles.append((replace_id, name, f.copy()))
                else:
                    if not any(p[0] == replace_id for p in profiles):
                        raise ValueError('Face no longer exists.')
                    profiles = [(key, name, f.copy()) if key == replace_id else (key, old_name, old_f)
                                for key, old_name, old_f in profiles]
                if photo is not None:
                    if not isinstance(photo, bytes) or not 0 < len(photo) <= 100_000:
                        raise ValueError('Invalid profile photo. Capture again.')
                    photos[replace_id] = photo
                else:
                    photos.pop(replace_id, None)
            photo_arrays = {'photo_' + key: np.frombuffer(value, dtype=np.uint8)
                            for key, value in photos.items() if any(p[0] == key for p in profiles)}
            temp = self.path.with_suffix('.tmp')
            try:
                with temp.open('wb') as stream:
                    np.savez(stream, feature=profiles[0][2],
                             features=np.stack([p[2].reshape(-1) for p in profiles]),
                             names=np.asarray([p[1] for p in profiles]),
                             ids=np.asarray([p[0] for p in profiles]), salt=salt, digest=digest, **photo_arrays)
                    stream.flush()
                    os.fsync(stream.fileno())
                os.replace(temp, self.path)
            finally:
                temp.unlink(missing_ok=True)
            return profiles


def authorized_present(matcher, features, profiles, metric, threshold=0.45):
    """Any registered match is sufficient, even with other people present."""
    return any(matcher.match(feature, profile[2], metric) >= threshold
               for feature in features for profile in profiles)
