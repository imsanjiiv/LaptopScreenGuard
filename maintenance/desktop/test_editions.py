import os,sys,runpy,tempfile,threading
from pathlib import Path
from unittest.mock import patch
from PySide6 import QtWidgets,QtCore,QtGui
import numpy as np
kind=sys.argv[1];p=Path(sys.argv[2]).resolve();sys.path.insert(0,str(p/'payload/app'));app=QtWidgets.QApplication([]);app.setQuitOnLastWindowClosed(False);app.setWindowIcon(QtGui.QIcon(str(p/'payload/app/LaptopScreenGuard.png')))
class Detector:
 def __init__(self):
  self.stop=threading.Event();self.reconnect_requested=threading.Event();self.latest_frame=None;self.status='Camera connected';self.camera_index=0;self.model_ready=True;self.model_status='';self.last_phone=float('-inf');self.camera_state=(None,None)
 def start(self):pass
class InputGuard:
 def __init__(self):self.pause_requested=False;self.handles=[]
 def stop(self):pass
with tempfile.TemporaryDirectory() as tmp,patch.dict(os.environ,LOCALAPPDATA=tmp):
 m=runpy.run_path(str(p/'payload/app/LaptopScreenGuard.pyw'),run_name='test')
 with patch.dict(m['Guard'].__init__.__globals__,Detector=Detector,InputGuard=InputGuard):
  if kind=='phone':
   with patch.object(m['Guard'],'setup_control_pin'):g=m['Guard'](app);g.timer.stop();app.processEvents()
  else:
   with patch.object(m['Guard'],'start_owner'):g=m['Guard'](app);g.timer.stop()
  g.show_settings();panel=g.settings_panel;app.processEvents();assert len(panel.buttons)==4
  if kind=='personal':
   panel.begin_enrollment();app.processEvents();assert not g.enrollment.isWindow();g.enrollment.reject();app.processEvents();assert g.settings_panel is panel
   g.owner.store.save_change('123456',np.ones((1,128),np.float32),'Sanjeev Kumar');g.owner.enabled=True;g._settings_pin='123456';panel.refresh();assert panel.list.count()==1 and not panel.add.isEnabled()
   try:g.owner.store.save_change('123456',np.ones((1,128),np.float32),'Extra');raise AssertionError('Accepted extra face')
   except ValueError:pass
   key=g.owner.store.load()[0][0][0];panel.begin_enrollment(key,'Sanjeev Kumar');app.processEvents();assert g.enrollment.replace_id==key;g.enrollment.reject();app.processEvents();assert not g.owner.presence.eyes_enabled
  else:
   def cancel():app.activeModalWidget().reject()
   with patch.object(app,'quit') as quit:
    QtCore.QTimer.singleShot(0,cancel);g.setup_control_pin();assert not quit.called and not g.control_pin.exists()
   def save():
    d=app.activeModalWidget();fields=d.findChildren(QtWidgets.QLineEdit);b=next(x for x in d.findChildren(QtWidgets.QPushButton) if x.text()=='Save PIN')
    fields[0].setText('12');fields[1].setText('12');b.click();assert d.isVisible()
    fields[0].setText('123456');fields[1].setText('654321');b.click();assert d.isVisible()
    fields[1].setText('123456');b.click()
   QtCore.QTimer.singleShot(0,save);g.setup_control_pin();assert g.control_pin.verify('123456');panel.refresh();assert panel.pause.isEnabled()
  def retry():
   d=app.activeModalWidget();f=d.findChild(QtWidgets.QLineEdit);b=next(x for x in d.findChildren(QtWidgets.QPushButton) if x.text()=='Continue');f.setText('000000');b.click();assert d.isVisible();f.setText('123456');b.click()
  QtCore.QTimer.singleShot(0,retry);assert g.authorize_control('Verification test')
  with patch.object(g,'authorize_control',return_value=True):panel.camera_choice.setCurrentIndex(1);panel.apply_camera();assert g.camera_preview_active and g.detector.reconnect_requested.is_set();panel.finish_embedded();assert not g.camera_preview_active
  for i in range(4):panel.select_page(i);app.processEvents();assert panel.pages.currentIndex()==i
  panel.resize(900,560);app.processEvents();assert panel.cards.direction()==QtWidgets.QBoxLayout.Direction.TopToBottom
  panel.resize(1220,760);panel.select_page(0);app.processEvents();panel.grab().save(str(p/'output/Overview.png'));panel.close();app.processEvents();assert g.settings_panel is None;g.tray.hide()
print('PASS:',kind,'setup cancel, profile limit/PIN validation, wrong PIN retry, preview/reconnect, 4 pages, responsive layout')
