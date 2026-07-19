from PyQt5.QtWidgets import QWidget, QHBoxLayout, QLabel, QApplication
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QPainter, QColor
from app.constants import ConfigStatus
from app.i18n import tr


class StatusDot(QLabel):
    """彩色圆点指示器"""

    def __init__(self, status=ConfigStatus.STOPPED, parent=None):
        super().__init__(parent)
        self._status = status
        self.setFixedSize(8, 8)

    def set_status(self, status):
        self._status = status
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        color = QColor("#22C55E") if self._status == ConfigStatus.RUNNING else QColor("#9CA3AF")
        painter.setBrush(color)
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(0, 0, self.width(), self.height())
        painter.end()


class StatusBadge(QWidget):
    """状态标签：圆点 + 文字"""

    def __init__(self, status=ConfigStatus.STOPPED, parent=None):
        super().__init__(parent)
        self._status = status
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)
        self._dot = StatusDot(status)
        self._label = QLabel(tr("stopped"))
        self._label.setStyleSheet("font-size: 12px; color: #6B7280;")
        layout.addWidget(self._dot)
        layout.addWidget(self._label)

    def set_status(self, status):
        self._status = status
        self._dot.set_status(status)
        self._label.setText(tr("running") if status == ConfigStatus.RUNNING else tr("stopped"))
