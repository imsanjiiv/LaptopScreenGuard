"""Local webcam phone detection for the signed-in Windows desktop."""
import ctypes
import logging
import os
from logging.handlers import RotatingFileHandler
from pathlib import Path
import threading
import time

from PySide6 import QtCore, QtGui, QtWidgets
from control_security import ProtectedControls
from privacy_overlay import PrivacyOverlay

ASSETS = Path(__file__).resolve().parent
BASE = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "LaptopScreenGuard" / "PhoneCameraGuard"
BASE.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("YOLO_CONFIG_DIR",str(BASE / "detector-config"))
logging.basicConfig(
    handlers=[RotatingFileHandler(BASE / "LaptopScreenGuard.log", maxBytes=250_000, backupCount=1)],
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
CAMERA_INDEX = 0
PROTECTION_MODE = 3
CONFIDENCE = 0.45
RESTORE_SECONDS = 2.0
FRAME_TIMEOUT_SECONDS = 0.75


def frame_is_unusable(gray):
    # Dark and uniform feeds include physical shutters and some placeholders.
    pixels = gray[::4, ::4]
    if (pixels < 32).mean() >= 0.98 or pixels.std() < 3.0:
        return True

    if PROTECTION_MODE != 3:
        return False

    # A near-lens cover can create a broad brightness gradient while
    # removing almost all fine detail. Measure local contrast at native scale.
    sampled = gray[::2, ::2].astype("int16")
    horizontal = abs(sampled[:, 2:] - sampled[:, :-2])
    vertical = abs(sampled[2:, :] - sampled[:-2, :])
    if not horizontal.size or not vertical.size:
        return False
    return all(
        (differences >= 7).mean() < 0.005 and differences.mean() < 2.5
        for differences in (horizontal, vertical)
    )


class ScreenProtection:
    def __init__(self, now):
        self.started_at = now
        self.camera_blocked = False
        self.recovery_started = None

    def update(self, now, camera_state, last_phone, paused):
        frame_at, usable = camera_state
        stalled = now - (frame_at if frame_at is not None else self.started_at) >= FRAME_TIMEOUT_SECONDS
        phone_visible = now - last_phone < RESTORE_SECONDS
        if PROTECTION_MODE != 1 and (usable is False or stalled):
            self.camera_blocked = True
            self.recovery_started = None
        elif phone_visible or not usable:
            self.recovery_started = None
        elif self.camera_blocked:
            if self.recovery_started is None:
                self.recovery_started = now
            elif now - self.recovery_started >= RESTORE_SECONDS:
                self.camera_blocked = False
                self.recovery_started = None
        return not paused and (phone_visible or self.camera_blocked)


class Detector(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        self.stop = threading.Event()
        self.camera_state = (None, None)
        self.latest_frame = None
        self.last_phone = float("-inf")
        self.status = "Opening camera"
        self.model_status = "Loading phone detector"
        self.model_ready = False
        self.camera_index = 0
        self.reconnect_requested = threading.Event()

    def publish_unusable(self):
        self.camera_state = (time.monotonic(), False)
        self.latest_frame = None

    def run(self):
        try:
            import cv2

            threading.Thread(target=self.detect_phones, daemon=True).start()
            while not self.stop.is_set():
                self.status = "Opening camera"
                self.reconnect_requested.clear()
                capture = cv2.VideoCapture(self.camera_index, cv2.CAP_DSHOW)
                try:
                    capture.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                    capture.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                    while capture.isOpened() and not self.stop.is_set() and not self.reconnect_requested.is_set():
                        ok, frame = capture.read()
                        if not ok or frame is None or not frame.size:
                            self.publish_unusable()
                            break

                        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                        if PROTECTION_MODE != 1 and frame_is_unusable(gray):
                            self.publish_unusable()
                            self.status = "Camera view dark or obstructed"
                        else:
                            now = time.monotonic()
                            self.camera_state = (now, True)
                            self.latest_frame = (now, frame)
                            self.status = "Monitoring"

                        # Bound CPU use without waiting for the phone model.
                        self.stop.wait(0.02)
                    self.publish_unusable()
                finally:
                    capture.release()
                self.status = "Camera unavailable. Retrying."
                self.stop.wait(3)
        except Exception:
            self.publish_unusable()
            self.status = "Camera error. See LaptopScreenGuard.log."
            logging.exception("Camera capture stopped")

    def detect_phones(self):
        try:
            import torch
            torch.set_num_threads(2)
            from ultralytics import YOLO

            model_file = ASSETS / "yolo11n.pt"
            if not model_file.is_file():
                raise FileNotFoundError(model_file)
            model = YOLO(str(model_file))
            phone_class = next(key for key, name in model.names.items() if name == "cell phone")
            self.model_status = ""
            self.model_ready = True
            last_processed = None
            while not self.stop.is_set():
                sample = self.latest_frame
                if sample is None or sample[0] == last_processed:
                    self.stop.wait(0.03)
                    continue

                last_processed, frame = sample
                result = model.predict(
                    frame, classes=[phone_class], imgsz=640,
                    conf=CONFIDENCE, device="cpu", verbose=False, save=False,
                )[0]
                if len(result.boxes):
                    self.last_phone = time.monotonic()
                self.stop.wait(0.12)
        except Exception:
            self.model_ready = False
            self.model_status = "Phone detector error. See LaptopScreenGuard.log."
            logging.exception("Phone detection stopped")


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


class Guard(ProtectedControls):
    def __init__(self, app):
        self.app = app
        self.install_base = BASE
        self.auth_active = False
        self.settings_panel = None
        self._settings_pin = None
        self._initial_settings = not (BASE / "control-pin.json").exists()
        self.paused = False
        self.hotkey_down = False
        self.input_guard = InputGuard()
        self.input_unavailable = False
        self.overlays = []
        self.detector = Detector()
        from desktop_helpers import load_camera
        self.detector.camera_index = load_camera(BASE)
        self.camera_preview_active = False
        self.protection = ScreenProtection(time.monotonic())
        self.tray = QtWidgets.QSystemTrayIcon(
            QtGui.QIcon(str(ASSETS / "LaptopScreenGuard.png")), app
        )
        self.menu = QtWidgets.QMenu()
        self.menu.addAction("Open LaptopScreenGuard",self.show_settings)
        self.pause_action = self.menu.addAction("Pause monitoring")
        self.pause_action.setCheckable(True)
        self.pause_action.toggled.connect(self.set_paused)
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

        self.init_controls(face=False)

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
        if self.control_pin.exists() and not self._initial_settings and not self.authorize_control("Open app settings", on_verified=pin.append):
            return
        self._initial_settings = False
        self._settings_pin = pin[0] if pin else None
        from phone_ui import SettingsWindow
        self.settings_panel = SettingsWindow(self)
        self.rebuild_overlays()
        self.settings_panel.finished.connect(self.close_settings)
        self.settings_panel.show()

    def close_settings(self, _result):
        panel = self.settings_panel
        self.settings_panel = None
        self._settings_pin = None
        self.camera_preview_active = False
        if panel is not None:
            panel.refresh_timer.stop()
            panel.deleteLater()

    def authorize_control(self, action, on_verified=None):
        reusable = ("Reconnect camera", "Test camera")
        if action in reusable and self.settings_panel is not None and self._settings_pin is not None:
            if on_verified is not None:
                on_verified(self._settings_pin)
            return True
        return super().authorize_control(action, on_verified)

    def request_exit(self):
        if not self.control_pin.exists():
            self.app.quit()
        else:
            super().request_exit()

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
        cover = self.protection.update(
            now, self.detector.camera_state, self.detector.last_phone, self.paused or self.camera_preview_active or not self.control_pin.exists() or not self.detector.model_ready
        )
        # A camera block takes precedence when several triggers overlap.
        reason = ("cover" if PROTECTION_MODE == 3 else "camera") if self.protection.camera_blocked else "phone"
        for active_overlay in self.overlays:
            active_overlay.set_reason(reason)
        if cover and not self.overlays:
            for screen in self.app.screens():
                overlay = PrivacyOverlay(1, reason, ASSETS / "LaptopScreenGuard.png")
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

        status = "Paused" if self.paused else self.detector.status
        if status == "Monitoring" and self.detector.model_status:
            status = self.detector.model_status
        if self.input_unavailable:
            status = "Input blocking unavailable. See LaptopScreenGuard.log."
        self.tray.setToolTip(f"LaptopScreenGuard | Phone & Camera Guard | {status}")


def main():
    from edition_runtime import run
    run(Guard, ASSETS, data_base=BASE)


if __name__ == '__main__':
    main()
