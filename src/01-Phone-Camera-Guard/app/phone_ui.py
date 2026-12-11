"""Phone edition dashboard. Camera testing uses the engine's single capture stream."""
from pathlib import Path
import importlib.metadata,sys
from PySide6 import QtCore,QtGui,QtWidgets
from app_ui import SettingsWindow as BaseWindow,icon,Toggle
from support_ui import startup_enabled
from desktop_helpers import load_camera

class SettingsWindow(BaseWindow):
 def __init__(self,guard):
  QtWidgets.QDialog.__init__(self);self.guard=guard
  self.setWindowTitle('LaptopScreenGuard | Phone & Camera Guard');self.setWindowIcon(guard.app.windowIcon())
  self.setWindowFlags(QtCore.Qt.WindowType.Window|QtCore.Qt.WindowType.WindowMinMaxButtonsHint|QtCore.Qt.WindowType.WindowCloseButtonHint)
  area=guard.app.primaryScreen().availableGeometry();self.setMinimumSize(min(820,area.width()-40),min(500,area.height()-60));self.resize(min(1220,area.width()-50),min(760,area.height()-70));self.move(area.center()-self.rect().center())
  self.setStyleSheet("""QWidget{background:white;color:#172537;font:14px 'Segoe UI';} QLabel#title{font-size:32px;font-weight:700;} QLabel#cardTitle{font-size:22px;font-weight:700;} QLabel#muted{color:#657080;} QFrame#card{border:1px solid #dce0e5;border-radius:12px;} QPushButton{padding:12px 16px;border:0;border-radius:8px;color:#f47721;text-align:left;} QPushButton#primary{background:#ff790d;color:white;font-weight:600;} QPushButton:disabled{background:#dadde1;color:#7b8490;} QToolButton{border:0;padding:14px;text-align:left;border-radius:9px;font-size:16px;} QToolButton:checked{background:#fff0e5;color:#f47721;} QToolButton:hover{background:#fff7f0;}""")
  outer=QtWidgets.QHBoxLayout(self);outer.setContentsMargins(0,0,0,0);side=QtWidgets.QFrame();side.setFixedWidth(244);side.setStyleSheet('QFrame{border-right:1px solid #e1e5eb;}');nav=QtWidgets.QVBoxLayout(side);nav.setContentsMargins(24,30,14,20)
  brand=QtWidgets.QHBoxLayout();im=QtWidgets.QLabel();im.setPixmap(guard.app.windowIcon().pixmap(36,36));brand.addWidget(im);name=QtWidgets.QLabel('LaptopScreenGuard');name.setStyleSheet('font-weight:700;font-size:16px;border:0;');brand.addWidget(name);nav.addLayout(brand)
  label=QtWidgets.QLabel('Phone & Camera Guard');label.setStyleSheet('background:#f0f3f7;padding:6px;border:0;border-radius:5px;font-size:12px;');nav.addWidget(label);nav.addSpacing(24)
  self.pages=QtWidgets.QStackedWidget();self.buttons=[];self.nav_icons=['home','shield','settings','about']
  for i,title in enumerate(['Overview','Protection','Settings','About']):
   b=QtWidgets.QToolButton();b.setText(title);b.setIcon(icon(self.nav_icons[i]));b.setIconSize(QtCore.QSize(26,26));b.setToolButtonStyle(QtCore.Qt.ToolButtonStyle.ToolButtonTextBesideIcon);b.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding,QtWidgets.QSizePolicy.Policy.Fixed);b.setCheckable(True);b.clicked.connect(lambda checked=False,i=i:self.select_page(i));nav.addWidget(b);self.buttons.append(b)
  nav.addStretch();exit=QtWidgets.QToolButton();exit.setText('Exit app');exit.setIcon(icon('exit'));exit.setToolButtonStyle(QtCore.Qt.ToolButtonStyle.ToolButtonTextBesideIcon);exit.clicked.connect(guard.request_exit);nav.addWidget(exit);outer.addWidget(side);outer.addWidget(self.pages,1)
  self.embedded=None;self.embedded_scroll=None;self.preview=None
  def page(title,subtitle):
   widget=QtWidgets.QWidget();layout=QtWidgets.QVBoxLayout(widget);layout.setContentsMargins(26,26,26,20);layout.setSpacing(20);h=QtWidgets.QLabel(title);h.setObjectName('title');layout.addWidget(h);sub=QtWidgets.QLabel(subtitle);sub.setWordWrap(True);sub.setObjectName('muted');layout.addWidget(sub)
   scroll=QtWidgets.QScrollArea();scroll.setWidgetResizable(True);scroll.setFrameShape(QtWidgets.QFrame.Shape.NoFrame);scroll.setWidget(widget);self.pages.addWidget(scroll);return layout
  def card(title):
   frame=QtWidgets.QFrame();frame.setObjectName('card');layout=QtWidgets.QVBoxLayout(frame);layout.setContentsMargins(22,22,22,22);layout.setSpacing(18);h=QtWidgets.QLabel(title);h.setObjectName('cardTitle');layout.addWidget(h);return frame,layout
  def button(layout,title,callback):
   b=QtWidgets.QPushButton(title);b.setObjectName('primary');b.clicked.connect(callback);layout.addWidget(b);return b
  def label(layout,text):
   l=QtWidgets.QLabel(text);l.setWordWrap(True);layout.addWidget(l);return l
  def footer(layout):
   row=QtWidgets.QHBoxLayout();row.addWidget(QtWidgets.QLabel('Created by Sanjeev Kumar'));row.addStretch();row.addWidget(QtWidgets.QLabel('Version 1.3.1 · Windows x64'));layout.addLayout(row)
  home=page('Overview','Your screen privacy, at a glance.');self.state=label(home,'Starting…')
  strip=QtWidgets.QFrame();strip.setStyleSheet('background:#f3f6f9;border-radius:10px;');sr=QtWidgets.QHBoxLayout(strip);sr.setContentsMargins(16,16,16,16);self.camera=QtWidgets.QLabel()
  for key,txt in [('camera',self.camera),('local',QtWidgets.QLabel('Local processing')),('offline',QtWidgets.QLabel('Works offline'))]:
   im=QtWidgets.QLabel();im.setPixmap(icon(key).pixmap(26,26));sr.addWidget(im);sr.addWidget(txt,1)
  home.addWidget(strip);self.cards=QtWidgets.QBoxLayout(QtWidgets.QBoxLayout.Direction.LeftToRight);home.addLayout(self.cards,1)
  protection,pl=card('Phone & camera protection')
  for text in ['Phone visible → workspace hidden','Camera shutter closed / dark feed → workspace hidden','Camera view obstructed → workspace hidden','Clear camera view → workspace restored after 2 seconds']:label(pl,text)
  pl.addStretch();button(pl,'View protection details',lambda:self.select_page(1));self.cards.addWidget(protection,1)
  controls,cl=card('Monitoring controls');self.pause=button(cl,'Pause monitoring',lambda:guard.set_paused(not guard.paused));self.setup=button(cl,'Set app PIN',guard.setup_control_pin)
  row=QtWidgets.QHBoxLayout();row.addWidget(QtWidgets.QLabel('Start with Windows'),1);self.startup=Toggle();self.startup.toggled.connect(self.change_startup);row.addWidget(self.startup);cl.addLayout(row);cl.addStretch();label(cl,'Video is processed on this PC. No face enrollment required.');self.cards.addWidget(controls,1);footer(home)
  details=page('Protection','Automatic phone and camera protection for your workspace.')
  f,v=card('What triggers screen privacy?');details.addWidget(f)
  for text in ['Phone detection: local YOLO phone model, running on CPU.','Camera protection: detects dark/shutter views, missing frames and low-detail obstruction.','Recovery: remove the phone and clear the camera view. Allow 2 seconds for the workspace to return.','Emergency controls: Ctrl + Shift + F12 opens the normal PIN-protected Pause flow.','This app provides a privacy overlay. Windows secure system controls remain available.']:label(v,text)
  self.engine=label(v,'');button(v,'Preview / Test camera',self.preview_camera);details.addStretch();footer(details)
  settings=page('Settings','Make LaptopScreenGuard work the way you want.');self.settings_grid=QtWidgets.QGridLayout();settings.addLayout(self.settings_grid)
  f1,v=card('Startup & shortcuts');self.startup_setting=Toggle();r=QtWidgets.QHBoxLayout();r.addWidget(QtWidgets.QLabel('Start with Windows'),1);r.addWidget(self.startup_setting);v.addLayout(r);self.startup_setting.toggled.connect(self.change_startup);button(v,'Recreate desktop shortcut',lambda:self.repair_shortcut('desktop'));button(v,'Recreate Start Menu shortcut',lambda:self.repair_shortcut('start'))
  f2,v=card('Camera');self.camera_choice=QtWidgets.QComboBox()
  for i in range(5):self.camera_choice.addItem('Default webcam (camera 0)' if i==0 else 'Camera '+str(i),i)
  self.camera_choice.setCurrentIndex(load_camera(guard.install_base));v.addWidget(self.camera_choice);button(v,'Use selected camera / Preview',self.apply_camera);button(v,'Preview / Test camera',self.preview_camera);button(v,'Reconnect camera',self.reconnect_camera)
  f3,v=card('Security');label(v,'Pause and Exit require your app PIN. Incorrect PIN entries show an error without closing the app.');self.pin_status=button(v,'Set app PIN',guard.setup_control_pin)
  f4,v=card('Support & diagnostics');button(v,'View logs',self.view_logs);button(v,'Open logs folder',self.open_logs);button(v,'Save diagnostic report',self.diagnostic_report);button(v,'Installed components',self.components)
  self.settings_cards=[f1,f2,f3,f4]
  for i,w in enumerate(self.settings_cards):self.settings_grid.addWidget(w,i//2,i%2)
  settings.addStretch();footer(settings)
  about=page('About LaptopScreenGuard','Local screen privacy for your Windows PC.');f,v=card('LaptopScreenGuard');about.addWidget(f);im=QtWidgets.QLabel();im.setPixmap(guard.app.windowIcon().pixmap(80,80));v.addWidget(im);label(v,'Phone & Camera Guard · Version 1.3.1 · Windows x64');label(v,'Automatically hides your workspace when a phone is detected or the camera view is blocked. All processing stays on this PC. Works offline after installation.');label(v,'Phone detection  •  Camera protection  •  PIN-protected controls')
  f,v=card('Created by Sanjeev Kumar');label(v,'IT Engineer & System Administrator');about.addWidget(f)
  for title,url in [('Website','https://laptopscreenguard.vercel.app/'),('GitHub','https://github.com/imsanjiiv/LaptopScreenGuard'),('Help','https://github.com/imsanjiiv/LaptopScreenGuard/issues')]:button(v,title,lambda checked=False,url=url:QtGui.QDesktopServices.openUrl(QtCore.QUrl(url)))
  button(about,'Installed components & licences',self.components);about.addStretch();footer(about)
  self.refresh_timer=QtCore.QTimer(self);self.refresh_timer.timeout.connect(self.refresh);self.refresh_timer.start(500);self.select_page(0);self.refresh()
 def select_page(self,index):
  if self.embedded is not None:return
  self.pages.setCurrentIndex(index)
  for i,b in enumerate(self.buttons):b.setChecked(i==index);b.setIcon(icon(self.nav_icons[i],'#f47721' if i==index else '#667180'))
 def refresh(self):
  g=self.guard;ready=g.control_pin.exists();paused=g.paused or g.camera_preview_active
  state='Setup incomplete — set your app PIN' if not ready else ('Monitoring paused' if paused else ('Monitoring active' if g.detector.model_ready else g.detector.model_status))
  self.state.setText('●  '+state);self.state.setStyleSheet('color:'+('#409832' if ready and not paused and g.detector.model_ready else '#b66b00')+';font-weight:600;')
  self.camera.setText(g.detector.status);self.engine.setText(g.detector.model_status or 'Phone detector ready');self.pause.setText('Resume monitoring' if g.paused else 'Pause monitoring');self.pause.setEnabled(ready);g.pause_action.setEnabled(ready);self.setup.setVisible(not ready);self.pin_status.setEnabled(not ready);self.pin_status.setText('PIN configured' if ready else 'Set app PIN')
  for w in (self.startup,self.startup_setting):
   with QtCore.QSignalBlocker(w):w.setChecked(startup_enabled())
 def accept(self):
  if self.embedded_scroll is None:QtWidgets.QDialog.accept(self)
 def components(self):
  lines=['LaptopScreenGuard 1.3.1','Python '+sys.version.split()[0]]
  for name in ('PySide6-Essentials','opencv-python','numpy','torch','torchvision','ultralytics'):
   try:lines.append(name+' '+importlib.metadata.version(name))
   except importlib.metadata.PackageNotFoundError:lines.append(name+' unavailable')
  lines+=['','Qt/PySide6: LGPLv3/GPLv3/commercial','Ultralytics/YOLO model: AGPL-3.0; Torch: BSD-style','See bundled THIRD-PARTY.txt and runtime package licences.']
  QtWidgets.QMessageBox.information(self,'Installed components & licences','\n'.join(lines))
