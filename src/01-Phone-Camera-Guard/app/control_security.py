"""Local PIN verification for voluntary tray controls, not OS tamper protection."""
import hashlib
import hmac
import json
import os
import time
from pathlib import Path
from PySide6 import QtCore, QtGui, QtWidgets

class ControlPIN:
    def __init__(self, base, face=False):
        self.base = Path(base)
        self.face = face
        self.path = self.base / "control-pin.json"

    def exists(self):
        return (self.base / "owner-face.npz").exists() if self.face else self.path.exists()

    @staticmethod
    def digest(pin, salt):
        return hashlib.scrypt(pin.encode(), salt=salt, n=16384, r=8, p=1)

    @staticmethod
    def valid(pin):
        return 6 <= len(pin) <= 128 and pin.isascii() and pin.isdecimal()

    def save(self, pin):
        if not self.valid(pin):
            raise ValueError("Use 6 or more digits.")
        salt = os.urandom(16)
        temporary = self.path.with_suffix(".tmp")
        temporary.write_text(json.dumps({"salt":salt.hex(), "digest":self.digest(pin,salt).hex()}))
        temporary.replace(self.path)

    def verify(self, pin):
        try:
            if self.face:
                import numpy as np
                with np.load(self.base / "owner-face.npz", allow_pickle=False) as data:
                    salt, expected = bytes(data["salt"]), bytes(data["digest"])
            else:
                data = json.loads(self.path.read_text())
                salt, expected = bytes.fromhex(data["salt"]), bytes.fromhex(data["digest"])
            return hmac.compare_digest(self.digest(pin,salt), expected)
        except Exception:
            return False

