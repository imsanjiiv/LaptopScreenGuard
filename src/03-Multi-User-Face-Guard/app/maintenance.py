"""Authorize an app update/removal; never terminate another edition forcibly."""
import json
import os
from pathlib import Path
import sys
from PySide6 import QtCore, QtGui, QtWidgets
from control_security import ControlPIN
CONFIG=json.loads(Path(__file__).with_name('edition.json').read_text(encoding='utf-8'))
from edition_runtime import ROOT, request_stop

DATA=ROOT/'MultiUserFaceGuard'
app=QtWidgets.QApplication([])
app.setWindowIcon(QtGui.QIcon(str(Path(__file__).with_name('LaptopScreenGuard.png'))))
try:
    if not DATA.exists():sys.exit(0)
    lock=QtCore.QLockFile(str(DATA/'LaptopScreenGuard.lock'))
    lock.setStaleLockTime(0)
    allowed=False
    if not lock.tryLock(0):
        try:active=json.loads((ROOT/'active-edition.json').read_text())['id']
        except (OSError,ValueError,KeyError):active=None
        if active!='MultiUserFaceGuard' or not request_stop():
            QtWidgets.QMessageBox.information(None,'LaptopScreenGuard Setup','Exit the app using its PIN, then retry. No process was force-closed.')
            sys.exit(2)
        if not lock.tryLock(5000):sys.exit(2)
        allowed=True
    pin=ControlPIN(DATA,face=True)
    if pin.exists() and not allowed:
        value,ok=QtWidgets.QInputDialog.getText(None,'LaptopScreenGuard','Enter the app PIN to update or uninstall:',QtWidgets.QLineEdit.EchoMode.Password)
        if not ok or not pin.verify(value):
            if ok:QtWidgets.QMessageBox.warning(None,'LaptopScreenGuard','Incorrect PIN. Nothing was changed.')
            sys.exit(2)
    lock.unlock()
except SystemExit:
    raise
except Exception as error:
    QtWidgets.QMessageBox.warning(None,'LaptopScreenGuard Setup',str(error))
    sys.exit(2)
