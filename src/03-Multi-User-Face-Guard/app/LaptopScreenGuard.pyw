"""Face-only screen privacy with live, local enrollment preview."""
import ctypes
import hashlib
import hmac
import os
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path
import threading
import time

from PySide6 import QtCore, QtGui, QtWidgets
from control_security import ProtectedControls
from privacy_overlay import PrivacyOverlay
from face_store import FaceStore, authorized_present
from monitoring import FacePresence, load_eyes_enabled, save_eyes_enabled

ASSETS = Path(__file__).resolve().parent
BASE = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "LaptopScreenGuard" / "MultiUserFaceGuard"
BASE.mkdir(parents=True, exist_ok=True)
logging.basicConfig(
    handlers=[RotatingFileHandler(BASE / "LaptopScreenGuard.log", maxBytes=250_000, backupCount=1)],
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
APP_EDITION = 3
CAMERA_INDEX = 0
class Detector(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        self.stop = threading.Event()
        self.latest_frame = None
        self.camera_index = 0
        self.reconnect_requested = threading.Event()
        self.status = "Opening webcam"

    def run(self):
        try:
            import cv2

            while not self.stop.is_set():
                self.reconnect_requested.clear()
                capture = cv2.VideoCapture(self.camera_index, cv2.CAP_DSHOW)
                try:
                    capture.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                    capture.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                    while capture.isOpened() and not self.stop.is_set() and not self.reconnect_requested.is_set():
                        ok, frame = capture.read()
                        if not ok or frame is None or not frame.size:
                            break
                        self.latest_frame = (time.monotonic(), frame)
                        self.status = "Webcam active"
                        self.stop.wait(0.03)
                finally:
                    self.latest_frame = None
                    capture.release()
                self.status = "Webcam unavailable; retrying"
                self.stop.wait(1)
        except Exception:
            self.latest_frame = None
            self.status = "Webcam error. See LaptopScreenGuard.log."
            logging.exception("Webcam capture stopped")


class InputGuard:
    """Suppress desktop input only while an overlay is visible."""

    def __init__(self):
        self.user = ctypes.WinDLL("user32", use_last_error=True)
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        callback = ctypes.WINFUNCTYPE(
            ctypes.c_ssize_t, ctypes.c_int, ctypes.c_size_t, ctypes.c_void_p
        )
        self.user.SetWindowsHookExW.argtypes = (
            ctypes.c_int, callback, ctypes.c_void_p, ctypes.c_uint32
        )
        self.user.SetWindowsHookExW.restype = ctypes.c_void_p
        self.user.UnhookWindowsHookEx.argtypes = (ctypes.c_void_p,)
        self.user.UnhookWindowsHookEx.restype = ctypes.c_int
        self.user.CallNextHookEx.argtypes = (
            ctypes.c_void_p, ctypes.c_int, ctypes.c_size_t, ctypes.c_void_p
        )
        self.user.CallNextHookEx.restype = ctypes.c_ssize_t
        kernel.GetModuleHandleW.argtypes = (ctypes.c_wchar_p,)
        kernel.GetModuleHandleW.restype = ctypes.c_void_p
        self.module = kernel.GetModuleHandleW(None)
        self.keyboard_callback = callback(self.keyboard_event)
        self.mouse_callback = callback(self.mouse_event)
        self.handles = []
        self.keys = set()
        self.pause_requested = False

    def keyboard_event(self, code, message, data):
        if code != 0:
            return self.user.CallNextHookEx(None, code, message, data)
        key = ctypes.cast(data, ctypes.POINTER(ctypes.c_uint32)).contents.value
        if message in (0x100, 0x104):
            first_press = key not in self.keys
            self.keys.add(key)
            if (first_press and key == 0x7B
                    and self.keys.intersection((0x11, 0xA2, 0xA3))
                    and self.keys.intersection((0x10, 0xA0, 0xA1))):
                self.pause_requested = True
        elif message in (0x101, 0x105):
            self.keys.discard(key)
        return 1

    def mouse_event(self, code, message, data):
        if code != 0:
            return self.user.CallNextHookEx(None, code, message, data)
        return 1

    def start(self):
        self.keys.clear()
        self.pause_requested = False
        for hook_type, callback in ((13, self.keyboard_callback), (14, self.mouse_callback)):
            handle = self.user.SetWindowsHookExW(hook_type, callback, self.module, 0)
            if not handle:
                error = ctypes.get_last_error()
                self.stop()
                logging.error("Input blocking unavailable (Win32 error %s)", error)
                return False
            self.handles.append(handle)
        return True

    def stop(self):
        for handle in self.handles:
            self.user.UnhookWindowsHookEx(handle)
        self.handles.clear()
        self.keys.clear()
        self.pause_requested = False



class OwnerFace:
    def __init__(self, detector):
        self.detector = detector
        self.path = BASE / "owner-face.npz"
        self.store = FaceStore(self.path)
        self.enabled = self.path.exists()
        self.presence = FacePresence(load_eyes_enabled(BASE))
        self.request = None
        self.message = None
        self.preview = None
        self.error = None
        self.pose = None

    @property
    def last_seen(self):
        return self.presence.last_seen

    @last_seen.setter
    def last_seen(self, value):
        # Existing enrollment/removal controls invalidate recognition here.
        with self.presence._lock:
            self.presence.last_seen = value
            self.presence.closed_since = None

    @staticmethod
    def digest(pin, salt):
        return hashlib.scrypt(pin.encode(), salt=salt, n=16384, r=8, p=1)

    def run(self):
        try:
            import cv2
            from attention import Attention
            attention = Attention()
            cv2.setNumThreads(1)
            finder = cv2.FaceDetectorYN.create(str(ASSETS / "face_detection_yunet_2023mar.onnx"), "", (320, 240))
            matcher = cv2.FaceRecognizerSF.create(str(ASSETS / "face_recognition_sface_2021dec.onnx"), "")
            self.store.load()  # Validate existing data; a corrupt store stays protected.
            previous = None
            while not self.detector.stop.wait(0.20):
                request = self.request
                if request is not None:
                    pin, captured_feature, name, replace_id, photo = request
                    try:
                        self.store.save_change(pin, captured_feature, name, replace_id, photo=photo)
                        self.enabled = True
                        self.last_seen = float("-inf")
                        self.message = "Authorized face saved."
                    except Exception as error:
                        logging.exception("Face enrollment failed")
                        self.message = str(error)
                    finally:
                        self.request = None
                sample = self.detector.latest_frame
                if sample is None or sample[0] == previous:
                    continue
                previous, frame = sample
                small = cv2.resize(frame, (320, 240), interpolation=cv2.INTER_AREA)
                _, faces = finder.detect(small)
                features = []
                if faces is not None:
                    for face in faces:
                        features.append(matcher.feature(matcher.alignCrop(small, face)).copy())
                feature = features[0] if len(features) == 1 else None
                self.preview = (previous, small.copy(), None if faces is None else faces.copy(), feature)
                profiles, _, _ = self.store.load()
                # Associate eye landmarks with each matched face, never with a bystander.
                observations = attention.inspect(small)
                self.pose = observations[0][1] if len(observations) == 1 and len(features) == 1 else None
                authorized = False
                open_authorized = False
                closed_authorized = False
                for face, embedding in zip([] if faces is None else faces, features):
                    if not authorized_present(matcher, [embedding], profiles, cv2.FaceRecognizerSF_FR_COSINE):
                        continue
                    authorized = True
                    x, y, w, h = face[:4]
                    associated = [o for o in observations if x <= o[0][0]*320 <= x+w and y <= o[0][1]*240 <= y+h]
                    if len(associated) == 1:
                        if associated[0][2]:
                            open_authorized = True
                        else:
                            closed_authorized = True
                self.presence.observe(previous, authorized, open_authorized, closed_authorized)
        except Exception:
            logging.exception("Face recognition stopped")
            self.error = "Face engine unavailable. Check models and LaptopScreenGuard.log."
            self.message = self.error
            self.request = None



class ScanPreview(QtWidgets.QLabel):
    """Rounded live camera card with framing guides and animated scan line."""
    def __init__(self):
        super().__init__("Starting camera…")
        self.complete = False
        self.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.animation = QtCore.QTimer(self)
        self.animation.timeout.connect(self.update)
        self.animation.start(40)

    def resizeEvent(self, event):
        self.setFixedHeight(round(self.width()*3/4))
        super().resizeEvent(event)

    def paintEvent(self, event):
        painter = QtGui.QPainter(self)
        painter.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
        rect = QtCore.QRectF(self.rect()).adjusted(0, 0, -1, -1)
        clip = QtGui.QPainterPath()
        clip.addRoundedRect(rect, 22, 22)
        painter.setClipPath(clip)
        painter.fillRect(rect, QtGui.QColor("#102338"))
        pixmap = self.pixmap()
        if pixmap is not None and not pixmap.isNull():
            target = pixmap.scaled(self.size(), QtCore.Qt.AspectRatioMode.KeepAspectRatio,
                                   QtCore.Qt.TransformationMode.SmoothTransformation)
            painter.drawPixmap((self.width()-target.width())//2, (self.height()-target.height())//2, target)
        else:
            painter.setPen(QtGui.QColor("#cbd5e1"))
            painter.drawText(rect, QtCore.Qt.AlignmentFlag.AlignCenter, self.text())
        guide = rect.adjusted(22, 18, -22, -18)
        painter.setPen(QtGui.QPen(QtGui.QColor("#ffffff"), 3))
        for x, dx in ((guide.left(), 1), (guide.right(), -1)):
            for y, dy in ((guide.top(), 1), (guide.bottom(), -1)):
                painter.drawLine(QtCore.QPointF(x, y+dy*19), QtCore.QPointF(x, y))
                painter.drawLine(QtCore.QPointF(x, y), QtCore.QPointF(x+dx*19, y))
        if not self.complete:
            y = guide.top() + (time.monotonic() % 2.8)/2.8 * guide.height()
            painter.setPen(QtGui.QPen(QtGui.QColor(232, 121, 37, 180), 2))
            painter.drawLine(QtCore.QPointF(guide.left()+8, y), QtCore.QPointF(guide.right()-8, y))
        else:
            painter.setPen(QtGui.QPen(QtGui.QColor("#e87925"), 5))
            painter.drawRoundedRect(rect.adjusted(3,3,-3,-3), 20, 20)


class EnrollmentDialog(QtWidgets.QDialog):
    """Qt preview reuses the detector feed; it never opens a second camera."""

    def __init__(self, guard, replace_id=None, display_name="", authorized_pin=None):
        super().__init__(guard.management)
        self.replace_id = replace_id
        self.guard = guard
        self.owner = guard.owner
        self.feature = None
        self.photo = None
        self.frame_time = 0
        self.pending = False
        self.scan_stage = 0
        self.scan_since = None
        self.scan_last = None
        self.scan_identity = None
        self.setWindowTitle("LaptopScreenGuard | Face Enrollment")
        self.setWindowIcon(QtGui.QIcon(str(ASSETS / "LaptopScreenGuard.png")))
        self.resize(940, 560)
        self.setMinimumSize(800, 500)
        self.setStyleSheet("""
            QDialog {background:#f5f7fb; color:#14273e; font-family:'Segoe UI';}
            QLabel {color:#14273e; font-size:13px; background:transparent;}
            QLabel#heading {font-size:27px; font-weight:700;}
            QLabel#subtitle {color:#607087; font-size:12px;}
            QLabel#status {color:#607087; font-size:13px; padding:6px;}
            QLineEdit {background:#ffffff; border:1px solid #cbd5e1;
                border-radius:12px; padding:11px; font-size:14px; color:#14273e;}
            QLineEdit:focus {border:1px solid #e87925;}
            QPushButton {background:#ffffff; color:#607087; border:none;
                padding:12px 20px; border-radius:10px; font-size:13px;}
            QPushButton#capture {background:#12314f; color:white; font-weight:600;}
            QPushButton#capture:disabled {background:#cbd5e1; color:white;}
            QProgressBar {border:none; background:#e8eef7; border-radius:3px; min-height:5px; max-height:5px;}
            QProgressBar::chunk {background:#e87925; border-radius:3px;}
        """)
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(32, 20, 32, 24)
        layout.setSpacing(10)
        top = QtWidgets.QHBoxLayout()
        back = QtWidgets.QPushButton("‹")
        back.setFixedSize(34, 32)
        back.setStyleSheet("padding:0;background:white;color:#14273e;font-size:24px;border-radius:10px;")
        back.setAutoDefault(False)
        back.clicked.connect(self.reject)
        top.addWidget(back)
        brand = QtWidgets.QLabel("Face enrollment")
        brand.setObjectName("subtitle")
        brand.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        top.addWidget(brand, 1)
        top.addSpacing(34)
        layout.addLayout(top)
        self.heading = QtWidgets.QLabel("Replace authorized face" if replace_id else "Add authorized face")
        self.heading.setObjectName("heading")
        layout.addWidget(self.heading)
        self.subtitle = QtWidgets.QLabel("Add your face for automatic screen privacy.")
        self.subtitle.setObjectName("subtitle")
        self.subtitle.setWordWrap(True)
        layout.addWidget(self.subtitle)
        content = QtWidgets.QHBoxLayout()
        content.setSpacing(26)
        layout.addLayout(content, 1)
        camera_column = QtWidgets.QVBoxLayout()
        camera_column.setSpacing(10)
        details_column = QtWidgets.QVBoxLayout()
        details_column.setSpacing(12)
        content.addLayout(camera_column, 3)
        content.addLayout(details_column, 2)
        self.image = ScanPreview()
        self.image.setMinimumSize(240, 180)
        self.image.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding, QtWidgets.QSizePolicy.Policy.Fixed)
        camera_column.addWidget(self.image, 1)
        self.scan_title = QtWidgets.QLabel("Position your face inside the frame")
        self.scan_title.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.scan_title.setStyleSheet("font-size:16px;font-weight:600;")
        camera_column.addWidget(self.scan_title)
        self.progress = QtWidgets.QProgressBar()
        self.progress.setRange(0, 4)
        self.progress.setValue(0)
        self.progress.setTextVisible(False)
        camera_column.addWidget(self.progress)
        self.status = QtWidgets.QLabel("Waiting for camera…")
        self.status.setObjectName("status")
        self.status.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.status.setWordWrap(True)
        camera_column.addWidget(self.status)
        self.form = QtWidgets.QWidget()
        form_column = QtWidgets.QVBoxLayout(self.form)
        form_column.setContentsMargins(0, 0, 0, 0)
        form_column.setSpacing(8)
        self.person_name = QtWidgets.QLineEdit()
        self.person_name.setPlaceholderText("Full name")
        self.person_name.setMaxLength(40)
        self.person_name.setText("" if display_name == "Primary user" else display_name)
        form_column.addWidget(QtWidgets.QLabel("Authorized person"))
        form_column.addWidget(self.person_name)
        self.pin = QtWidgets.QLineEdit()
        self.pin.setEchoMode(QtWidgets.QLineEdit.EchoMode.Password)
        self.pin.setPlaceholderText("Existing app PIN" if self.owner.enabled else "Choose PIN · at least 6 digits")
        self.pin.setMaxLength(128)
        pin_label = QtWidgets.QLabel("Existing app PIN" if self.owner.enabled else "Choose your app PIN")
        form_column.addWidget(pin_label)
        form_column.addWidget(self.pin)
        if self.owner.enabled and authorized_pin is not None:
            # Use the PIN already verified for this dialog/session; never persist it.
            self.pin.setText(authorized_pin)
            self.pin.hide()
            pin_label.hide()
            verified = QtWidgets.QLabel("✓  Access verified for this session")
            verified.setStyleSheet("color:#607087;font-size:13px;")
            form_column.addWidget(verified)
        self.confirm = None
        if not self.owner.enabled:
            self.confirm = QtWidgets.QLineEdit()
            self.confirm.setEchoMode(QtWidgets.QLineEdit.EchoMode.Password)
            self.confirm.setPlaceholderText("Confirm app PIN")
            self.confirm.setMaxLength(128)
            form_column.addWidget(self.confirm)
        details_column.addWidget(self.form)
        note = QtWidgets.QLabel("◉  Processed on your laptop     ·     Good lighting recommended")
        note.setObjectName("subtitle")
        note.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        note.setWordWrap(True)
        details_column.addWidget(note)
        details_column.addStretch()
        buttons = QtWidgets.QHBoxLayout()
        self.cancel = QtWidgets.QPushButton("Cancel")
        self.cancel.setAutoDefault(False)
        self.cancel.clicked.connect(self.reject)
        buttons.addWidget(self.cancel)
        self.capture = QtWidgets.QPushButton("Waiting for details")
        self.capture.setObjectName("capture")
        self.capture.setAutoDefault(False)
        self.capture.setEnabled(False)
        self.capture.clicked.connect(self.reset_scan)
        buttons.addWidget(self.capture)
        details_column.addLayout(buttons)
        self.footer = QtWidgets.QLabel("Your face is saved automatically when the scan is complete.")
        self.footer.setObjectName("subtitle")
        self.footer.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.footer.setWordWrap(True)
        details_column.addWidget(self.footer)
        self.refresh_timer = QtCore.QTimer(self)
        self.refresh_timer.timeout.connect(self.refresh)
        self.refresh_timer.start(100)

    def reset_scan(self):
        self.scan_stage = 0
        self.scan_since = None
        self.scan_last = None
        self.progress.setValue(0)

    def accept(self):
        # Enter in a name/PIN field must never dismiss enrollment.
        if getattr(self, "completed", False):
            super().accept()

    def reject(self):
        if not self.pending:
            super().reject()

    def submit(self):
        pin = self.pin.text()
        if not self.person_name.text().strip():
            self.status.setText("Enter the person’s name first.")
            return
        if len(pin) < 6 or not pin.isascii() or not pin.isdecimal():
            self.status.setText("Enter an app PIN containing at least six digits.")
            return
        if self.confirm is not None and self.confirm.text() != pin:
            self.status.setText("The two PIN entries do not match.")
            return
        if self.feature is None or time.monotonic() - self.frame_time > 1:
            self.status.setText("Camera frame expired. Look at the camera and try again.")
            return
        self.owner.message = None
        self.pending = True
        self.capture.setEnabled(False)
        self.person_name.setEnabled(False)
        self.pin.setEnabled(False)
        if self.confirm is not None:
            self.confirm.setEnabled(False)
        # Save the embedding of the exact valid preview sample selected by the user.
        self.owner.request = (pin, self.feature.copy(), self.person_name.text().strip(), self.replace_id, self.photo)
        self.status.setText("Saving your face securely…")

    def refresh(self):
        if self.pending:
            message = self.owner.message
            if message is not None and self.owner.request is None:
                self.owner.message = None
                self.pending = False
                self.person_name.setEnabled(True)
                self.reset_scan()
                self.pin.setEnabled(True)
                if self.confirm is not None:
                    self.confirm.setEnabled(True)
                if message == "Authorized face saved.":
                    self.refresh_timer.stop()
                    self.completed = True
                    self.heading.setText("Face enrolled")
                    self.subtitle.setText("Your authorized face has been saved successfully.")
                    self.scan_title.setText("✓  Enrollment complete")
                    self.status.setText(self.person_name.text().strip() + " can now restore screen visibility.")
                    self.progress.setValue(4)
                    self.image.complete = True
                    self.image.update()
                    self.form.hide()
                    self.cancel.hide()
                    self.capture.setText("Continue")
                    self.capture.setEnabled(True)
                    self.capture.clicked.disconnect()
                    self.capture.clicked.connect(self.accept)
                    self.footer.setText("Continue to return to face management or resume monitoring.")
                else:
                    QtWidgets.QMessageBox.warning(self, "Enrollment", message)
            return
        sample = self.owner.preview
        self.feature = None
        self.photo = None
        self.capture.setEnabled(False)
        if self.owner.error:
            self.scan_since = None
            self.status.setText(self.owner.error)
            return
        if sample is None or time.monotonic() - sample[0] > 1:
            self.scan_since = None
            self.image.clear()
            self.image.setText("Camera unavailable — open the shutter and check camera permissions.")
            self.status.setText("Waiting for a fresh camera frame…")
            return
        import cv2
        timestamp, frame, faces, feature = sample
        view = cv2.resize(frame, (640, 480))
        count = 0 if faces is None else len(faces)
        ready = False
        text = "No face detected. Look at the camera and open the shutter."
        if count > 1:
            text = "More than one face detected. Please sit alone."
        elif count == 1:
            x, y, w, h = faces[0][:4]
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            roi = gray[max(0,int(y)):min(240,int(y+h)), max(0,int(x)):min(320,int(x+w))]
            if w < 65 or h < 65:
                text = "Move a little closer to the camera."
            elif x < 3 or y < 3 or x+w > 317 or y+h > 237:
                text = "Keep your whole face inside the preview."
            elif roi.size == 0 or roi.mean() < 45:
                text = "Your face is too dark. Add light in front of you."
            elif cv2.Laplacian(roi, cv2.CV_64F).var() < 20:
                text = "Hold still and check your camera focus."
            else:
                ready = feature is not None
                text = "Face ready. Complete your name and PIN to begin automatic scanning."
            color = (120, 210, 80) if ready else (40, 165, 245)
            # The preview paints soft framing guides instead of a detection box.
        rgb = cv2.cvtColor(cv2.flip(view, 1), cv2.COLOR_BGR2RGB)
        image = QtGui.QImage(rgb.data, rgb.shape[1], rgb.shape[0], rgb.strides[0], QtGui.QImage.Format.Format_RGB888).copy()
        pixmap = QtGui.QPixmap.fromImage(image).scaled(self.image.size(), QtCore.Qt.AspectRatioMode.KeepAspectRatio, QtCore.Qt.TransformationMode.SmoothTransformation)
        self.image.setPixmap(QtGui.QPixmap.fromImage(image))
        self.status.setText(text)
        self.frame_time = timestamp
        self.feature = feature if ready else None
        if ready:
            # Thumbnail comes from the same unmirrored sample as the embedding.
            pad = int(max(w, h) * 0.18)
            crop = frame[max(0,int(y)-pad):min(240,int(y+h)+pad),
                         max(0,int(x)-pad):min(320,int(x+w)+pad)]
            thumbnail = cv2.resize(crop, (128, 128), interpolation=cv2.INTER_AREA)
            ok, encoded = cv2.imencode('.jpg', thumbnail, [cv2.IMWRITE_JPEG_QUALITY, 85])
            self.photo = encoded.tobytes() if ok else None
        self.capture.setEnabled(True)
        self.capture.setText("Restart automatic scan")
        pin = self.pin.text()
        identity = (self.person_name.text().strip(), pin, self.confirm.text() if self.confirm else None)
        valid = bool(identity[0]) and 6 <= len(pin) <= 128 and pin.isascii() and pin.isdecimal() and (self.confirm is None or self.confirm.text() == pin)
        if identity != self.scan_identity:
            self.reset_scan()
            self.scan_identity = identity
        if not valid:
            self.capture.setEnabled(False)
            self.capture.setText("Waiting for details")
            self.status.setText("Enter the person's name. Scanning starts automatically." if self.pin.isHidden() else "Enter your name and PIN. Scanning starts automatically.")
            return
        stages = (("center", "Look straight at the camera"), ("left", "Turn your face slightly to your left"), ("right", "Turn your face slightly to your right"), ("center", "Look straight again and hold still"))
        self.progress.setValue(self.scan_stage)
        self.scan_title.setText("Scanning your face")
        wanted, instruction = stages[self.scan_stage]
        self.status.setText(f"Step {self.scan_stage+1}/4: {instruction}")
        if not ready or self.owner.pose != wanted:
            self.scan_since = None
            return
        if timestamp == self.scan_last:
            return
        self.scan_last = timestamp
        if self.scan_since is None:
            self.scan_since = timestamp
        if timestamp - self.scan_since >= 0.65:
            self.scan_stage += 1
            self.scan_since = None
            if self.scan_stage == 4:
                self.scan_stage = 3
                self.submit()


class FaceManager(QtWidgets.QDialog):
    def __init__(self, guard):
        super().__init__()
        self.guard = guard
        self.setWindowTitle("LaptopScreenGuard | Authorized Faces")
        self.setWindowIcon(guard.app.windowIcon())
        self.resize(610,510)
        self.setMinimumSize(500,420)
        self.setStyleSheet("QDialog{background:#f5f7fb;color:#14273e;} QLabel{color:#14273e;font-size:14px;} QListWidget{background:white;border:1px solid #cbd5e1;border-radius:10px;padding:8px;font-size:16px;} QPushButton{padding:10px;background:#12314f;color:white;border-radius:7px;} QPushButton:disabled{background:#cbd5e1;color:#64748b;}")
        layout = QtWidgets.QVBoxLayout(self)
        title=QtWidgets.QLabel("Authorized faces · 1 required, 3 optional")
        layout.addWidget(title)
        note=QtWidgets.QLabel("Any one registered person keeps the screen visible.\nMonitoring pauses while this PIN-protected window is open.")
        note.setWordWrap(True);layout.addWidget(note)
        self.list = QtWidgets.QListWidget()
        self.list.setIconSize(QtCore.QSize(72,72))
        self.list.setSpacing(5)
        layout.addWidget(self.list)
        row=QtWidgets.QHBoxLayout();layout.addLayout(row)
        self.add = QtWidgets.QPushButton("Add Face")
        self.replace = QtWidgets.QPushButton("Replace")
        self.remove = QtWidgets.QPushButton("Remove")
        for button in (self.add,self.replace,self.remove):row.addWidget(button)
        self.add.clicked.connect(lambda: self.guard.enroll_face())
        self.replace.clicked.connect(self.replace_selected)
        self.remove.clicked.connect(self.remove_selected)
        self.list.itemSelectionChanged.connect(self.selection_changed)
        close=QtWidgets.QPushButton("Done · Resume monitoring")
        close.clicked.connect(self.accept);layout.addWidget(close)
        self.refresh_profiles()

    def reject(self):
        if self.guard.enrollment is None:
            super().reject()

    def accept(self):
        if self.guard.enrollment is None:
            super().accept()

    def refresh_profiles(self):
        self.list.clear()
        try:
            profiles,_,_ = self.guard.owner.store.load()
            photos = self.guard.owner.store.photos()
            for key,name,_ in profiles:
                pixmap = QtGui.QPixmap()
                if key in photos:
                    pixmap.loadFromData(photos[key])
                has_photo = not pixmap.isNull()
                if not has_photo:
                    pixmap = QtGui.QPixmap(72,72)
                    pixmap.fill(QtGui.QColor("#e5edf5"))
                    painter = QtGui.QPainter(pixmap)
                    painter.setPen(QtGui.QColor("#12314f"))
                    font = QtGui.QFont("Segoe UI"); font.setPixelSize(27)
                    painter.setFont(font)
                    painter.drawText(pixmap.rect(),QtCore.Qt.AlignmentFlag.AlignCenter,name[:1].upper())
                    painter.end()
                text = name if has_photo else name + "\nPhoto not added · Select Replace to capture"
                item=QtWidgets.QListWidgetItem(QtGui.QIcon(pixmap),text)
                item.setSizeHint(QtCore.QSize(0,88))
                item.setData(QtCore.Qt.ItemDataRole.UserRole + 1,name)
                item.setData(QtCore.Qt.ItemDataRole.UserRole,key)
                self.list.addItem(item)
            self.add.setEnabled(len(profiles)<4)
            if profiles:self.list.setCurrentRow(0)
        except Exception:
            self.add.setEnabled(False)
            QtWidgets.QMessageBox.warning(self,"Face data","Unable to load face data. Check the app log or restore your backup.")
        self.selection_changed()

    def selection_changed(self):
        selected=self.list.currentItem() is not None
        self.replace.setEnabled(selected)
        self.remove.setEnabled(selected and self.list.count()>1)

    def replace_selected(self):
        item=self.list.currentItem()
        if item:self.guard.enroll_face(item.data(QtCore.Qt.ItemDataRole.UserRole),item.data(QtCore.Qt.ItemDataRole.UserRole + 1))

    def remove_selected(self):
        item=self.list.currentItem()
        if item is None:return
        answer=QtWidgets.QMessageBox.question(self,"Remove face","Remove " + item.data(QtCore.Qt.ItemDataRole.UserRole + 1) + " from authorized faces?")
        if answer != QtWidgets.QMessageBox.StandardButton.Yes:return
        try:
            # One fresh PIN check authorizes and performs the atomic removal.
            def remove_verified(pin):
                self.guard.owner.store.save_change(
                    pin, remove_id=item.data(QtCore.Qt.ItemDataRole.UserRole))
            if not self.guard.authorize_control("Remove authorized face", on_verified=remove_verified):
                return
            self.guard.owner.last_seen=float("-inf")
            self.refresh_profiles()
        except Exception as error:
            QtWidgets.QMessageBox.warning(self,"Remove face",str(error))


class Guard(ProtectedControls):
    def __init__(self, app):
        self.app = app
        self.install_base = BASE
        self.auth_active = False
        self.enrollment = None
        self.management = None
        self.face_management_active = False
        self.camera_preview_active = False
        self._management_pin = None
        self.settings_panel = None
        self._settings_pin = None
        self.paused = False
        self.hotkey_down = False
        self.input_guard = InputGuard()
        self.input_unavailable = False
        self.overlays = []
        self.detector = Detector()
        from desktop_helpers import load_camera
        self.detector.camera_index = load_camera(BASE)
        self.owner = OwnerFace(self.detector)
        self.owner_thread = None
        self.tray = QtWidgets.QSystemTrayIcon(
            QtGui.QIcon(str(ASSETS / "LaptopScreenGuard.png")), app
        )
        self.menu = QtWidgets.QMenu()
        self.menu.addAction("Open LaptopScreenGuard", self.show_settings)
        self.pause_action = self.menu.addAction("Pause monitoring")
        self.pause_action.setCheckable(True)
        self.pause_action.toggled.connect(self.set_paused)
        self.eyes_action = self.menu.addAction("Enable eyes-close detection")
        self.eyes_action.setCheckable(True)
        self.eyes_action.setChecked(self.owner.presence.eyes_enabled)
        self.eyes_action.setToolTip("Optional: hide after eyes stay closed for 1.5 seconds. Default OFF.")
        self.eyes_action.toggled.connect(self.set_eyes_enabled)
        self.menu.addAction("Manage Authorised Faces", self.manage_faces)
        self.menu.addAction("Exit LaptopScreenGuard", self.request_exit)
        self.tray.setContextMenu(self.menu)
        self.tray.activated.connect(self.tray_activated)
        self.tray.show()
        app.screenAdded.connect(self.rebuild_overlays)
        app.screenRemoved.connect(self.rebuild_overlays)
        self.timer = QtCore.QTimer(app)
        self.timer.timeout.connect(self.update)
        self.timer.start(25)
        app.aboutToQuit.connect(self.input_guard.stop)
        app.aboutToQuit.connect(self.detector.stop.set)
        self.detector.start()
        if self.owner.enabled:
            self.start_owner()

        self.init_controls(face=True)


    def tray_activated(self, reason):
        if reason == QtWidgets.QSystemTrayIcon.ActivationReason.DoubleClick:
            self.show_settings()

    def show_settings(self):
        if self.settings_panel is not None:
            self.settings_panel.showNormal()
            self.settings_panel.raise_()
            self.settings_panel.activateWindow()
            return
        pin = []
        if self.owner.enabled and not self.authorize_control("Open app settings", on_verified=pin.append):
            return
        self._settings_pin = pin[0] if pin else None
        from app_ui import SettingsWindow
        self.settings_panel = SettingsWindow(self)
        self.rebuild_overlays()
        self.settings_panel.finished.connect(self.close_settings)
        self.settings_panel.show()

    def close_settings(self, _result):
        panel = self.settings_panel
        self.settings_panel = None
        self.face_management_active = False
        self.camera_preview_active = False
        self._settings_pin = None
        if panel is not None:
            panel.refresh_timer.stop()
            panel.deleteLater()

    def authorize_control(self, action, on_verified=None):
        reusable = ("Manage authorized faces", "Change eyes-close detection", "Open face enrollment", "Reconnect camera", "Test camera")
        if action in reusable and self.settings_panel is not None and self._settings_pin is not None:
            if on_verified is not None:
                on_verified(self._settings_pin)
            return True
        return super().authorize_control(action, on_verified)

    def request_exit(self):
        if not self.owner.enabled:
            self.app.quit()
        else:
            super().request_exit()

    def set_eyes_enabled(self, enabled):
        if not self.owner.enabled:
            with QtCore.QSignalBlocker(self.eyes_action):
                self.eyes_action.setChecked(False)
            return
        previous = self.owner.presence.eyes_enabled
        if enabled == previous:
            return
        in_management = self.management is not None and self._management_pin is not None
        if not in_management and not self.authorize_control("Change eyes-close detection"):
            blocker = QtCore.QSignalBlocker(self.eyes_action)
            self.eyes_action.setChecked(previous)
            return
        try:
            save_eyes_enabled(BASE, enabled)
        except OSError:
            logging.exception("Unable to save eyes-close preference")
            blocker = QtCore.QSignalBlocker(self.eyes_action)
            self.eyes_action.setChecked(previous)
            QtWidgets.QMessageBox.warning(None, "Eyes-close detection", "Could not save the setting. Please check free space and folder access.")
            return
        self.owner.presence.set_eyes_enabled(enabled)
        self.tray.showMessage("LaptopScreenGuard", "Eyes-close detection ON · 1.5 seconds" if enabled else "Eyes-close detection OFF · Face recognition remains ON")

    def start_owner(self):
        if self.owner_thread is None or not self.owner_thread.is_alive():
            self.owner_thread = threading.Thread(target=self.owner.run, daemon=True)
            self.owner_thread.start()

    def enroll_face(self, replace_id=None, display_name=""):
        if self.enrollment is not None:
            self.enrollment.raise_()
            self.enrollment.activateWindow()
            return
        authorized_pin = self._settings_pin or (getattr(self, "_management_pin", None) if self.management is not None else None)
        if self.owner.enabled and authorized_pin is None:
            verified = []
            if not self.authorize_control("Open face enrollment", on_verified=verified.append):
                return
            authorized_pin = verified.pop()
        self.start_owner()
        self.enrollment = EnrollmentDialog(self, replace_id, display_name, authorized_pin)
        self.rebuild_overlays()
        self.enrollment.finished.connect(self.finish_enrollment)
        if self.settings_panel is None:
            self.show_settings()
        self.settings_panel.embed_enrollment(self.enrollment)

    def remember_management_pin(self, pin):
        self._management_pin = pin

    def manage_faces(self):
        if self.settings_panel is None:
            self.show_settings()
        if self.settings_panel is not None:
            if self.owner.enabled and not self.authorize_control("Manage authorized faces"):
                return
            self.settings_panel.select_page(1)

    def finish_management(self, _result):
        dialog = self.management
        self.management = None
        self._management_pin = None
        if dialog is not None:
            dialog.deleteLater()

    def finish_enrollment(self, _result):
        dialog = self.enrollment
        self.enrollment = None
        if not self.owner.enabled:
            self.show_settings()
        if dialog is not None:
            dialog.refresh_timer.stop()
            dialog.pin.clear()
            if dialog.confirm is not None:
                dialog.confirm.clear()
            dialog.deleteLater()
        if self.settings_panel is not None:
            self.settings_panel.finish_embedded()
            self.settings_panel.refresh()

    def rebuild_overlays(self, *_):
        for overlay in self.overlays:
            overlay.hide()
            overlay.deleteLater()
        self.overlays.clear()
        self.input_guard.stop()
        self.input_unavailable = False

    def update(self):
        key_down = ctypes.windll.user32.GetAsyncKeyState
        pressed = all(key_down(key) & 0x8000 for key in (0x11, 0x10, 0x7B))
        if not self.auth_active and (self.input_guard.pause_requested or (pressed and not self.hotkey_down)):
            self.input_guard.pause_requested = False
            self.set_paused(not self.paused)
        self.hotkey_down = pressed

        now = time.monotonic()
        message = self.owner.message
        if message is not None and self.enrollment is None:
            self.owner.message = None
            self.tray.showMessage("LaptopScreenGuard", message)
        self.pause_action.setEnabled(self.owner.enabled)
        self.eyes_action.setEnabled(self.owner.enabled)
        owner_away = self.owner.enabled and self.owner.presence.away(now)
        cover = owner_away and not self.paused and self.enrollment is None and self.management is None and not self.face_management_active and not self.camera_preview_active
        if cover and not self.overlays:
            for screen in self.app.screens():
                overlay = PrivacyOverlay(3, "multi", ASSETS / "LaptopScreenGuard.png")
                overlay.setWindowFlags(
                    QtCore.Qt.WindowType.FramelessWindowHint
                    | QtCore.Qt.WindowType.WindowStaysOnTopHint
                    | QtCore.Qt.WindowType.Tool
                    | QtCore.Qt.WindowType.WindowDoesNotAcceptFocus
                )
                overlay.setAttribute(QtCore.Qt.WidgetAttribute.WA_ShowWithoutActivating)

                overlay.setGeometry(screen.geometry())
                screen.geometryChanged.connect(overlay.setGeometry)
                overlay.show()
                self.overlays.append(overlay)
            if self.overlays and not self.auth_active:
                self.input_unavailable = not self.input_guard.start()
        elif not cover and self.overlays:
            self.rebuild_overlays()

        if self.overlays and not self.auth_active and not self.input_guard.handles and not self.input_unavailable:
            self.input_unavailable = not self.input_guard.start()

        status = "Enrolling face" if self.enrollment is not None else ("Paused" if self.paused else self.detector.status)
        if self.input_unavailable:
            status = "Input blocking unavailable. See LaptopScreenGuard.log."
        status += " | Eyes: " + ("ON" if self.owner.presence.eyes_enabled else "OFF")
        self.tray.setToolTip(f"LaptopScreenGuard | Multi-User Face Guard | {status}")


def main():
    from edition_runtime import run
    run(Guard, ASSETS, data_base=BASE)


if __name__ == '__main__':
    main()
