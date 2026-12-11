"""Windowed entry point; surface startup errors instead of silently exiting."""
import ctypes
import os
from pathlib import Path
import runpy
import traceback

DATA = Path(os.environ.get('LOCALAPPDATA', Path.home())) / 'LaptopScreenGuard' / 'MultiUserFaceGuard'
DATA.mkdir(parents=True, exist_ok=True)
try:
    runpy.run_path(str(Path(__file__).with_name('LaptopScreenGuard.pyw')), run_name='__main__')
except Exception:
    (DATA / 'startup-error.log').write_text(traceback.format_exc(), encoding='utf-8')
    ctypes.windll.user32.MessageBoxW(None, 'LaptopScreenGuard could not start.\n\nDetails: '+str(DATA/'startup-error.log'), 'LaptopScreenGuard - Startup error', 0x10)
    raise
