"""Fresh installation of the embedded Face Only app for one Windows account."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import urllib.request

SOURCE=Path(__file__).resolve().parent
TARGET=Path(os.environ['USERPROFILE'])/'LaptopScreenGuard-Face-Only'
FILES=('LaptopScreenGuard.pyw','control_security.py','face_store.py','LaptopScreenGuard.png','Uninstall-LaptopScreenGuard.cmd','privacy_overlay.py','create_shortcut.py')
MODELS=('face_detection_yunet_2023mar.onnx','face_recognition_sface_2021dec.onnx')
URLS=(
 'https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx',
 'https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_recognition_sface/face_recognition_sface_2021dec.onnx')

def main():
    if (TARGET/"LaptopScreenGuard.pyw").exists():
        raise RuntimeError("LaptopScreenGuard is already installed. Open it from your Desktop shortcut or tray.")
    TARGET.mkdir(parents=True,exist_ok=True)
    python=TARGET/'venv/Scripts/python.exe'
    if '--ready' not in sys.argv:
        if not python.exists():
            print('Creating the app Python environment...',flush=True)
            subprocess.run([sys.executable,'-m','venv',str(TARGET/'venv')],check=True)
        subprocess.run([str(python),str(SOURCE/'setup_app.py'),'--ready'],check=True)
        return
    lock=None
    try:
        print('Checking app dependencies (internet needed on first setup)...',flush=True)
        subprocess.run([str(python),'-m','pip','install','--disable-pip-version-check',
                        'numpy==2.2.6','opencv-python==4.11.0.86','PySide6==6.8.3'],check=True)
        import cv2
        from PySide6 import QtWidgets
        for name,url in zip(MODELS,URLS):
            destination=TARGET/name
            if destination.exists() and destination.stat().st_size>100_000:
                continue
            print('Downloading '+name+'...',flush=True)
            temporary=destination.with_suffix('.download')
            try:
                request=urllib.request.Request(url,headers={'User-Agent':'LaptopScreenGuard-Setup/1.0'})
                with urllib.request.urlopen(request,timeout=120) as response, temporary.open('wb') as output:
                    shutil.copyfileobj(response,output)
                os.replace(temporary,destination)
            finally:
                temporary.unlink(missing_ok=True)
        cv2.FaceDetectorYN.create(str(TARGET/MODELS[0]),'',(320,240))
        cv2.FaceRecognizerSF.create(str(TARGET/MODELS[1]),'')
        for name in FILES[:3]:compile((SOURCE/name).read_text(encoding='utf-8-sig'),name,'exec')
        from PySide6.QtCore import QLockFile
        lock=QLockFile(str(TARGET/'LaptopScreenGuard.lock'))
        if not lock.tryLock(0):
            raise RuntimeError('App is running. Setup cannot continue.')
        if (TARGET/'LaptopScreenGuard.pyw').exists():
            raise RuntimeError('Another installation has completed. Open your Desktop shortcut.')
        installed=[]
        try:
            for name in FILES:
                temp=TARGET/(name+'.setup.tmp');shutil.copy2(SOURCE/name,temp)
                os.replace(temp,TARGET/name);installed.append(name)
        except Exception:
            for name in installed:(TARGET/name).unlink(missing_ok=True)
            raise
        startup=Path(os.environ['APPDATA'])/'Microsoft/Windows/Start Menu/Programs/Startup'
        startup.mkdir(parents=True,exist_ok=True)
        (startup/'LaptopScreenGuard-Face-Only.cmd').write_text(
            '@start "" "'+str(TARGET/'venv/Scripts/pythonw.exe')+'" "'+str(TARGET/'LaptopScreenGuard.pyw')+'"\n')
        from create_shortcut import create_desktop_shortcut
        try:
            create_desktop_shortcut(TARGET)
        except Exception as error:
            print('Desktop shortcut could not be created:',error)
    finally:
        if lock is not None:lock.unlock()
    subprocess.Popen([str(TARGET/'venv/Scripts/pythonw.exe'),str(TARGET/'LaptopScreenGuard.pyw')],cwd=TARGET)
    print('\nSetup complete. Look for the tray icon or enrollment window.',flush=True)
    print('Enter your full name, set a PIN and enroll your first face. Optional people: tray > Manage Authorised Faces.',flush=True)

if __name__=='__main__':
    try:main()
    except Exception as error:
        print('\nSETUP FAILED: '+str(error),flush=True)
        sys.exit(1)
