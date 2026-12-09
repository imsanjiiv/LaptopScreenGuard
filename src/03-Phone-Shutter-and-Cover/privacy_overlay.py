"""Shared, scalable privacy screen. Rendering does not control detection or input."""
from pathlib import Path
from PySide6 import QtCore, QtGui, QtWidgets

EDITION_NAMES = {
    1: 'Phone Only', 2: 'Phone + Shutter', 3: 'Phone + Shutter + Cover',
    4: 'Face Only', 5: 'Face Only Multi-User',
}
SCREENS = {
    'phone': ('Phone detected.',
              'Your workspace is hidden while a phone is detected.',
              'Move the phone out of the webcam view to restore visibility.',
              'Waiting for a clear view', 'phone'),
    'camera': ('Camera view unavailable.',
               'Your workspace is hidden because the camera view is dark or unavailable.',
               'Open the shutter and restore the camera view to continue.',
               'Waiting for the camera view', 'camera'),
    'cover': ('Camera view covered or unavailable.',
              'Your workspace is hidden while the camera view cannot be used.',
              'Uncover the lens or open the shutter to restore the camera view.',
              'Waiting for a usable camera view', 'camera'),
    'face': ('Your screen is protected.',
             'Your registered face is required to restore visibility.',
             'Look at the webcam so your enrolled face can be recognized.',
             'Waiting for your registered face', 'person'),
    'multi': ('Your screen is protected.',
              'An authorized face is required to restore visibility.',
              'The screen will return when a registered person is recognized.',
              'Waiting for an authorized face', 'people'),
}


class PrivacyOverlay(QtWidgets.QWidget):
    """One overlay per display; message can change without disturbing input hooks."""
    def __init__(self, edition, reason, logo):
        super().__init__()
        self.edition = edition
        self.reason = reason
        self.logo = QtGui.QPixmap(str(Path(logo)))
        self.setAttribute(QtCore.Qt.WidgetAttribute.WA_OpaquePaintEvent)

    def set_reason(self, reason):
        if reason != self.reason:
            self.reason = reason
            self.update()

    def paintEvent(self, event):
        p = QtGui.QPainter(self)
        p.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
        p.fillRect(self.rect(), QtGui.QColor('#050608'))
        scale = min(self.width() / 1280, self.height() / 720)
        p.translate((self.width()-1280*scale)/2, (self.height()-720*scale)/2)
        p.scale(scale, scale)
        glow = QtGui.QRadialGradient(640,315,390)
        glow.setColorAt(0, QtGui.QColor('#0c1b2d'))
        glow.setColorAt(1, QtGui.QColor('#050608'))
        p.fillRect(QtCore.QRectF(0,0,1280,720),glow)
        if not self.logo.isNull():
            p.drawPixmap(32,24,42,42,self.logo)
        font = QtGui.QFont('Segoe UI'); font.setPixelSize(23); font.setBold(True)
        p.setFont(font); p.setPen(QtGui.QColor('#ffffff'))
        p.drawText(QtCore.QRectF(88,24,900,42),QtCore.Qt.AlignmentFlag.AlignVCenter,'LaptopScreenGuard')
        heading, detail, help_text, waiting, icon = SCREENS[self.reason]
        # Shield and padlock: common brand element, independent of active trigger.
        shield=QtGui.QPainterPath()
        shield.moveTo(640,136);shield.lineTo(706,166);shield.lineTo(702,222)
        shield.cubicTo(697,265,671,289,640,305)
        shield.cubicTo(609,289,583,265,578,222)
        shield.lineTo(574,166);shield.closeSubpath()
        p.setPen(QtGui.QPen(QtGui.QColor('#ff921b'),6));p.drawPath(shield)
        p.setPen(QtGui.QPen(QtGui.QColor('#ffffff'),7))
        p.drawRoundedRect(QtCore.QRectF(623,190,34,38),17,17)
        p.setPen(QtCore.Qt.PenStyle.NoPen);p.setBrush(QtGui.QColor('#ffffff'))
        p.drawRoundedRect(QtCore.QRectF(614,215,52,43),7,7)
        p.setBrush(QtGui.QColor('#0c1b2d'));p.drawEllipse(QtCore.QPointF(640,233),4,5)
        p.drawRect(QtCore.QRectF(638,233,4,10))
        # Small trigger-specific vector illustration below the shield.
        self.draw_trigger(p,icon)
        for y,size,color,text,bold in (
            (352,38,'#ffffff',heading,True),
            (414,22,'#c8cdd6',detail,False),
            (460,18,'#9ca5b3',help_text,False),
            (541,18,'#ffb465',waiting,False),
            (653,16,'#8a929e',f'Edition {self.edition:02d} · {EDITION_NAMES[self.edition]}  |  LaptopScreenGuard',False),
        ):
            font.setPixelSize(size);font.setBold(bold);p.setFont(font)
            p.setPen(QtGui.QColor(color))
            p.drawText(QtCore.QRectF(20,y,1240,48),QtCore.Qt.AlignmentFlag.AlignCenter,text)

    @staticmethod
    def draw_trigger(p,icon):
        p.save();p.setPen(QtGui.QPen(QtGui.QColor('#ffb465'),2))
        p.setBrush(QtCore.Qt.BrushStyle.NoBrush)
        if icon=='phone':
            p.drawRoundedRect(QtCore.QRectF(628,317,24,30),4,4)
            p.drawLine(636,341,644,341)
        elif icon=='camera':
            p.drawRoundedRect(QtCore.QRectF(619,319,42,26),5,5)
            p.drawEllipse(QtCore.QPointF(640,332),7,7)
            p.drawLine(616,350,664,314)
        else:
            centers=(630,650) if icon=='people' else (640,)
            for cx in centers:
                p.drawEllipse(QtCore.QPointF(cx,324),5,5)
                p.drawArc(QtCore.QRectF(cx-10,333,20,16),0,180*16)
        p.restore()
