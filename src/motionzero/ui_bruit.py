"""Logo « tu fais trop de bruit » : rouge, clignotant, au bord gauche de l'écran, traversé par les clics."""
from PySide6.QtCore import QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QGuiApplication, QPainter, QPen, QPolygonF
from PySide6.QtWidgets import QWidget

from .ui_boutons import apply_overlay_style

SIZE = 96
BLINK_MS = 300
SHOW_TICKS = 8            # 2,4 s après le dernier bruit trop fort


class NoiseAlert(QWidget):
    def __init__(self):
        super().__init__(None, Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint
                         | Qt.WindowType.Tool | Qt.WindowType.WindowTransparentForInput
                         | Qt.WindowType.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        area = QGuiApplication.primaryScreen().availableGeometry()
        self.setGeometry(area.left() + 12, area.center().y() - SIZE // 2, SIZE, SIZE)
        self.visible_in_captures = True
        self.ticks, self.lit = 0, True
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.step)

    def showEvent(self, event):
        super().showEvent(event)
        apply_overlay_style(self, click_through=True, in_captures=self.visible_in_captures)

    def flash(self):
        """Trop fort : montre le logo, ou prolonge son affichage."""
        self.ticks = SHOW_TICKS
        if not self.timer.isActive():
            self.lit = True
            self.timer.start(BLINK_MS)
            self.show()

    def stop(self):
        self.timer.stop()
        self.ticks = 0
        self.hide()

    def step(self):
        self.ticks -= 1
        if self.ticks <= 0:
            self.stop()
            return
        self.lit = not self.lit
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(0xD7, 0x19, 0x21, 240 if self.lit else 70))
        p.drawEllipse(QRectF(2, 2, SIZE - 4, SIZE - 4))
        white = QColor(255, 255, 255, 255 if self.lit else 90)
        p.setBrush(white)
        p.drawPolygon(QPolygonF([QPointF(x, y) for x, y in
                                 ((22, 38), (34, 38), (50, 24), (50, 72), (34, 58), (22, 58))]))
        p.setPen(QPen(white, 5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        p.setBrush(Qt.BrushStyle.NoBrush)
        for r in (12, 24):                                     # les ondes du son
            p.drawArc(QRectF(52 - r, 48 - r, 2 * r, 2 * r), -45 * 16, 90 * 16)
