"""Regression checks for blink timing, opt-in persistence and the real tray action."""
import json
import os
from pathlib import Path
import runpy
import sys
import tempfile
from types import SimpleNamespace
from unittest.mock import patch

folder = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(folder / 'app'))
from monitoring import FacePresence, load_eyes_enabled, save_eyes_enabled, SETTINGS_FILE

p = FacePresence()
p.observe(10, True, False, True)
assert not p.away(11.9) and p.away(12.01)  # OFF uses face presence, regardless of eyes.
p.observe(20, False, True, False)
assert p.away(20)  # Unregistered eyes cannot refresh the OFF-mode face match.
p = FacePresence(True)
p.observe(10, True, True, False)
p.observe(10.7, True, False, True)
assert not p.away(10.9)  # Former 0.8-second-since-last-open bug.
p.observe(10.95, True, True, False)
assert not p.away(10.96) and p.closed_since is None
for n in range(10):
 t=11+n*.5
 p.observe(t,True,False,True)
 assert not p.away(t+.2)
 p.observe(t+.25,True,True,False)
 assert p.closed_since is None
p.observe(20,True,False,True)
assert not p.away(21.49) and p.away(21.51)
p.observe(21.6,True,True,True)
assert not p.away(21.6) and p.closed_since is None  # Multi-user open face takes priority.
p.observe(22,False,False,False)
assert not p.away(23.5) and p.away(23.61)
p.observe(24,True,False,True)
p.observe(24.5,True,False,False)
assert p.closed_since is None  # Ambiguous eyes cannot accumulate closure.
p.set_eyes_enabled(False)
p.observe(30,True,False,False)
assert not p.away(31.9) and p.away(32.1)

with tempfile.TemporaryDirectory() as temp:
 base=Path(temp)
 assert not load_eyes_enabled(base)
 for bad in ('{', '[]', '{"eyes_enabled":"true"}', '{"eyes_enabled":1}'):
  (base/SETTINGS_FILE).write_text(bad)
  assert not load_eyes_enabled(base)
 save_eyes_enabled(base,True)
 assert load_eyes_enabled(base)
 before=(base/SETTINGS_FILE).read_bytes()
 with patch('monitoring.os.replace',side_effect=OSError('disk error')):
  try:save_eyes_enabled(base,False);raise AssertionError('write failure expected')
  except OSError:pass
 assert (base/SETTINGS_FILE).read_bytes()==before
 assert not list(base.glob('.monitoring-*.tmp'))
 save_eyes_enabled(base,False)
 assert not load_eyes_enabled(base)

from PySide6 import QtWidgets
app=QtWidgets.QApplication([])
app.setQuitOnLastWindowClosed(False)
m=runpy.run_path(str(folder/'app/LaptopScreenGuard.pyw'),run_name='eyes_trial_test')
class Detector:
 def __init__(self):
  import threading
  self.stop=threading.Event()
  self.latest_frame=None
  self.status='Test'
 def start(self):pass
class InputGuard:
 def __init__(self):
  self.pause_requested=False
  self.handles=[]
 def stop(self):pass
with tempfile.TemporaryDirectory() as temp:
 base=Path(temp)
 m.update(BASE=base,Detector=Detector,InputGuard=InputGuard)
 # Functions share runpy's returned global dictionary only through __globals__.
 globals_=m['Guard'].__init__.__globals__
 with patch.dict(globals_,BASE=base,Detector=Detector,InputGuard=InputGuard), patch.object(m['Guard'],'init_controls'), patch.object(m['Guard'],'start_owner'):
  guard=m['Guard'](app)
  guard.timer.stop()
  # Suppress deferred first-run enrollment during this isolated menu test.
  guard.owner.enabled=True
  guard.tray.showMessage=lambda *args:None
  assert not guard.eyes_action.isChecked() and not guard.owner.presence.eyes_enabled
  with patch.object(guard,'authorize_control',return_value=False):
   guard.eyes_action.trigger()
   assert not guard.eyes_action.isChecked() and not load_eyes_enabled(base)
  with patch.object(guard,'authorize_control',return_value=True) as auth:
   guard.eyes_action.trigger()
   assert auth.call_count==1 and guard.eyes_action.isChecked()
   assert guard.owner.presence.eyes_enabled and load_eyes_enabled(base)
   assert m['OwnerFace'](guard.detector).presence.eyes_enabled  # Real restart load.
   with patch.dict(globals_,save_eyes_enabled=lambda *args: (_ for _ in ()).throw(OSError('disk full'))), patch.object(QtWidgets.QMessageBox,'warning'):
    guard.eyes_action.trigger()
   assert guard.eyes_action.isChecked() and guard.owner.presence.eyes_enabled
   guard.eyes_action.trigger()
   assert not guard.owner.presence.eyes_enabled and not load_eyes_enabled(base)
  guard.management=object();guard._management_pin='verified-session'
  with patch.object(guard,'authorize_control') as auth:
   guard.eyes_action.trigger()
   assert auth.call_count==0 and guard.owner.presence.eyes_enabled
  guard.tray.hide();guard.menu.deleteLater()
# Exercise the actual recognition loop: a matched face with closed eyes must
# refresh presence only in face-only mode, independent of eye landmark success.
import numpy as np
class OneFrame:
 def __init__(self):self.calls=0
 def wait(self, delay):self.calls+=1;return self.calls>1
fake_cv=SimpleNamespace(
 setNumThreads=lambda n:None, INTER_AREA=1, FaceRecognizerSF_FR_COSINE=0,
 resize=lambda frame,*args,**kwargs:frame,
 FaceDetectorYN=SimpleNamespace(create=lambda *args:SimpleNamespace(detect=lambda frame:(None,np.array([[0,0,320,240]])))),
 FaceRecognizerSF=SimpleNamespace(create=lambda *args:SimpleNamespace(feature=lambda crop:np.ones((1,128)),alignCrop=lambda frame,face:frame)))
for enabled in (False,True):
 with tempfile.TemporaryDirectory() as temp:
  base=Path(temp);save_eyes_enabled(base,enabled)
  detector=SimpleNamespace(stop=OneFrame(),latest_frame=(100.,np.zeros((240,320,3))))
  with patch.dict(globals_,BASE=base,authorized_present=lambda *args:True), patch.dict(sys.modules,cv2=fake_cv,attention=SimpleNamespace(Attention=lambda:SimpleNamespace(inspect=lambda frame:[((.5,.5),'center',False)]))):
   owner=m['OwnerFace'](detector)
   owner.store.load=lambda:([],None,None)
   owner.run()
   assert owner.error is None
   assert owner.presence.away(100.5)==False
   assert owner.presence.away(101.6)==enabled
   if not enabled:assert owner.last_seen==100.

print('PASS '+folder.name+': default OFF, face-only matching, repeated blinks, continuous closure, multi-user priority, missing face, persistence/restart, corrupt settings, atomic write failure, real tray action, PIN cancel/approval/session reuse.')
