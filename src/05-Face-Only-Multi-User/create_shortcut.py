"""Create a branded Windows Desktop shortcut using the resolved Desktop folder."""
import os
from pathlib import Path
import subprocess
import sys
from PySide6 import QtCore, QtGui


def create_desktop_shortcut(install_dir):
    base=Path(install_dir).resolve()
    pythonw=base/'venv/Scripts/pythonw.exe'
    app=base/'LaptopScreenGuard.pyw'
    if not pythonw.is_file():raise FileNotFoundError('App Python environment not found.')
    icon=base/'LaptopScreenGuard.ico'
    image=QtGui.QImage(str(base/'LaptopScreenGuard.png'))
    if image.isNull():raise RuntimeError('App logo cannot be loaded.')
    image=image.scaled(64,64,QtCore.Qt.AspectRatioMode.KeepAspectRatio,QtCore.Qt.TransformationMode.SmoothTransformation)
    if not image.save(str(icon),'ICO'):raise RuntimeError('App shortcut icon could not be created.')
    script='''$ErrorActionPreference='Stop'
$desktop=[Environment]::GetFolderPath('Desktop')
if (-not $desktop) { throw 'Desktop folder is unavailable.' }
$w=New-Object -ComObject WScript.Shell
$s=$w.CreateShortcut((Join-Path $desktop 'LaptopScreenGuard.lnk'))
$s.TargetPath=$env:LSG_LINK_PY
$s.Arguments='"'+$env:LSG_LINK_APP+'"'
$s.WorkingDirectory=$env:LSG_LINK_DIR
$s.IconLocation=$env:LSG_LINK_ICON+',0'
$s.Description='Start LaptopScreenGuard'
$s.Save()
'''
    env=os.environ.copy()
    env.update(LSG_LINK_PY=str(pythonw),LSG_LINK_APP=str(app),LSG_LINK_DIR=str(base),LSG_LINK_ICON=str(icon))
    subprocess.run(['powershell.exe','-NoProfile','-Command',script],env=env,check=True)


if __name__=='__main__':
    try:
        create_desktop_shortcut(sys.argv[1])
        print('LaptopScreenGuard Desktop shortcut created.')
    except Exception as error:
        print('Desktop shortcut could not be created:',error)
        sys.exit(1)
