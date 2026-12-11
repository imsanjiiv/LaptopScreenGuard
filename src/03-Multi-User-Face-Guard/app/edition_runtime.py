"""Per-user, local-only edition handoff. The running app checks its own PIN."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
from PySide6 import QtCore, QtNetwork, QtWidgets

ROOT = Path(os.environ.get('LOCALAPPDATA', Path.home())) / 'LaptopScreenGuard'
SOCKET = 'LSG-' + hashlib.sha256(str(ROOT).lower().encode()).hexdigest()[:24]


def request_stop():
    """Return True only after the running edition authorizes its normal Exit action."""
    client = QtNetwork.QLocalSocket()
    client.connectToServer(SOCKET)
    if not client.waitForConnected(1500):
        return False
    client.write(b'exit\n')
    client.flush()
    answer = bytearray()
    deadline = time.monotonic() + 120
    while time.monotonic() < deadline:
        if client.bytesAvailable() or client.waitForReadyRead(500):
            answer.extend(bytes(client.readAll()))
            if b'\n' in answer:
                return bytes(answer).strip() == b'OK'
        if client.state() == QtNetwork.QLocalSocket.LocalSocketState.UnconnectedState:
            break
    return False


def legacy_running():
    """Never terminate legacy processes: let their normal PIN Exit control handle it."""
    if os.name != 'nt':
        return False
    script = r'''$paths=@((Join-Path $env:USERPROFILE 'LaptopScreenGuard\LaptopScreenGuard.pyw'),(Join-Path $env:USERPROFILE 'LaptopScreenGuard-Face-Only\LaptopScreenGuard.pyw'))
Get-CimInstance Win32_Process -Filter "Name = 'pythonw.exe' OR Name = 'python.exe'" | ForEach-Object {
 foreach($p in $paths) { if($_.CommandLine -and $_.CommandLine.IndexOf($p,[StringComparison]::OrdinalIgnoreCase) -ge 0) { Write-Output $_.ProcessId; break } }
}'''
    result = subprocess.run(['powershell.exe', '-NoProfile', '-Command', script],
                            capture_output=True, text=True, timeout=30,
                            creationflags=subprocess.CREATE_NO_WINDOW)
    if result.returncode:
        raise RuntimeError('Unable to check running instances. Exit other LaptopScreenGuard instances and retry.')
    return bool(result.stdout.strip())


def activate_startup(base):
    from app_ui import startup_enabled, set_startup
    if startup_enabled():
        set_startup(True)


def run(guard_type, base, data_base=None):
    import sys
    data_base = data_base or base
    ROOT.mkdir(parents=True, exist_ok=True)
    app = QtWidgets.QApplication([])
    from PySide6 import QtGui
    import ctypes
    config = json.loads((base / 'edition.json').read_text())
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('Sanjeev.LaptopScreenGuard.' + config['id'])
    app.setWindowIcon(QtGui.QIcon(str(base / 'LaptopScreenGuard.png')))
    app.setApplicationName('LaptopScreenGuard')
    app.setQuitOnLastWindowClosed(False)
    lock = QtCore.QLockFile(str(ROOT / 'active.lock'))
    lock.setStaleLockTime(0)
    if not lock.tryLock(10000 if '--handoff' in sys.argv else 0):
        active = ROOT / 'active-edition.json'
        try:
            same_edition = json.loads(active.read_text())['id'] == config['id']
        except (OSError, ValueError, KeyError):
            same_edition = False
        if same_edition:
            if '--background' in sys.argv:
                return
            client = QtNetwork.QLocalSocket()
            client.connectToServer(SOCKET)
            if client.waitForConnected(1500):
                client.write(b'show\n'); client.flush(); client.waitForBytesWritten(1000)
            return
        QtWidgets.QMessageBox.information(None, 'Another edition is active',
            'Uninstall the other LaptopScreenGuard edition from Windows Settings > Apps before using this edition.')
        return
    guard = None
    installation_lock = None
    server = None
    try:
        if legacy_running():
            QtWidgets.QMessageBox.information(None, 'Another instance is running',
                'Exit the running LaptopScreenGuard using its tray menu and PIN, then open this edition again.')
            return
        installation_lock = QtCore.QLockFile(str(data_base / 'LaptopScreenGuard.lock'))
        installation_lock.setStaleLockTime(0)
        if not installation_lock.tryLock(0):
            QtWidgets.QMessageBox.information(None, 'LaptopScreenGuard', 'This edition is being updated. Try again when setup completes.')
            return
        (ROOT / 'active-edition.json').write_text(json.dumps({'id': config['id']}))
        guard = guard_type(app)
        server = QtNetwork.QLocalServer(app)
        server.setSocketOptions(QtNetwork.QLocalServer.SocketOption.UserAccessOption)
        QtNetwork.QLocalServer.removeServer(SOCKET)
        clients = []
        def connected():
            peer = server.nextPendingConnection()
            clients.append(peer)
            def ready():
                if not peer.canReadLine():
                    return
                command = bytes(peer.readLine(64)).strip()
                if command == b'show':
                    guard.show_settings()
                    peer.disconnectFromServer()
                    return
                if command != b'exit' or guard.auth_active:
                    peer.write(b'NO\n'); peer.flush(); return
                allowed = not guard.control_pin.exists() or guard.authorize_control('Exit LaptopScreenGuard')
                peer.write(b'OK\n' if allowed else b'NO\n')
                peer.flush()
                peer.waitForBytesWritten(1000)
                peer.disconnectFromServer()
                if allowed:
                    app.quit()
            peer.readyRead.connect(ready)
            peer.disconnected.connect(lambda: clients.remove(peer) if peer in clients else None)
            if peer.bytesAvailable():
                ready()
        server.newConnection.connect(connected)
        if not server.listen(SOCKET):
            import logging
            logging.warning('App control channel unavailable: %s', server.errorString())
            guard.tray.showMessage('LaptopScreenGuard', 'App control channel unavailable. Exit using the tray menu before updating.')
        activate_startup(base)
        if '--background' not in sys.argv or not guard.control_pin.exists():
            QtCore.QTimer.singleShot(350, guard.show_settings)
        app.exec()
    except Exception as error:
        import logging
        logging.exception('Unable to start edition')
        QtWidgets.QMessageBox.warning(None, 'LaptopScreenGuard startup error', str(error))
    finally:
        if guard is not None:
            guard.input_guard.stop()
            guard.detector.stop.set()
            guard.detector.join(timeout=2)
            if getattr(guard, 'owner_thread', None):
                guard.owner_thread.join(timeout=2)
        if server is not None:
            server.close()
        if installation_lock is not None:
            installation_lock.unlock()
        lock.unlock()
