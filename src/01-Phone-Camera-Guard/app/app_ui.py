"""Reference-style desktop dashboard with a resumable first-face setup."""
from PySide6 import QtCore,QtGui,QtWidgets
from desktop_helpers import recreate_shortcut,save_camera,load_camera,export_report
from pathlib import Path
from support_ui import SettingsWindow as SupportWindow,startup_enabled,set_startup

def icon(name,color='#667180',size=28):
 p=QtGui.QPixmap(size,size);p.fill(QtCore.Qt.GlobalColor.transparent)
 q=QtGui.QPainter(p);q.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing);q.scale(size/24,size/24)
 q.setPen(QtGui.QPen(QtGui.QColor(color),1.7,QtCore.Qt.PenStyle.SolidLine,QtCore.Qt.PenCapStyle.RoundCap,QtCore.Qt.PenJoinStyle.RoundJoin))
 def lines(points):q.drawPolyline(QtGui.QPolygonF([QtCore.QPointF(*v) for v in points]))
 if name=='home':lines([(2,10),(12,2),(22,10)]);lines([(5,9),(5,22),(10,22),(10,15),(14,15),(14,22),(19,22),(19,9)])
 elif name=='faces':
  q.drawEllipse(QtCore.QRectF(8,3,7,7));q.drawRoundedRect(QtCore.QRectF(5,13,14,8),3,3);q.drawEllipse(QtCore.QRectF(1,5,4,5));lines([(3,13),(1,15),(1,20)])
 elif name=='settings':
  import math
  points=[]
  for i in range(32):
   a=i*math.pi/16;r=10 if (i//2)%2==0 else 8;points.append((12+r*math.cos(a),12+r*math.sin(a)))
  points.append(points[0]);lines(points);q.drawEllipse(QtCore.QRectF(8,8,8,8))
 elif name=='logs':
  q.drawRoundedRect(QtCore.QRectF(5,2,14,20),2,2)
  for y,w in [(7,8),(11,8),(15,5)]:q.drawLine(8,y,8+w,y)
 elif name=='about':q.drawEllipse(QtCore.QRectF(2,2,20,20));q.drawLine(12,10,12,17);q.drawPoint(12,7)
 elif name=='exit':lines([(10,3),(3,3),(3,21),(10,21)]);lines([(14,7),(20,12),(14,17)]);q.drawLine(8,12,20,12)
 elif name=='camera':q.drawRoundedRect(QtCore.QRectF(2,6,20,15),3,3);q.drawEllipse(QtCore.QRectF(8,9,8,8));lines([(6,6),(8,2),(15,2),(17,6)])
 elif name=='local':q.drawRoundedRect(QtCore.QRectF(2,3,20,14),2,2);q.drawLine(12,17,12,22);q.drawLine(7,22,17,22)
 elif name=='offline':lines([(3,8),(7,5),(12,4),(17,5),(21,8)]);lines([(6,12),(10,9),(15,10),(18,12)]);q.drawPoint(12,19);q.drawLine(2,2,22,22)
 elif name=='shield':lines([(12,2),(21,6),(19,16),(12,22),(5,16),(3,6),(12,2)]);lines([(8,12),(11,15),(16,9)])
 elif name=='pause':q.drawLine(9,5,9,19);q.drawLine(15,5,15,19)
 q.end();return QtGui.QIcon(p)

class Toggle(QtWidgets.QCheckBox):
 def __init__(self,parent=None):
  super().__init__(parent);self.setFixedSize(54,30);self.setCursor(QtCore.Qt.CursorShape.PointingHandCursor)
 def hitButton(self,pos):return self.rect().contains(pos)
 def paintEvent(self,event):
  p=QtGui.QPainter(self);p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing);p.setPen(QtCore.Qt.PenStyle.NoPen)
  p.setBrush(QtGui.QColor('#f47721' if self.isChecked() and self.isEnabled() else '#cdd1d6'));p.drawRoundedRect(QtCore.QRectF(1,2,52,26),13,13)
  p.setBrush(QtGui.QColor('white'));p.drawEllipse(QtCore.QRectF(29 if self.isChecked() else 5,6,18,18))

