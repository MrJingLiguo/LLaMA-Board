from PyQt5.QtWidgets import QAbstractButton, QStyle
from PyQt5.QtCore import Qt, QSize, QRect
from PyQt5.QtGui import QPainter, QColor, QPen


class ToggleSwitch(QAbstractButton):
    """仿 iOS 风格的开关控件"""

    def __init__(self, parent=None, width=44, height=22):
        super().__init__(parent)
        self.setCheckable(True)
        self.setFixedSize(width, height)
        self._handle_radius = height // 2 - 2
        self.setCursor(Qt.PointingHandCursor)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(Qt.NoPen)

        # 轨道
        track_color = QColor("#3B82F6") if self.isChecked() else QColor("#D1D5DB")
        painter.setBrush(track_color)
        painter.drawRoundedRect(0, 0, self.width(), self.height(), self.height() // 2, self.height() // 2)

        # 手柄
        handle_x = self.width() - self.height() + 2 if self.isChecked() else 2
        painter.setBrush(QColor("#FFFFFF"))
        painter.drawEllipse(handle_x, 2, self._handle_radius * 2, self._handle_radius * 2)

        painter.end()

    def mouseReleaseEvent(self, event):
        super().mouseReleaseEvent(event)
        # toggled 信号由 QAbstractButton 自动发射
