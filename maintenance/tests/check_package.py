"""Isolated per-package checks of data limits, UI, installer rollback and migration."""
import importlib.util
import json
import os
from pathlib import Path
import runpy
import shutil
import sys
import tempfile
from types import SimpleNamespace
from unittest.mock import patch

folder=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(folder/'app'))
os.environ.setdefault('USERPROFILE',str(Path.home()))
config=json.loads((folder/'app/edition.json').read_text())
spec=importlib.util.spec_from_file_location('installer',folder/'app/setup.py')
setup=importlib.util.module_from_spec(spec);spec.loader.exec_module(setup)
manifest=setup.validate_payload()
assert {p.name for p in folder.iterdir()}=={'Install.cmd','Update.cmd','Uninstall.cmd','README.txt','app'}
assert 'Start.cmd' not in {p.name for p in folder.rglob('*')}
assert config['max_faces']=={'phone':0,'personal':1,'multi':4}[config['kind']]
from PySide6 import QtWidgets
app=QtWidgets.QApplication([])
app.setQuitOnLastWindowClosed(False)
m=runpy.run_path(str(folder/'app/LaptopScreenGuard.pyw'),run_name='test_app')
with tempfile.TemporaryDirectory() as temporary:
 base=Path(temporary)
 setup.TARGET=base/'installed';setup.TARGET.mkdir()
 # Transaction rollback restores original managed files without modifying the PIN.
 for name in manifest:
  (setup.TARGET/name).write_bytes(b'old '+name.encode())
 (setup.TARGET/'manifest.json').write_bytes(b'old manifest')
 (setup.TARGET/'control-pin.json').write_bytes(b'original PIN')
 (setup.TARGET/'monitoring-settings.json').write_text('{"eyes_enabled":true}')
 replace=os.replace
 count=[0]
 def broken_replace(src,dst):
  count[0]+=1
  if count[0]==2:raise OSError('simulated write failure')
  return replace(src,dst)
 with patch.object(setup.os,'replace',side_effect=broken_replace):
  try:setup.install_files(manifest);raise AssertionError('failure expected')
  except OSError:pass
 assert (setup.TARGET/'control-pin.json').read_bytes()==b'original PIN'
 assert (setup.TARGET/'monitoring-settings.json').read_text()=='{"eyes_enabled":true}'
 for name in manifest:assert (setup.TARGET/name).read_bytes()==b'old '+name.encode()
 setup.install_files(manifest)
 for name in manifest:assert (setup.TARGET/name).read_bytes()==(folder/'app'/name).read_bytes()
 if config['kind']!='phone':
  import numpy as np
  from face_store import FaceStore
  store=FaceStore(base/'profiles.npz')
  for i in range(config['max_faces']):
   store.save_change('123456',np.ones((1,128),dtype=np.float32),f'Person {i}')
  try:store.save_change('123456',np.ones((1,128)),'Extra');raise AssertionError('limit expected')
  except ValueError:pass
  before=store.path.read_bytes()
  try:store.save_change('000000',np.ones((1,128)),'Wrong PIN');raise AssertionError('PIN expected')
  except ValueError:pass
  assert store.path.read_bytes()==before
  guard=object.__new__(m['Guard']);guard.app=app;guard.management=None;guard.enrollment=None
  guard.owner=SimpleNamespace(enabled=True,store=store,preview=None,error=None,message=None,request=None)
  def authorized(action,on_verified=None):
   if on_verified is not None:on_verified('123456')
   return True
  guard.authorize_control=authorized;guard.rebuild_overlays=lambda:None;guard.start_owner=lambda:None
  guard.manage_faces();app.processEvents()
  assert guard.management.isVisible() and guard.management.list.count()==config['max_faces']
  assert not guard.management.add.isEnabled()
  guard.management.replace.click();app.processEvents()
  dialog=guard.enrollment
  assert dialog.isVisible() and dialog.width()>dialog.height()
  assert dialog.image.mapTo(dialog,dialog.image.rect().center()).x()<dialog.person_name.mapTo(dialog,dialog.person_name.rect().center()).x()
  dialog.accept();assert dialog.isVisible()  # Enter does not prematurely close.
  dialog.pending=True;guard.owner.message='Authorized face saved.';dialog.refresh()
  assert dialog.capture.text()=='Continue' and dialog.progress.value()==4
  dialog.accept();app.processEvents()
  assert guard.enrollment is None
  guard.management.accept();app.processEvents()
  assert guard.management is None
  # Matching legacy migration copies without changing its source.
  legacy=base/'old'/'LaptopScreenGuard-Face-Only';legacy.mkdir(parents=True)
  legacy.joinpath('LaptopScreenGuard.pyw').write_text('class OwnerFace: pass\n'+('class FaceManager: pass\n' if config['kind']=='multi' else ''))
  shutil.copy2(store.path,legacy/'owner-face.npz')
  setup.TARGET=base/'new';setup.TARGET.mkdir()
  with patch.dict(os.environ,USERPROFILE=str(base/'old')):
   assert setup.migrate_legacy()==legacy
  assert (setup.TARGET/'owner-face.npz').read_bytes()==store.path.read_bytes()
  assert (legacy/'owner-face.npz').read_bytes()==store.path.read_bytes()
 else:
  assert 'OwnerFace' not in m
  assert not (folder/'app/attention.py').exists()