class SettingsWindow(SupportWindow):
 def __init__(self,guard):
  QtWidgets.QDialog.__init__(self);self.setWindowFlags(QtCore.Qt.WindowType.Window | QtCore.Qt.WindowType.WindowMinMaxButtonsHint | QtCore.Qt.WindowType.WindowCloseButtonHint);self.guard=guard;self.setWindowTitle('LaptopScreenGuard | Phone & Camera Guard');self.setWindowIcon(guard.app.windowIcon())
  available=guard.app.primaryScreen().availableGeometry();self.setMinimumSize(min(820,available.width()-40),min(500,available.height()-60));self.resize(min(1220,available.width()-50),min(760,available.height()-70));self.move(available.center()-self.rect().center())
  self.setStyleSheet('''QDialog,QWidget{background:#fff;color:#172537;font:14px 'Segoe UI';} QLabel#title{font-size:32px;font-weight:700;} QLabel#cardTitle{font-size:22px;font-weight:700;} QLabel#muted{color:#657080;} QFrame#card{border:1px solid #dce0e5;border-radius:12px;} QPushButton{padding:10px 16px;border:0;border-radius:8px;color:#f47721;text-align:left;} QPushButton#primary{background:#ff790d;color:white;font-weight:600;} QPushButton#primary:disabled{background:#dadde1;color:#7b8490;} QToolButton{border:0;padding:14px;text-align:left;border-radius:9px;font-size:16px;} QToolButton:checked{background:#fff0e5;color:#f47721;} QToolButton:hover{background:#fff7f0;} QListWidget{border:1px solid #e0e3e8;border-radius:9px;background:white;} QListWidget::item{padding:6px;border-bottom:1px solid #edf0f3;}''')
  outer=QtWidgets.QHBoxLayout(self);outer.setContentsMargins(0,0,0,0);outer.setSpacing(0)
  side=QtWidgets.QFrame();side.setFixedWidth(245);side.setStyleSheet('QFrame{border-right:1px solid #e5e8ec;}');nav=QtWidgets.QVBoxLayout(side);nav.setContentsMargins(24,30,14,24)
  brand=QtWidgets.QHBoxLayout();logo=QtWidgets.QLabel();logo.setPixmap(guard.app.windowIcon().pixmap(36,36) if not guard.app.windowIcon().isNull() else icon('shield','#f47721',36).pixmap(36,36));brand.addWidget(logo)
  text=QtWidgets.QLabel('LaptopScreenGuard');text.setStyleSheet('font-size:16px;font-weight:700;border:0;');brand.addWidget(text);nav.addLayout(brand)
  badge=QtWidgets.QLabel('Phone & Camera Guard');badge.setStyleSheet('background:#f0f3f7;border:0;border-radius:5px;padding:5px;font-size:12px;');nav.addWidget(badge);nav.addSpacing(24)
  self.buttons=[];self.nav_icons=['home','faces','settings','about'];self.pages=QtWidgets.QStackedWidget()
  for i,name in enumerate(['Overview','Authorised faces','Settings','About']):
   b=QtWidgets.QToolButton();b.setText(name);b.setIcon(icon(self.nav_icons[i]));b.setIconSize(QtCore.QSize(26,26));b.setToolButtonStyle(QtCore.Qt.ToolButtonStyle.ToolButtonTextBesideIcon);b.setSizePolicy(QtWidgets.QSizePolicy.Policy.Expanding,QtWidgets.QSizePolicy.Policy.Fixed);b.setCheckable(True);b.clicked.connect(lambda checked=False,index=i:self.select_page(index));nav.addWidget(b);self.buttons.append(b)
  nav.addStretch();exit=QtWidgets.QToolButton();exit.setText('Exit app');exit.setIcon(icon('exit'));exit.setToolButtonStyle(QtCore.Qt.ToolButtonStyle.ToolButtonTextBesideIcon);exit.clicked.connect(guard.request_exit);nav.addWidget(exit);outer.addWidget(side);outer.addWidget(self.pages,1)
  home=QtWidgets.QWidget();layout=QtWidgets.QVBoxLayout(home);layout.setContentsMargins(24,26,24,20);layout.setSpacing(22)
  head=QtWidgets.QHBoxLayout();left=QtWidgets.QVBoxLayout();h=QtWidgets.QLabel('Overview');h.setObjectName('title');left.addWidget(h);sub=QtWidgets.QLabel('Your screen privacy, at a glance.');sub.setObjectName('muted');left.addWidget(sub);head.addLayout(left);head.addStretch();self.state=QtWidgets.QLabel();head.addWidget(self.state);layout.addLayout(head)
  strip=QtWidgets.QFrame();strip.setStyleSheet('background:#f3f6f9;border-radius:10px;');row=QtWidgets.QHBoxLayout(strip);row.setContentsMargins(16,15,16,15)
  self.camera=QtWidgets.QLabel('Camera connecting')
  for name,label in [('camera',self.camera),('local',QtWidgets.QLabel('Local processing')),('offline',QtWidgets.QLabel('Works offline'))]:
   picture=QtWidgets.QLabel();picture.setPixmap(icon(name,'#657080').pixmap(25,25));row.addWidget(picture);row.addWidget(label);row.addStretch()
  layout.addWidget(strip)
  cards=QtWidgets.QHBoxLayout();self.cards=cards;cards.setSpacing(18);layout.addLayout(cards,1)
  facecard=QtWidgets.QFrame();facecard.setObjectName('card');f=QtWidgets.QVBoxLayout(facecard);f.setContentsMargins(22,22,22,22);f.setSpacing(16)
  fr=QtWidgets.QHBoxLayout();t=QtWidgets.QLabel('Authorised faces');t.setObjectName('cardTitle');fr.addWidget(t);fr.addStretch();self.manage=QtWidgets.QPushButton('Manage faces');self.manage.setObjectName('primary');self.manage.clicked.connect(lambda:self.begin_enrollment());fr.addWidget(self.manage);f.addLayout(fr)
  desc=QtWidgets.QLabel('Any registered person can keep your screen visible.');desc.setWordWrap(True);desc.setObjectName('muted');f.addWidget(desc)
  self.empty=QtWidgets.QLabel('Add your first face to enable screen privacy.\nYou can finish this setup whenever you are ready.');self.empty.setWordWrap(True);f.addWidget(self.empty)
  self.list=QtWidgets.QListWidget();self.list.setIconSize(QtCore.QSize(48,48));f.addWidget(self.list,1);self.count=QtWidgets.QLabel();f.addWidget(self.count)
  note=QtWidgets.QLabel('ⓘ  Add or replace faces from Manage faces.');note.setObjectName('muted');note.setWordWrap(True);f.addWidget(note);cards.addWidget(facecard,6)
  control=QtWidgets.QFrame();control.setObjectName('card');v=QtWidgets.QVBoxLayout(control);v.setContentsMargins(22,22,22,22);v.setSpacing(20)
  t=QtWidgets.QLabel('Monitoring controls');t.setObjectName('cardTitle');v.addWidget(t)
  self.pause=QtWidgets.QPushButton('Pause monitoring');self.pause.setObjectName('primary');self.pause.setIcon(icon('pause','white'));self.pause.setMinimumHeight(52);self.pause.clicked.connect(lambda:guard.set_paused(not guard.paused));v.addWidget(self.pause)
  def toggle_row(title):
   row=QtWidgets.QHBoxLayout();label=QtWidgets.QLabel(title);label.setStyleSheet('font-weight:600;font-size:16px;');row.addWidget(label);row.addStretch();switch=Toggle();switch.setAccessibleName(title);row.addWidget(switch);v.addLayout(row);return switch
  self.eyes=toggle_row('Eyes-close detection');self.eyes.setChecked(guard.owner.presence.eyes_enabled);self.eyes.toggled.connect(guard.eyes_action.setChecked)
  hint=QtWidgets.QLabel('Optional. Hide after eyes stay closed for 1.5 seconds.\nFace recognition remains active.');hint.setObjectName('muted');hint.setWordWrap(True);v.addWidget(hint)
  self.startup=toggle_row('Start with Windows');self.startup.setChecked(startup_enabled());self.startup.toggled.connect(self.change_startup);v.addStretch()
  safe=QtWidgets.QLabel('Your face data stays on this PC.');safe.setWordWrap(True);safe.setStyleSheet('background:#f3f6f9;border-radius:8px;padding:12px;color:#657080;');v.addWidget(safe);cards.addWidget(control,5)
  links=QtWidgets.QHBoxLayout();links.addWidget(QtWidgets.QLabel('Need to change something?'))
  for name,index in [('Open settings',2)]:
   b=QtWidgets.QPushButton(name);b.clicked.connect(lambda checked=False,index=index:self.select_page(index));links.addWidget(b)
  links.addStretch();layout.addLayout(links)
  foot=QtWidgets.QHBoxLayout();foot.addWidget(QtWidgets.QLabel('Created by Sanjeev Kumar'));foot.addStretch();foot.addWidget(QtWidgets.QLabel('Version 1.3.1 · Windows x64'));layout.addLayout(foot)
  scroll=QtWidgets.QScrollArea();scroll.setWidgetResizable(True);scroll.setFrameShape(QtWidgets.QFrame.Shape.NoFrame);scroll.setWidget(home);self.pages.addWidget(scroll)
  self.profile_lists=[self.list]
  self.list.setEditTriggers(QtWidgets.QAbstractItemView.EditTrigger.NoEditTriggers)
  self.list.setSelectionMode(QtWidgets.QAbstractItemView.SelectionMode.NoSelection)
  self.faces_list=QtWidgets.QListWidget();self.faces_list.setEditTriggers(QtWidgets.QAbstractItemView.EditTrigger.NoEditTriggers);self.faces_list.setSelectionMode(QtWidgets.QAbstractItemView.SelectionMode.NoSelection);self.profile_lists.append(self.faces_list)
  facepage=QtWidgets.QWidget();fl=QtWidgets.QVBoxLayout(facepage);fl.setContentsMargins(26,26,26,26)
  title=QtWidgets.QLabel('Authorised faces');title.setObjectName('title');fl.addWidget(title)
  fl.addWidget(QtWidgets.QLabel('Manage the people allowed to keep your screen visible.'))
  self.add=QtWidgets.QPushButton('+  Add face');self.add.setObjectName('primary');self.add.clicked.connect(lambda:self.begin_enrollment());fl.addWidget(self.add)
  self.fullcount=QtWidgets.QLabel();fl.addWidget(self.fullcount);fl.addWidget(self.faces_list,1)
  tip=QtWidgets.QLabel('At least one face is required. The last face can be replaced, not removed.');tip.setWordWrap(True);fl.addWidget(tip);self.pages.addWidget(facepage)
  settings=QtWidgets.QWidget();sl=QtWidgets.QVBoxLayout(settings);sl.setContentsMargins(26,26,26,26)
  title=QtWidgets.QLabel('Settings');title.setObjectName('title');sl.addWidget(title);sl.addWidget(QtWidgets.QLabel('Make LaptopScreenGuard work the way you want.'))
  grid=QtWidgets.QGridLayout();self.settings_grid=grid;sl.addLayout(grid)
  def card(title):
   frame=QtWidgets.QFrame();frame.setObjectName('card');v=QtWidgets.QVBoxLayout(frame);v.setContentsMargins(20,20,20,20);h=QtWidgets.QLabel(title);h.setObjectName('cardTitle');header=QtWidgets.QHBoxLayout();im=QtWidgets.QLabel();im.setPixmap(icon('camera' if title=='Camera' else 'shield' if title=='Privacy' else 'local' if title.startswith('Startup') else 'settings').pixmap(28,28));header.addWidget(im);header.addWidget(h,1);v.addLayout(header);return frame,v
  def button(layout,text,callback):
   b=QtWidgets.QPushButton(text);b.setObjectName('primary');b.clicked.connect(callback);layout.addWidget(b);return b
  startup,st=card('Startup & shortcuts')
  self.startup_setting=QtWidgets.QCheckBox('Start with Windows');self.startup_setting.setChecked(startup_enabled());self.startup_setting.toggled.connect(self.change_startup);st.addWidget(self.startup_setting)
  button(st,'Recreate desktop shortcut',lambda:self.repair_shortcut('desktop'));button(st,'Recreate Start Menu shortcut',lambda:self.repair_shortcut('start'))
  camera,ca=card('Camera');self.camera_choice=QtWidgets.QComboBox()
  for index in range(5):self.camera_choice.addItem('Default webcam (camera 0)' if index==0 else 'Camera '+str(index),index)
  self.camera_choice.setCurrentIndex(load_camera(guard.install_base));guard.detector.camera_index=self.camera_choice.currentIndex();ca.addWidget(self.camera_choice)
  button(ca,'Use selected camera / Preview',self.apply_camera);button(ca,'Preview / Test camera',self.preview_camera);button(ca,'Reconnect camera',self.reconnect_camera)
  privacy,pr=card('Privacy');self.eyes_setting=QtWidgets.QCheckBox('Eyes-close detection');self.eyes_setting.setChecked(guard.owner.presence.eyes_enabled);self.eyes_setting.toggled.connect(guard.eyes_action.setChecked);pr.addWidget(self.eyes_setting)
  text=QtWidgets.QLabel('Optional · OFF by default. Hide after 1.5 seconds of continuous closure.');text.setWordWrap(True);pr.addWidget(text)
  support,su=card('Support & diagnostics');button(su,'View logs',self.view_logs);button(su,'Open logs folder',self.open_logs);button(su,'Save diagnostic report',self.diagnostic_report);button(su,'Installed components',self.components)
  self.settings_cards=[startup,camera,privacy,support]
  for i,w in enumerate(self.settings_cards):grid.addWidget(w,i//2,i%2)
  sl.addWidget(QtWidgets.QLabel('Changes are saved automatically.'));sl.addStretch()
  scroll=QtWidgets.QScrollArea();scroll.setWidgetResizable(True);scroll.setFrameShape(QtWidgets.QFrame.Shape.NoFrame);scroll.setWidget(settings);self.pages.addWidget(scroll)
  about=QtWidgets.QWidget();al=QtWidgets.QVBoxLayout(about);al.setContentsMargins(28,28,28,28);al.setSpacing(22)
  title=QtWidgets.QLabel('About LaptopScreenGuard');title.setObjectName('title');al.addWidget(title);al.addWidget(QtWidgets.QLabel('Local screen privacy for your Windows PC.'))
  product=QtWidgets.QFrame();product.setObjectName('card');pv=QtWidgets.QVBoxLayout(product);pv.setContentsMargins(22,22,22,22);pv.setSpacing(20)
  hero=QtWidgets.QHBoxLayout();pic=QtWidgets.QLabel();pic.setPixmap(guard.app.windowIcon().pixmap(96,96));hero.addWidget(pic)
  headings=QtWidgets.QVBoxLayout();title=QtWidgets.QLabel('LaptopScreenGuard');title.setStyleSheet('font-size:27px;font-weight:700;');headings.addWidget(title);headings.addWidget(QtWidgets.QLabel('Phone & Camera Guard'));headings.addWidget(QtWidgets.QLabel('Version 1.3.1 · Windows x64'));hero.addLayout(headings,1);pv.addLayout(hero)
  desc=QtWidgets.QLabel('Automatically hides your workspace when no authorised face is recognised. Supports up to four registered faces, with optional eyes-close detection.');desc.setWordWrap(True);desc.setStyleSheet('font-size:16px;');pv.addWidget(desc)
  self.about_tiles=QtWidgets.QBoxLayout(QtWidgets.QBoxLayout.Direction.LeftToRight)
  for key,text in [('faces','4 authorised faces'),('local','Offline processing'),('shield','PIN-protected controls')]:
   tile=QtWidgets.QFrame();tile.setObjectName('card');row=QtWidgets.QHBoxLayout(tile);row.setContentsMargins(16,18,16,18);im=QtWidgets.QLabel();im.setPixmap(icon(key).pixmap(30,30));row.addWidget(im);label=QtWidgets.QLabel(text);label.setWordWrap(True);label.setStyleSheet('font-weight:700;');row.addWidget(label);self.about_tiles.addWidget(tile)
  pv.addLayout(self.about_tiles);al.addWidget(product)
  creator=QtWidgets.QFrame();creator.setObjectName('card');cv=QtWidgets.QVBoxLayout(creator);cv.setContentsMargins(22,22,22,22)
  title=QtWidgets.QLabel('Created by Sanjeev Kumar');title.setObjectName('cardTitle');cv.addWidget(title);cv.addWidget(QtWidgets.QLabel('IT Engineer & System Administrator'))
  links=QtWidgets.QHBoxLayout()
  for text,url in [('Website','https://laptopscreenguard.vercel.app/'),('GitHub','https://github.com/imsanjiiv/LaptopScreenGuard'),('Help','https://github.com/imsanjiiv/LaptopScreenGuard/issues')]:
   b=QtWidgets.QPushButton(text);b.setStyleSheet('border:1px solid #f47721;color:#f47721;font-weight:600;');b.clicked.connect(lambda checked=False,url=url:QtGui.QDesktopServices.openUrl(QtCore.QUrl(url)));links.addWidget(b)
  cv.addLayout(links);al.addWidget(creator);note=QtWidgets.QLabel('Face data is processed and stored on this PC.');note.setWordWrap(True);al.addWidget(note);button(al,'Installed components & licences',self.components)
  for box in (fl,sl,al):
   footer=QtWidgets.QHBoxLayout();footer.addWidget(QtWidgets.QLabel('Created by Sanjeev Kumar'));footer.addStretch();footer.addWidget(QtWidgets.QLabel('Version 1.3.1 · Windows x64'));box.addLayout(footer)
  al.addStretch();scroll=QtWidgets.QScrollArea();scroll.setWidgetResizable(True);scroll.setWidget(about);scroll.setFrameShape(QtWidgets.QFrame.Shape.NoFrame);self.pages.addWidget(scroll)
  self.embedded=None;self.embedded_scroll=None;self.preview=None
  self.snapshot=None;self.refresh_timer=QtCore.QTimer(self);self.refresh_timer.timeout.connect(self.refresh);self.refresh_timer.start(500);self.select_page(0);self.refresh()
 def select_page(self,index):
  if getattr(self,'embedded',None) is not None:return
  self.pages.setCurrentIndex(index);self.guard.face_management_active=index==1
  for i,b in enumerate(self.buttons):b.setChecked(i==index);b.setIcon(icon(self.nav_icons[i],'#f47721' if i==index else '#667180'))
 def resizeEvent(self,event):
  super().resizeEvent(event)
  if hasattr(self,'cards'):
   narrow=self.width()<1080;self.cards.setDirection(QtWidgets.QBoxLayout.Direction.TopToBottom if narrow else QtWidgets.QBoxLayout.Direction.LeftToRight)
  if hasattr(self,'about_tiles'):self.about_tiles.setDirection(QtWidgets.QBoxLayout.Direction.TopToBottom if self.width()<1080 else QtWidgets.QBoxLayout.Direction.LeftToRight)
  if hasattr(self,'settings_cards'):
   for i,w in enumerate(self.settings_cards):self.settings_grid.addWidget(w,i if self.width()<1050 else i//2,0 if self.width()<1050 else i%2)
 def refresh(self):
  g=self.guard;ready=g.owner.enabled
  paused=g.paused or g.management is not None or g.enrollment is not None or g.face_management_active or g.camera_preview_active
  state='Setup incomplete — add your first face' if not ready else ('Monitoring paused' if paused else 'Monitoring active')
  self.state.setText('●  '+state);self.state.setStyleSheet('color:'+('#b66b00' if not ready or paused else '#409832')+';font-size:14px;')
  self.camera.setText(g.detector.status);self.pause.setEnabled(ready);self.eyes.setEnabled(ready);g.pause_action.setEnabled(ready);g.eyes_action.setEnabled(ready)
  self.pause.setText(('Resume monitoring' if g.paused else 'Pause monitoring') if ready else 'Add a face to enable monitoring')
  self.manage.setText('Add face' if ready else 'Add your face');self.empty.setVisible(not ready);self.list.setVisible(ready)
  with QtCore.QSignalBlocker(self.eyes):self.eyes.setChecked(g.owner.presence.eyes_enabled if ready else False)
  try:
   profiles,_,_=g.owner.store.load();photos=g.owner.store.photos();stamp=[(p[0],p[1],photos.get(p[0])) for p in profiles]
   if stamp!=self.snapshot:
    self.snapshot=stamp
    for target in self.profile_lists:
     target.clear()
     for key,name,photo in stamp:
      item=QtWidgets.QListWidgetItem(name);item.setSizeHint(QtCore.QSize(250,74));target.addItem(item)
      row=QtWidgets.QWidget();rl=QtWidgets.QHBoxLayout(row);rl.setContentsMargins(10,6,10,6)
      im=QtWidgets.QLabel();pix=QtGui.QPixmap();
      if photo:pix.loadFromData(photo)
      if not pix.isNull():
       rounded=QtGui.QPixmap(48,48);rounded.fill(QtCore.Qt.GlobalColor.transparent);q=QtGui.QPainter(rounded);q.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing);path=QtGui.QPainterPath();path.addEllipse(0,0,48,48);q.setClipPath(path);q.drawPixmap(0,0,pix.scaled(48,48,QtCore.Qt.AspectRatioMode.KeepAspectRatioByExpanding,QtCore.Qt.TransformationMode.SmoothTransformation));q.end();im.setPixmap(rounded)
      else:im.setPixmap(icon('faces','#667180',40).pixmap(40,40))
      rl.addWidget(im);label=QtWidgets.QLabel(name);label.setStyleSheet('font-weight:700;font-size:16px;');label.setWordWrap(True);label.setMinimumWidth(0);rl.addWidget(label,1)
      replace=QtWidgets.QPushButton('Replace');replace.clicked.connect(lambda checked=False,key=key,name=name:self.begin_enrollment(key,name));rl.addWidget(replace)
      remove=QtWidgets.QPushButton('Remove');remove.setEnabled(len(stamp)>1);remove.clicked.connect(lambda checked=False,key=key,name=name:self.remove_face(key,name));rl.addWidget(remove);target.setItemWidget(item,row)
   self.count.setText(f'{len(profiles)} of 4 faces added');self.fullcount.setText(self.count.text());self.add.setEnabled(len(profiles)<4);self.manage.setEnabled(len(profiles)<4)
   self.eyes_setting.setEnabled(ready)
   with QtCore.QSignalBlocker(self.eyes_setting):self.eyes_setting.setChecked(g.owner.presence.eyes_enabled if ready else False)
   for widget in (self.startup,self.startup_setting):
    with QtCore.QSignalBlocker(widget):widget.setChecked(startup_enabled())
  except Exception:self.count.setText('Unable to load profiles. Check logs.')
 def begin_enrollment(self,key=None,name=''):
  if self.guard.enrollment is not None:return
  self.guard.enroll_face(key,name)
 def embed_enrollment(self,dialog):
  self.embedded=dialog;self.is_preview=False
  dialog.setParent(self.pages,QtCore.Qt.WindowType.Widget);dialog.setMinimumSize(0,0)
  dialog.setMaximumSize(16777215,16777215)
  scroll=QtWidgets.QScrollArea();scroll.setWidgetResizable(True);scroll.setFrameShape(QtWidgets.QFrame.Shape.NoFrame);scroll.setWidget(dialog)
  self.embedded_scroll=scroll;self.pages.addWidget(scroll);self.pages.setCurrentWidget(scroll)
  for b in self.buttons:b.setEnabled(False)
  dialog.show()
 def finish_embedded(self):
  if self.embedded_scroll is None:return
  preview=self.is_preview;scroll=self.embedded_scroll
  self.embedded_scroll=None;self.embedded=None
  if self.preview is not None:self.preview.stop();self.preview.deleteLater();self.preview=None
  self.guard.camera_preview_active=False
  self.pages.removeWidget(scroll);scroll.takeWidget();scroll.deleteLater()
  for b in self.buttons:b.setEnabled(True)
  self.select_page(2 if preview else 1);self.snapshot=None;self.refresh()
 def remove_face(self,key,name):
  profiles,_,_=self.guard.owner.store.load()
  if len(profiles)<=1:
   QtWidgets.QMessageBox.information(self,'Required face','The last face cannot be removed. Use Replace instead.');return
  if QtWidgets.QMessageBox.question(self,'Remove face','Remove '+name+' from authorised faces?')!=QtWidgets.QMessageBox.StandardButton.Yes:return
  def remove(pin):self.guard.owner.store.save_change(pin,remove_id=key)
  try:
   if self.guard.authorize_control('Remove authorised face',on_verified=remove):
    self.guard.owner.last_seen=float('-inf');self.snapshot=None;self.refresh()
  except Exception as error:QtWidgets.QMessageBox.warning(self,'Remove face',str(error))
 def repair_shortcut(self,kind):
  try:
   recreate_shortcut(kind,Path(__file__).resolve().parents[1]/'LaptopScreenGuard.exe')
   QtWidgets.QMessageBox.information(self,'Shortcut recreated','The '+('desktop' if kind=='desktop' else 'Start Menu')+' shortcut is ready.')
  except Exception as error:QtWidgets.QMessageBox.warning(self,'Shortcut repair',str(error))
 def apply_camera(self):
  try:save_camera(self.guard.install_base,self.camera_choice.currentIndex())
  except OSError as error:QtWidgets.QMessageBox.warning(self,'Camera',str(error));return
  self.guard.detector.camera_index=self.camera_choice.currentIndex();self.reconnect_camera()
 def reconnect_camera(self):
  if self.guard.control_pin.exists() and not self.guard.authorize_control('Reconnect camera'):return
  self.guard.detector.reconnect_requested.set();self.preview_camera()
 def preview_camera(self):
  if self.embedded_scroll is not None:return
  if self.guard.control_pin.exists() and not self.guard.authorize_control('Test camera'):return
  self.guard.camera_preview_active=True;self.guard.rebuild_overlays()
  page=QtWidgets.QWidget();layout=QtWidgets.QVBoxLayout(page);title=QtWidgets.QLabel('Camera preview');title.setObjectName('title');layout.addWidget(title)
  layout.addWidget(QtWidgets.QLabel('Monitoring is paused while this camera test is open.'))
  image=QtWidgets.QLabel('Waiting for a camera frame…');image.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter);image.setMinimumHeight(180);layout.addWidget(image,1)
  close=QtWidgets.QPushButton('Done · Return to settings');close.setObjectName('primary');close.clicked.connect(self.finish_embedded);layout.addWidget(close)
  self.embedded=page;self.is_preview=True;scroll=QtWidgets.QScrollArea();scroll.setWidgetResizable(True);scroll.setWidget(page);self.embedded_scroll=scroll;self.pages.addWidget(scroll);self.pages.setCurrentWidget(scroll)
  for b in self.buttons:b.setEnabled(False)
  def refresh():
   sample=self.guard.detector.latest_frame
   if sample is None:image.setText(self.guard.detector.status);return
   import cv2
   rgb=cv2.cvtColor(sample[1],cv2.COLOR_BGR2RGB);qimage=QtGui.QImage(rgb.data,rgb.shape[1],rgb.shape[0],rgb.strides[0],QtGui.QImage.Format.Format_RGB888).copy()
   image.setPixmap(QtGui.QPixmap.fromImage(qimage).scaled(image.size(),QtCore.Qt.AspectRatioMode.KeepAspectRatio,QtCore.Qt.TransformationMode.SmoothTransformation))
  self.preview=QtCore.QTimer(self);self.preview.timeout.connect(refresh);self.preview.start(100)
 def view_logs(self):
  dialog=QtWidgets.QDialog(self);dialog.setWindowTitle('Local logs');dialog.resize(650,420);layout=QtWidgets.QVBoxLayout(dialog);text=QtWidgets.QPlainTextEdit();text.setReadOnly(True);layout.addWidget(text)
  path=self.guard.install_base/'LaptopScreenGuard.log'
  try:
   with path.open('rb') as stream:stream.seek(max(0,path.stat().st_size-200000));text.setPlainText(stream.read().decode('utf-8',errors='replace'))
  except OSError:text.setPlainText('No log file is available yet.')
  close=QtWidgets.QPushButton('Close');close.clicked.connect(dialog.accept);layout.addWidget(close);dialog.exec()
 def diagnostic_report(self):
  path,_=QtWidgets.QFileDialog.getSaveFileName(self,'Save diagnostic report','LaptopScreenGuard-Diagnostics.zip','ZIP files (*.zip)')
  if not path:return
  try:export_report(self.guard.install_base,path,self.guard.detector.status);QtWidgets.QMessageBox.information(self,'Report saved','Diagnostic report saved. Face profiles and PIN files are excluded.')
  except OSError as error:QtWidgets.QMessageBox.warning(self,'Report',str(error))
 def components(self):
  import importlib.metadata,sys
  lines=['LaptopScreenGuard 1.3.1','Python '+sys.version.split()[0]]
  for name in ('PySide6-Essentials','opencv-contrib-python','mediapipe','numpy'):
   try:lines.append(name+' '+importlib.metadata.version(name))
   except importlib.metadata.PackageNotFoundError:lines.append(name+' unavailable')
  lines+=['','Qt/PySide6: LGPLv3/GPLv3/commercial','OpenCV/MediaPipe/SFace: Apache 2.0; YuNet: MIT','Bundled licence files: runtime/Lib/site-packages and app/*.txt']
  QtWidgets.QMessageBox.information(self,'Installed components & licences','\n'.join(lines))
 def accept(self):
  if self.embedded_scroll is not None:return
  super().accept()
