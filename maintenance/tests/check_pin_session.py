"""Verify real PIN checks and prompt counts through face-management UI actions."""
import os,runpy,sys,tempfile,time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import numpy as np
from PySide6 import QtWidgets
folder=Path(sys.argv[1]).resolve();sys.path.insert(0,str(folder/'app'))
from face_store import FaceStore,MAX_FACES
from control_security import ControlPIN
m=runpy.run_path(str(folder/'app/LaptopScreenGuard.pyw'),run_name='session_test')
app=QtWidgets.QApplication([]);app.setQuitOnLastWindowClosed(False)
with tempfile.TemporaryDirectory() as tmp:
 store=FaceStore(Path(tmp)/'owner-face.npz')
 store.save_change('123456',np.ones((1,128),dtype=np.float32),'Sanjeev')
 if MAX_FACES>1:store.save_change('123456',np.ones((1,128),dtype=np.float32),'Other person')
 guard=object.__new__(m['Guard']);guard.app=app;guard.management=None;guard.enrollment=None;guard._management_pin=None
 guard.owner=SimpleNamespace(enabled=True,store=store,preview=None,error=None,message=None,request=None,last_seen=0)
 guard.control_pin=ControlPIN(Path(tmp),face=True)
 guard.auth_active=False;guard.auth_failures=0;guard.auth_retry_after=0
 guard.input_guard=SimpleNamespace(stop=lambda:None)
 guard.tray=SimpleNamespace(showMessage=lambda *args:None)
 guard.rebuild_overlays=lambda:None;guard.start_owner=lambda:None
 prompts=[];answer=['123456']
 def enter_pin(title,text):prompts.append(title);return answer[0]
 guard.pin_dialog=enter_pin
 guard.manage_faces();app.processEvents()
 assert len(prompts)==1 and guard.management.isVisible() and guard._management_pin=='123456'
 manager=guard.management
 # Re-selecting Manage from tray in the same session must not reauthenticate.
 guard.manage_faces();assert len(prompts)==1
 if MAX_FACES>1:
  manager.add.click();app.processEvents()
  assert len(prompts)==1 and guard.enrollment.pin.isHidden()
  assert guard.enrollment.pin.text()=='123456'
  guard.enrollment.person_name.setText('New face')
  guard.enrollment.feature=np.ones((1,128),dtype=np.float32)
  guard.enrollment.frame_time=time.monotonic()
  guard.enrollment.submit()
  assert guard.owner.request[0]=='123456' and guard.owner.request[2]=='New face'
  guard.enrollment.pending=False;guard.owner.request=None
  guard.enrollment.reject();app.processEvents()
 manager.replace.click();app.processEvents()
 assert len(prompts)==1 and guard.enrollment.pin.isHidden()
 guard.enrollment.reject();app.processEvents()
 if MAX_FACES>1:
  with patch.object(QtWidgets.QMessageBox,'question',return_value=QtWidgets.QMessageBox.StandardButton.Yes):
   original=store.path.read_bytes();answer[0]='000000';manager.remove.click()
   assert len(prompts)==2 and store.path.read_bytes()==original
   answer[0]=None;manager.remove.click()
   assert len(prompts)==3 and store.path.read_bytes()==original
   answer[0]='123456';manager.remove.click();app.processEvents()
   assert len(prompts)==4 and len(store.load()[0])==1 and not manager.remove.isEnabled()
 else:assert not manager.remove.isEnabled()
 count=len(prompts)
 manager.accept();app.processEvents()
 assert guard.management is None and guard._management_pin is None
 guard.manage_faces();app.processEvents()
 assert len(prompts)==count+1 and guard.management.isVisible()
 guard.management.accept();app.processEvents()
 # Direct enrollment also verifies once, with no duplicate PIN field.
 count=len(prompts);guard.enroll_face();app.processEvents()
 assert len(prompts)==count+1 and guard.enrollment.pin.isHidden()
 guard.enrollment.reject();app.processEvents()
 answer[0]='000000';guard.manage_faces();app.processEvents()
 assert guard.management is None and guard._management_pin is None
 # First setup still requires choosing and confirming a new PIN.
 guard.owner.enabled=False
 dialog=m['EnrollmentDialog'](guard);dialog.show();app.processEvents()
 assert not dialog.pin.isHidden() and dialog.confirm is not None and dialog.pin.text()==''
 dialog.reject();app.processEvents()
print('PASS: manager PIN once; Add/Replace no extra PIN; Remove exactly one PIN (wrong/cancel/success); close clears session; reopen and direct enrollment protected; first setup preserved.')
