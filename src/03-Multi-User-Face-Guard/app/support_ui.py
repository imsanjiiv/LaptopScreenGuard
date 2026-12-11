"""Simple sidebar desktop interface for Multi-User Face Guard."""
import os,sys,importlib.metadata
from pathlib import Path
from PySide6 import QtCore,QtGui,QtWidgets
STARTUP_NAME='LaptopScreenGuardMultiUserStartup'
def startup_enabled():
 if os.name!='nt':return False
 import winreg
 try:
  with winreg.OpenKey(winreg.HKEY_CURRENT_USER,r'Software\Microsoft\Windows\CurrentVersion\Run') as k:return bool(winreg.QueryValueEx(k,STARTUP_NAME)[0])
 except OSError:return False
def set_startup(enabled):
 import winreg
 with winreg.CreateKey(winreg.HKEY_CURRENT_USER,r'Software\Microsoft\Windows\CurrentVersion\Run') as k:
  if enabled:winreg.SetValueEx(k,STARTUP_NAME,0,winreg.REG_SZ,'"'+str(Path(__file__).resolve().parents[1]/'LaptopScreenGuard.exe')+'" --background')
  else:
   try:winreg.DeleteValue(k,STARTUP_NAME)
   except FileNotFoundError:pass
class SettingsWindow(QtWidgets.QDialog):
 def __init__(self,guard):
  super().__init__();self.guard=guard
  self.setWindowTitle('LaptopScreenGuard | Multi-User Face Guard');self.setWindowIcon(guard.app.windowIcon());self.resize(1080,680);self.setMinimumSize(900,580)
  self.setStyleSheet('''QDialog,QWidget{background:white;color:#14273e;font:14px 'Segoe UI';} QPushButton{padding:12px;border:1px solid #dae1eb;border-radius:8px;background:white;text-align:left;} QPushButton:hover{background:#fff1e6;} QPushButton:checked{background:#fff0e4;color:#ee7018;border:0;} QGroupBox{border:1px solid #dae1eb;border-radius:10px;margin-top:15px;padding:18px;font-weight:bold;} QListWidget{border:1px solid #dae1eb;border-radius:8px;padding:8px;} QCheckBox{spacing:12px;padding:12px;}''')
  outer=QtWidgets.QHBoxLayout(self);outer.setContentsMargins(0,0,0,0)
  side=QtWidgets.QWidget();side.setFixedWidth(220);nav=QtWidgets.QVBoxLayout(side);nav.setContentsMargins(20,25,20,20)
  logo=QtWidgets.QLabel();logo.setPixmap(guard.app.windowIcon().pixmap(48,48));nav.addWidget(logo)
  title=QtWidgets.QLabel('LaptopScreenGuard');title.setStyleSheet('font-size:19px;font-weight:bold;');nav.addWidget(title)
  nav.addWidget(QtWidgets.QLabel('Multi-User Face Guard'));nav.addSpacing(25)
  self.buttons=[];self.pages=QtWidgets.QStackedWidget()
  for i,name in enumerate(['Overview','Authorised faces','Settings','Logs','About']):
   b=QtWidgets.QPushButton(name);b.setCheckable(True);b.clicked.connect(lambda checked=False,index=i:self.select_page(index));nav.addWidget(b);self.buttons.append(b)
  nav.addStretch();exit=QtWidgets.QPushButton('Exit app');exit.clicked.connect(guard.request_exit);nav.addWidget(exit);outer.addWidget(side)
  outer.addWidget(self.pages,1)
  home=QtWidgets.QWidget();layout=QtWidgets.QVBoxLayout(home);layout.setContentsMargins(28,25,28,20)
  heading=QtWidgets.QLabel('Overview');heading.setStyleSheet('font-size:30px;font-weight:bold;');layout.addWidget(heading);layout.addWidget(QtWidgets.QLabel('Your screen privacy, at a glance.'))
  self.state=QtWidgets.QLabel();self.state.setStyleSheet('padding:15px;background:#f5f7fb;border-radius:8px;');layout.addWidget(self.state)
  row=QtWidgets.QHBoxLayout();layout.addLayout(row,1)
  faces=QtWidgets.QGroupBox('Authorised faces');f=QtWidgets.QVBoxLayout(faces);f.addWidget(QtWidgets.QLabel('Any registered person can keep your screen visible.'))
  self.list=QtWidgets.QListWidget();f.addWidget(self.list);self.count=QtWidgets.QLabel();f.addWidget(self.count)
  manage=QtWidgets.QPushButton('Manage faces');manage.clicked.connect(guard.manage_faces);f.addWidget(manage);row.addWidget(faces,1)
  controls=QtWidgets.QGroupBox('Monitoring controls');v=QtWidgets.QVBoxLayout(controls)
  self.pause=QtWidgets.QPushButton();self.pause.setStyleSheet('background:#f47721;color:white;font-size:17px;font-weight:bold;padding:16px;');self.pause.clicked.connect(lambda:guard.set_paused(not guard.paused));v.addWidget(self.pause)
  self.eyes=QtWidgets.QCheckBox('Eyes-close detection');self.eyes.setChecked(guard.owner.presence.eyes_enabled);self.eyes.toggled.connect(guard.eyes_action.setChecked);v.addWidget(self.eyes)
  hint=QtWidgets.QLabel('Optional · OFF by default\nHide after 1.5 seconds of continuous closure.\nFace recognition remains active.');hint.setWordWrap(True);v.addWidget(hint)
  self.startup=QtWidgets.QCheckBox('Start with Windows');self.startup.setChecked(startup_enabled());self.startup.toggled.connect(self.change_startup);v.addWidget(self.startup)
  v.addStretch();v.addWidget(QtWidgets.QLabel('Your face data stays on this PC.'));row.addWidget(controls,1)
  layout.addWidget(QtWidgets.QLabel('Created by Sanjeev Kumar                                      Version 1.2.0 · Windows x64'));self.pages.addWidget(home)
  for name in ['Authorised faces','Settings','Logs','About']:
   page=QtWidgets.QWidget();p=QtWidgets.QVBoxLayout(page);p.setContentsMargins(30,30,30,30);h=QtWidgets.QLabel(name);h.setStyleSheet('font-size:28px;font-weight:bold;');p.addWidget(h)
   if name=='Authorised faces':
    p.addWidget(QtWidgets.QLabel('One required face and up to three additional faces.'));b=QtWidgets.QPushButton('Add / Replace / Remove faces');b.clicked.connect(guard.manage_faces);p.addWidget(b)
   elif name=='Settings':
    p.addWidget(QtWidgets.QLabel('Startup and eyes options are available on Overview.'))
    for title,action in [('Installed components',self.components),('Open local data and logs',self.open_logs)]:
     b=QtWidgets.QPushButton(title);b.clicked.connect(action);p.addWidget(b)
   elif name=='Logs':
    p.addWidget(QtWidgets.QLabel('Local logs help diagnose camera or recognition errors.'));b=QtWidgets.QPushButton('Open logs folder');b.clicked.connect(self.open_logs);p.addWidget(b)
   else:p.addWidget(QtWidgets.QLabel('LaptopScreenGuard\nMulti-User Face Guard\nVersion 1.2.0\nCreated by Sanjeev Kumar\n\nLocal webcam processing. Works offline.'))
   p.addStretch();self.pages.addWidget(page)
  self.refresh_timer=QtCore.QTimer(self);self.refresh_timer.timeout.connect(self.refresh);self.refresh_timer.start(500);self.select_page(0);self.refresh()
 def select_page(self,index):
  self.pages.setCurrentIndex(index)
  for i,b in enumerate(self.buttons):b.setChecked(i==index)
 def refresh(self):
  g=self.guard;self.state.setText(('Paused' if g.paused or g.management is not None or g.enrollment is not None else 'Monitoring active')+'  ·  '+g.detector.status+'  ·  Local processing')
  self.pause.setText('Resume monitoring' if g.paused else 'Pause monitoring')
  with QtCore.QSignalBlocker(self.eyes):self.eyes.setChecked(g.owner.presence.eyes_enabled)
  try:
   profiles,_,_=g.owner.store.load();names=[p[1] for p in profiles]
   if names!=[self.list.item(i).text() for i in range(self.list.count())]:self.list.clear();self.list.addItems(names)
   self.count.setText(f'{len(names)} of 4 faces added')
  except Exception:self.count.setText('Unable to load profiles. Check logs.')
 def change_startup(self,enabled):
  try:set_startup(enabled)
  except OSError as error:
   QtWidgets.QMessageBox.warning(self,'Windows startup',str(error))
   with QtCore.QSignalBlocker(self.startup):self.startup.setChecked(startup_enabled())
 def open_logs(self):QtGui.QDesktopServices.openUrl(QtCore.QUrl.fromLocalFile(str(self.guard.install_base)))
 def components(self):
  lines=['Python '+sys.version.split()[0]]
  for name in ['PySide6-Essentials','opencv-contrib-python','mediapipe','numpy']:
   try:lines.append(name+' '+importlib.metadata.version(name))
   except importlib.metadata.PackageNotFoundError:lines.append(name+' unavailable')
  QtWidgets.QMessageBox.information(self,'Installed components','\n'.join(lines))
 def accept(self):
  if self.guard.management is not None or self.guard.enrollment is not None:return
  super().accept()
 def reject(self):self.accept()
