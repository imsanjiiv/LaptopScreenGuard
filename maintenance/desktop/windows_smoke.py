"""Exercise the installed dashboard with a stub camera and input hooks."""
import os,sys,runpy,threading
from pathlib import Path
from unittest.mock import patch
from PySide6 import QtWidgets,QtCore,QtGui
root=Path(sys.argv[1]).resolve();sys.path.insert(0,str(root/'app'))
app=QtWidgets.QApplication([]);app.setQuitOnLastWindowClosed(False);app.setWindowIcon(QtGui.QIcon(str(root/'app/LaptopScreenGuard.png')))
class Detector:
 def __init__(self):self.stop=threading.Event();self.reconnect_requested=threading.Event();self.latest_frame=None;self.status='Camera connected';self.camera_index=0;self.model_ready=True;self.model_status='';self.last_phone=float('-inf');self.camera_state=(None,None)
 def start(self):pass
class InputGuard:
 def __init__(self):self.pause_requested=False;self.handles=[]
 def stop(self):pass
m=runpy.run_path(str(root/'app/LaptopScreenGuard.pyw'),run_name='smoke')
with patch.dict(m['Guard'].__init__.__globals__,Detector=Detector,InputGuard=InputGuard),patch.object(m['Guard'],'start_owner',create=True),patch.object(m['Guard'],'setup_control_pin'):
 g=m['Guard'](app);g.timer.stop();g.show_settings();app.processEvents();p=g.settings_panel
 assert p is not None and len(p.buttons)==4
 assert p.windowFlags() & QtCore.Qt.WindowType.WindowMinimizeButtonHint
 assert p.windowFlags() & QtCore.Qt.WindowType.WindowMaximizeButtonHint
 for i in range(4):p.select_page(i);app.processEvents();assert p.pages.currentIndex()==i
 p.resize(900,560);app.processEvents();assert p.cards.direction()==QtWidgets.QBoxLayout.Direction.TopToBottom
 p.close();app.processEvents();assert g.settings_panel is None;g.tray.hide()
print('PASS: Installed Windows Qt dashboard: 4 pages, native min/max, responsive layout, close cleanup. Webcam and input hooks stubbed.')