class ProtectedControls:
    def init_controls(self, face=False):
        self.control_pin = ControlPIN(BASE_FOR(self), face)
        self.auth_active = False
        self.auth_failures = 0
        self.auth_retry_after = 0
        if not face and not self.control_pin.exists():
            QtCore.QTimer.singleShot(0, self.setup_control_pin)

    def pin_dialog(self, title, text):
        dialog = QtWidgets.QInputDialog()
        dialog.setWindowTitle("LaptopScreenGuard | " + title)
        dialog.setWindowIcon(self.app.windowIcon())
        dialog.setWindowFlag(QtCore.Qt.WindowType.WindowStaysOnTopHint, True)
        dialog.setLabelText(text)
        dialog.setTextEchoMode(QtWidgets.QLineEdit.EchoMode.Password)
        dialog.resize(390, 180)
        dialog.setStyleSheet("QInputDialog {background:#f5f7fb;} QLabel {color:#14273e; font-size:14px;} QLineEdit {padding:10px; border:1px solid #cbd5e1; border-radius:8px;} QPushButton {padding:9px 18px;}")
        return dialog.textValue() if dialog.exec() == QtWidgets.QDialog.DialogCode.Accepted else None

    def setup_control_pin(self):
        if self.auth_active or self.control_pin.exists():
            return
        self.auth_active = True
        self.input_guard.stop()
        dialog = QtWidgets.QDialog(self.settings_panel)
        dialog.setWindowTitle("LaptopScreenGuard | Set app PIN")
        dialog.setMinimumWidth(400)
        layout = QtWidgets.QVBoxLayout(dialog)
        layout.addWidget(QtWidgets.QLabel("Choose an app PIN (6 or more digits)"))
        first = QtWidgets.QLineEdit(); first.setEchoMode(QtWidgets.QLineEdit.EchoMode.Password); layout.addWidget(first)
        layout.addWidget(QtWidgets.QLabel("Confirm app PIN"))
        confirm = QtWidgets.QLineEdit(); confirm.setEchoMode(QtWidgets.QLineEdit.EchoMode.Password); layout.addWidget(confirm)
        error = QtWidgets.QLabel(); error.setWordWrap(True); error.setStyleSheet("color:#c62828"); layout.addWidget(error)
        buttons = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.StandardButton.Cancel)
        save = buttons.addButton("Save PIN", QtWidgets.QDialogButtonBox.ButtonRole.ActionRole); layout.addWidget(buttons)
        def commit():
            if not self.control_pin.valid(first.text()):
                error.setText("Use at least six digits for your PIN."); return
            if first.text() != confirm.text():
                error.setText("PIN confirmation does not match. Please try again."); return
            try:
                self.control_pin.save(first.text()); self._settings_pin = first.text(); dialog.accept()
            except Exception:
                error.setText("Unable to save the PIN. Check the local data folder permissions.")
        save.clicked.connect(commit); confirm.returnPressed.connect(commit); buttons.rejected.connect(dialog.reject)
        try:
            dialog.exec()
        finally:
            self.auth_active = False
            if self.settings_panel is not None: self.settings_panel.refresh()

    def authorize_control(self, action, on_verified=None):
        if self.auth_active or not self.control_pin.exists():
            return False
        self.auth_active = True
        self.input_guard.stop()
        dialog = QtWidgets.QDialog()
        dialog.setWindowTitle("LaptopScreenGuard | Enter app PIN")
        dialog.setWindowIcon(self.app.windowIcon())
        dialog.setWindowFlag(QtCore.Qt.WindowType.WindowStaysOnTopHint, True)
        dialog.setMinimumWidth(400)
        dialog.setStyleSheet("QDialog{background:#fff;} QLabel{color:#14273e;} QLineEdit{padding:12px;border:1px solid #dae1eb;border-radius:7px;} QPushButton{padding:10px 22px;}")
        layout=QtWidgets.QVBoxLayout(dialog)
        layout.addWidget(QtWidgets.QLabel(action))
        field=QtWidgets.QLineEdit();field.setEchoMode(QtWidgets.QLineEdit.EchoMode.Password);layout.addWidget(field)
        error=QtWidgets.QLabel();error.setStyleSheet("color:#c62828");error.setWordWrap(True);layout.addWidget(error)
        buttons=QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.StandardButton.Cancel)
        submit=buttons.addButton("Continue",QtWidgets.QDialogButtonBox.ButtonRole.ActionRole);layout.addWidget(buttons)
        verified=[]
        def refresh():
            remaining=max(0,int(self.auth_retry_after-time.monotonic()+0.99))
            submit.setEnabled(not remaining)
            if remaining:error.setText(f"Too many attempts. Try again in {remaining} seconds.")
            elif error.text().startswith("Too many"):error.setText("Enter your PIN to try again.")
        def check():
            if time.monotonic()<self.auth_retry_after:return
            if self.control_pin.verify(field.text()):
                verified.append(field.text());self.auth_failures=0;dialog.accept();return
            self.auth_failures+=1
            field.setStyleSheet("border:1px solid #d32f2f;padding:12px;border-radius:7px;")
            error.setText("Incorrect PIN. Please try again.")
            field.selectAll();field.setFocus();submit.setText("Try again")
            if self.auth_failures>=5:
                self.auth_failures=0;self.auth_retry_after=time.monotonic()+30
            refresh()
        submit.clicked.connect(check);field.returnPressed.connect(check);buttons.rejected.connect(dialog.reject)
        timer=QtCore.QTimer(dialog);timer.timeout.connect(refresh);timer.start(200);refresh()
        try:
            if dialog.exec()!=QtWidgets.QDialog.DialogCode.Accepted:return False
            if on_verified is not None:on_verified(verified[0])
            return True
        finally:
            self.auth_active=False

    def request_exit(self):
        if self.authorize_control("Exit LaptopScreenGuard"):
            self.app.quit()

    def set_paused(self, paused):
        if paused == self.paused:
            return
        if not paused or self.authorize_control("Pause monitoring"):
            self.paused = paused
        blocker = QtCore.QSignalBlocker(self.pause_action)
        self.pause_action.setChecked(self.paused)
        del blocker

# The main module passes its installation directory explicitly.
def BASE_FOR(guard):
    return guard.install_base