# Verify uninstall cancellation, kept data and deletion choice using an isolated target.
with tempfile.TemporaryDirectory() as temporary:
 base=Path(temporary)
 setup.ROOT=base/'root'
 setup.TARGET=setup.ROOT/config['id'];setup.TARGET.mkdir(parents=True)
 (setup.TARGET/'edition.json').write_text(json.dumps(config))
 (setup.TARGET/'control-pin.json').write_bytes(b'PIN bytes preserved')
 (setup.TARGET/'monitoring-settings.json').write_text('{"eyes_enabled":true}')
 dummy_lock=SimpleNamespace(unlock=lambda:None)
 from control_security import ControlPIN
 with patch.object(setup,'stop_installed',return_value=dummy_lock), patch.object(setup,'shortcuts'), patch.object(ControlPIN,'exists',return_value=True), patch.object(ControlPIN,'verify',return_value=False), patch('getpass.getpass',return_value='bad'), patch.object(setup.subprocess,'Popen') as process:
  try:setup.uninstall();raise AssertionError('wrong PIN must stop uninstall')
  except RuntimeError:pass
  assert process.call_count==0 and setup.TARGET.exists()
 for purge in (False,True):
  with patch.object(setup,'stop_installed',return_value=dummy_lock), patch.object(setup,'shortcuts'), patch.object(ControlPIN,'exists',return_value=True), patch.object(ControlPIN,'verify',return_value=True), patch('getpass.getpass',return_value='123456'), patch('builtins.input',side_effect=['YES','DELETE' if purge else '']), patch.object(setup.subprocess,'Popen') as process, patch.object(setup.subprocess,'CREATE_NO_WINDOW',0,create=True), patch.dict(os.environ,APPDATA=str(base/'roaming')):
   setup.uninstall()
   assert process.call_count==1
   assert process.call_args.kwargs['env']['LSG_REMOVE_TARGET']==str(setup.TARGET)
   saved=setup.ROOT/'saved-data'/config['id']/'control-pin.json'
   assert saved.exists()!=purge
   if not purge:assert saved.read_bytes()==b'PIN bytes preserved'
   if config['kind']!='phone':
    settings=setup.ROOT/'saved-data'/config['id']/'monitoring-settings.json'
    assert settings.exists()!=purge
    if not purge:assert settings.read_text()=='{"eyes_enabled":true}'
# Install on an existing healthy edition starts it without dependency downloads.
with tempfile.TemporaryDirectory() as temporary:
 setup.TARGET=Path(temporary)
 (setup.TARGET/'edition.json').write_text(json.dumps(config))
 (setup.TARGET/'LaptopScreenGuard.pyw').write_text('existing app')
 (setup.TARGET/'venv/Scripts').mkdir(parents=True)
 (setup.TARGET/'venv/Scripts/pythonw.exe').write_bytes(b'placeholder')
 with patch.object(sys,'argv',['setup.py','install']),patch.object(setup,'launch') as start,patch.object(setup,'dependencies') as deps:
  setup.main();assert start.call_count==1 and deps.call_count==0
print('PASS '+config['name']+': package, rollback/data preservation, uninstall PIN/keep/delete, installed-start offline'+(', face limits, PIN, manager/enrollment UI, matching migration' if config['kind']!='phone' else ', no face/eye engine'))
