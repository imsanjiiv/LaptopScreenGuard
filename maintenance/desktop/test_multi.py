import os,sys,tempfile,runpy,threading,zipfile
from pathlib import Path
from unittest.mock import patch
import numpy as np
from PySide6 import QtCore,QtWidgets
root=Path(sys.argv[1]).resolve();sys.path.insert(0,str(root/'payload/app'))
app=QtWidgets.QApplication([]);app.setQuitOnLastWindowClosed(False)
class Detector:
 def __init__(self):self.stop=threading.Event();self.latest_frame=None;self.status='Camera connected';self.reconnect_requested=threading.Event();self.camera_index=0
 def start(self):pass
class InputGuard:
 def __init__(self):self.pause_requested=False;self.handles=[]
 def stop(self):pass
with tempfile.TemporaryDirectory() as tmp,patch.dict(os.environ,LOCALAPPDATA=tmp):
 m=runpy.run_path(str(root/'payload/app/LaptopScreenGuard.pyw'),run_name='check')
 with patch.dict(m['Guard'].__init__.__globals__,Detector=Detector,InputGuard=InputGuard),patch.object(m['Guard'],'start_owner'):
  g=m['Guard'](app);g.timer.stop();g.show_settings();app.processEvents();p=g.settings_panel
  assert len(p.buttons)==4 and p.pages.count()==4
  assert 'Setup incomplete' in p.state.text() and not p.pause.isEnabled()
  with patch.object(app,'quit') as quit:
   for i in range(2):
    p.begin_enrollment();app.processEvents();d=g.enrollment
    assert d is not None and not d.isWindow() and p.embedded_scroll is not None
    d.reject();app.processEvents();assert not quit.called and g.enrollment is None and p.embedded_scroll is None
  g.owner.store.save_change('123456',np.ones((1,128),np.float32),'Sanjeev Kumar');g.owner.enabled=True;g._settings_pin='123456';p.snapshot=None;p.refresh()
  assert p.list.count()==1 and p.faces_list.count()==1 and p.manage.isEnabled()
  p.select_page(1);assert g.face_management_active
  p.select_page(0);assert not g.face_management_active
  key=g.owner.store.load()[0][0][0]
  p.begin_enrollment(key,'Sanjeev Kumar');app.processEvents();assert g.enrollment.replace_id==key;g.enrollment.reject();app.processEvents()
  for i in range(3):g.owner.store.save_change('123456',np.ones((1,128),np.float32),'Person '+str(i))
  p.snapshot=None;p.refresh();assert p.list.count()==4 and p.faces_list.count()==4 and not p.add.isEnabled()
  # Removal uses one verified PIN callback and synchronizes both profile lists.
  def authorize(action,on_verified=None):
   if on_verified:on_verified('123456')
   return True
  with patch.object(g,'authorize_control',side_effect=authorize),patch.object(QtWidgets.QMessageBox,'question',return_value=QtWidgets.QMessageBox.StandardButton.Yes):p.remove_face(key,'Sanjeev Kumar')
  assert p.list.count()==3 and p.faces_list.count()==3 and p.add.isEnabled()
  with patch.object(g,'authorize_control',return_value=True):
   p.camera_choice.setCurrentIndex(2);p.apply_camera();assert g.detector.camera_index==2 and g.detector.reconnect_requested.is_set() and g.camera_preview_active
   p.finish_embedded();assert not g.camera_preview_active and p.pages.currentIndex()==2
  from desktop_helpers import save_camera,load_camera,export_report
  assert load_camera(g.install_base)==2
  (g.install_base/'control-pin.json').write_text('secret');(g.install_base/'LaptopScreenGuard.log').write_text('test log')
  export_report(g.install_base,Path(tmp)/'report.zip','Camera connected')
  with zipfile.ZipFile(Path(tmp)/'report.zip') as z:assert 'LaptopScreenGuard.log' in z.namelist() and not any(n.endswith('.npz') or 'pin' in n for n in z.namelist())
  p.resize(900,560);app.processEvents();assert p.cards.direction()==QtWidgets.QBoxLayout.Direction.TopToBottom
  assert p.windowFlags() & QtCore.Qt.WindowType.WindowMinimizeButtonHint
  assert p.windowFlags() & QtCore.Qt.WindowType.WindowMaximizeButtonHint
  p.resize(1220,760);app.processEvents()
  for i in range(4):p.select_page(i);app.processEvents();p.grab().save(str(root/'output'/('Page-'+str(i)+'.png')))
  p.select_page(0);p.close();app.processEvents();assert g.settings_panel is None;g.tray.hide()
print('PASS: 4 sidebar pages; embedded add/replace/cancel; no premature exit; live face lists; remove callback; max limit; responsive cards; camera persistence/preview/reconnect; diagnostic excludes profiles/PIN.')
