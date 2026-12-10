"""Windows per-user install/start, update and uninstall. No administrator required."""
import ast
import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import urllib.request

SOURCE = Path(__file__).resolve().parent
CONFIG = json.loads((SOURCE / 'edition.json').read_text(encoding='utf-8'))
ROOT = Path(os.environ.get('LOCALAPPDATA', Path.home())) / 'LaptopScreenGuard'
TARGET = ROOT / CONFIG['id']
DATA_FILES = ('owner-face.npz', 'control-pin.json', 'monitoring-settings.json')
FACE_MODELS = {
    'face_detection_yunet_2023mar.onnx': 'https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx',
    'face_recognition_sface_2021dec.onnx': 'https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_recognition_sface/face_recognition_sface_2021dec.onnx',
}


def validate_payload():
    manifest = json.loads((SOURCE / 'manifest.json').read_text())
    for name, expected in manifest.items():
        if Path(name).name != name:
            raise RuntimeError('Invalid package path.')
        path = SOURCE / name
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise RuntimeError('Damaged or incomplete package: ' + name + '. Extract the complete ZIP again.')
        if path.suffix in ('.py', '.pyw'):
            ast.parse(path.read_text(encoding='utf-8-sig'))
    return manifest


def app_python():
    return TARGET / 'venv/Scripts/python.exe'


def launch():
    subprocess.Popen([str(TARGET / 'venv/Scripts/pythonw.exe'), str(TARGET / 'LaptopScreenGuard.pyw')], cwd=TARGET)


def migrate_legacy():
    """Copy compatible saved settings only; never overwrite existing local data."""
    legacy = Path(os.environ['USERPROFILE']) / ('LaptopScreenGuard' if CONFIG['kind'] == 'phone' else 'LaptopScreenGuard-Face-Only')
    source = legacy / 'LaptopScreenGuard.pyw'
    if not source.exists():
        return None
    tree = ast.parse(source.read_text(encoding='utf-8-sig'))
    classes = {n.name for n in tree.body if isinstance(n, ast.ClassDef)}
    if CONFIG['kind'] == 'phone':
        modes = [n.value.value for n in tree.body if isinstance(n, ast.Assign)
                 and any(isinstance(t, ast.Name) and t.id == 'PROTECTION_MODE' for t in n.targets)
                 and isinstance(n.value, ast.Constant)]
        if modes != [3]:
            return None
    elif 'OwnerFace' not in classes or ('FaceManager' in classes) != (CONFIG['kind'] == 'multi'):
        return None
    if CONFIG['kind'] != 'phone' and (legacy / 'owner-face.npz').exists():
        import numpy as np
        with np.load(legacy / 'owner-face.npz', allow_pickle=False) as data:
            count = len(data['features']) if 'features' in data else 1
            if count > CONFIG['max_faces']:
                raise RuntimeError('Old profile count exceeds this edition limit. Use Multi-User Face Guard; old data was not changed.')
    for name in DATA_FILES:
        if (legacy / name).exists() and not (TARGET / name).exists():
            shutil.copy2(legacy / name, TARGET / name)
    print('Compatible saved settings copied; source data is unchanged.')
    return legacy


def download_model(name, url):
    path = TARGET / name
    if path.exists() and path.stat().st_size > 100000:
        return
    temp = path.with_suffix('.download')
    try:
        print('Downloading model: ' + name, flush=True)
        with urllib.request.urlopen(url, timeout=120) as response, temp.open('wb') as out:
            shutil.copyfileobj(response, out)
        if temp.stat().st_size < 100000:
            raise RuntimeError('Incomplete model download: ' + name)
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def dependencies():
    python = str(app_python())
    if CONFIG['kind'] == 'phone':
        subprocess.run([python, '-m', 'pip', 'install', 'torch==2.6.0', 'torchvision==0.21.0',
                        '--index-url', 'https://download.pytorch.org/whl/cpu'], check=True)
        packages = ['ultralytics==8.3.161', 'PySide6==6.8.3', 'numpy==1.26.4', 'opencv-python==4.11.0.86']
    else:
        packages = ['mediapipe==0.10.21', 'numpy==1.26.4', 'opencv-contrib-python==4.11.0.86', 'PySide6==6.8.3']
    subprocess.run([python, '-m', 'pip', 'install', '--disable-pip-version-check', *packages], check=True)
    subprocess.run([python, '-m', 'pip', 'check'], check=True)
    if CONFIG['kind'] != 'phone':
        for name, url in FACE_MODELS.items():
            download_model(name, url)
        probe = '''import cv2, mediapipe as mp
from PySide6 import QtWidgets
cv2.FaceDetectorYN.create('face_detection_yunet_2023mar.onnx','',(320,240))
cv2.FaceRecognizerSF.create('face_recognition_sface_2021dec.onnx','')
mesh=mp.solutions.face_mesh.FaceMesh(max_num_faces=1,refine_landmarks=True)
mesh.close()
'''
    else:
        # Ultralytics retrieves its official weight into the per-edition folder.
        probe = "from ultralytics import YOLO; from PySide6 import QtWidgets; YOLO('yolo11n.pt')"
    subprocess.run([python, '-c', probe], cwd=TARGET, check=True)


def install_files(manifest):
    """Stage the complete payload and restore previous files if replacement fails."""
    backup = TARGET / 'update-backups' / datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    backup.mkdir(parents=True)
    names = list(manifest) + ['manifest.json']
    present = {name: (TARGET / name).exists() for name in names}
    for name in names + list(DATA_FILES):
        if (TARGET / name).is_file():
            shutil.copy2(TARGET / name, backup / name)
    staged = TARGET / '.staging'
    staged.mkdir(exist_ok=True)
    changed = []
    try:
        for name in names:
            shutil.copy2(SOURCE / name, staged / name)
        for name in names:
            os.replace(staged / name, TARGET / name)
            changed.append(name)
    except Exception:
        for name in changed:
            if present[name]:
                shutil.copy2(backup / name, TARGET / name)
            else:
                (TARGET / name).unlink(missing_ok=True)
        raise
    finally:
        shutil.rmtree(staged, ignore_errors=True)
    print('Application/data backup: ' + str(backup))


def shortcuts(remove=False):
    env = os.environ.copy()
    env.update(LSG_TARGET=str(TARGET), LSG_LINK='LaptopScreenGuard - ' + CONFIG['name'] + '.lnk',
               LSG_REMOVE='1' if remove else '0')
    script = r'''$ErrorActionPreference='Stop'
$desktop=[Environment]::GetFolderPath('Desktop')
$path=Join-Path $desktop $env:LSG_LINK
if($env:LSG_REMOVE -eq '1') { if(Test-Path -LiteralPath $path) { Remove-Item -LiteralPath $path }; exit }
$w=New-Object -ComObject WScript.Shell
$s=$w.CreateShortcut($path)
$s.TargetPath=Join-Path $env:LSG_TARGET 'venv\Scripts\pythonw.exe'
$s.Arguments='"'+(Join-Path $env:LSG_TARGET 'LaptopScreenGuard.pyw')+'"'
$s.WorkingDirectory=$env:LSG_TARGET
$s.IconLocation=(Join-Path $env:LSG_TARGET 'LaptopScreenGuard.ico')+',0'
$s.Save()'''
    if not remove:
        from PySide6 import QtGui
        image = QtGui.QImage(str(TARGET / 'LaptopScreenGuard.png'))
        if image.isNull() or not image.save(str(TARGET / 'LaptopScreenGuard.ico'), 'ICO'):
            raise RuntimeError('Unable to prepare the app shortcut icon.')
    subprocess.run(['powershell.exe', '-NoProfile', '-Command', script], env=env, check=True)


def stop_installed():
    from PySide6 import QtCore
    from edition_runtime import request_stop, legacy_running
    if legacy_running():
        raise RuntimeError('Another LaptopScreenGuard instance is running. Exit it using its tray PIN, then retry.')
    lock = QtCore.QLockFile(str(TARGET / 'LaptopScreenGuard.lock'))
    lock.setStaleLockTime(0)
    if not lock.tryLock(0):
        print('Enter the running edition PIN in its Exit prompt...', flush=True)
        if not request_stop() or not lock.tryLock(5000):
            raise RuntimeError('App is still active or PIN was canceled. No application files changed.')
    return lock


def uninstall():
    if not (TARGET / 'edition.json').exists():
        print('This edition is not installed. Other installations are not removed by this package.')
        return
    from PySide6 import QtCore
    app = QtCore.QCoreApplication.instance() or QtCore.QCoreApplication([])
    lock = stop_installed()
    try:
        # Verify stored PIN even if the application has already been stopped.
        from control_security import ControlPIN
        security = ControlPIN(TARGET, CONFIG['kind'] != 'phone')
        if security.exists():
            from getpass import getpass
            pin = getpass('Enter this edition app PIN to uninstall: ')
            if not security.verify(pin):
                raise RuntimeError('Incorrect PIN. Nothing removed.')
        if input('Remove ' + CONFIG['name'] + '? Type YES: ').strip() != 'YES':
            print('Canceled.'); return
        purge = input('Delete saved faces, PIN and settings too? Type DELETE; press Enter to keep: ').strip() == 'DELETE'
        saved = ROOT / 'saved-data' / CONFIG['id']
        if not purge:
            saved.mkdir(parents=True, exist_ok=True)
            for name in DATA_FILES:
                if (TARGET / name).exists():
                    shutil.copy2(TARGET / name, saved / name)
            print('Saved data kept for a future reinstall: ' + str(saved))
        elif saved.exists():
            shutil.rmtree(saved)
        shortcuts(remove=True)
        startup = Path(os.environ['APPDATA']) / 'Microsoft/Windows/Start Menu/Programs/Startup/LaptopScreenGuard-Selected.cmd'
        if startup.exists() and str(TARGET).casefold() in startup.read_text().casefold():
            startup.unlink()
    finally:
        lock.unlock()
    # The helper is executed from the extracted package, not the installed environment.
    # Windows holds loaded Python/Qt DLLs until this helper exits; delete afterward.
    env = os.environ.copy()
    env.update(LSG_REMOVE_TARGET=str(TARGET), LSG_REMOVE_PID=str(os.getpid()),
               LSG_REMOVE_LOG=str(ROOT / (CONFIG['id'] + '-uninstall.log')))
    cleanup = r'''$ErrorActionPreference='Stop'
try {
 Wait-Process -Id ([int]$env:LSG_REMOVE_PID) -ErrorAction SilentlyContinue
 Remove-Item -LiteralPath $env:LSG_REMOVE_TARGET -Recurse -Force
 'Selected edition removed.' | Set-Content -LiteralPath $env:LSG_REMOVE_LOG
} catch { $_.Exception.Message | Set-Content -LiteralPath $env:LSG_REMOVE_LOG; exit 1 }
'''
    subprocess.Popen(['powershell.exe', '-NoProfile', '-Command', cleanup], env=env,
                     creationflags=subprocess.CREATE_NO_WINDOW)
    print('Removal scheduled after this helper closes. Other editions/shared Python are unchanged.')
    print('Removal result: ' + str(ROOT / (CONFIG['id'] + '-uninstall.log')))


def main():
    action = sys.argv[1] if len(sys.argv) > 1 else 'install'
    if action not in ('install', 'update', 'uninstall'):
        raise RuntimeError('Unknown setup action.')
    manifest = validate_payload()
    existing = (TARGET / 'edition.json').exists()
    if action == 'update' and not existing:
        raise RuntimeError('This edition is not installed yet. Run Install.cmd first.')
    if action == 'uninstall':
        if not existing:
            print('This edition is not installed.'); return
        # Run helper with a base Python so removing venv does not remove this process executable.
        import site
        site.addsitedir(str(TARGET / 'venv/Lib/site-packages'))
        uninstall(); return
    if existing and action == 'install':
        ready = (TARGET / 'LaptopScreenGuard.pyw').is_file() and (TARGET / 'venv/Scripts/pythonw.exe').is_file()
        if ready:
            print('Already installed. Starting ' + CONFIG['name'] + '...')
            launch(); return
        print('Installation is incomplete. Repairing from this package...')
        action = 'update'
    TARGET.mkdir(parents=True, exist_ok=True)
    python = app_python()
    if '--ready' not in sys.argv:
        if not python.exists():
            subprocess.run([sys.executable, '-m', 'venv', str(TARGET / 'venv')], check=True)
        available = subprocess.run([str(python), '-c', 'import PySide6'], capture_output=True).returncode == 0
        if not available:
            subprocess.run([str(python), '-m', 'pip', 'install', 'PySide6==6.8.3'], check=True)
        subprocess.run([str(python), str(SOURCE / 'setup.py'), action, '--ready'], check=True)
        return
    from PySide6 import QtCore
    app = QtCore.QCoreApplication.instance() or QtCore.QCoreApplication([])
    lock = stop_installed()
    try:
        dependencies()
        if not existing:
            saved = ROOT / 'saved-data' / CONFIG['id']
            for name in DATA_FILES:
                if (saved / name).exists() and not (TARGET / name).exists():
                    shutil.copy2(saved / name, TARGET / name)
            if not any((TARGET / n).exists() for n in DATA_FILES):
                migrated = migrate_legacy()
            else:
                migrated = None
        else:
            migrated = None
        install_files(manifest)
        shortcuts()
        if migrated:
            # Disable only matching legacy sign-in entries; keep their originals for rollback.
            startup = Path(os.environ['APPDATA']) / 'Microsoft/Windows/Start Menu/Programs/Startup'
            for entry in startup.glob('LaptopScreenGuard*.cmd'):
                text = entry.read_text(errors='replace')
                expanded = os.path.expandvars(text).casefold()
                if str(migrated / 'LaptopScreenGuard.pyw').casefold() in expanded:
                    archive = TARGET / 'legacy-startup-backup'
                    archive.mkdir(exist_ok=True)
                    shutil.copy2(entry, archive / entry.name)
                    entry.unlink()
    finally:
        lock.unlock()
    launch()
    print('Ready. Look for the app tray icon or face enrollment window.')


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        print('\nERROR: ' + str(error), flush=True)
        sys.exit(1)
