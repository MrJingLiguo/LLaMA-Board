from PyQt5.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QCursor
from qtawesome import icon
from app.constants import ConfigStatus
from ui.components.status_badge import StatusBadge


class NavListItem(QFrame):
    clicked = pyqtSignal(str)  # config_id
    _selected = False

    def __init__(self, config_id="", name="", status=ConfigStatus.STOPPED, parent=None):
        super().__init__(parent)
        self.config_id = config_id
        self.setObjectName("nav_item")
        self.setFixedHeight(100)
        self.setCursor(QCursor(Qt.PointingHandCursor))

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(10)

        # 图标
        self._icon = QLabel()
        self._icon.setFixedSize(24, 24)
        self._icon.setPixmap(icon("fa.cube", color="#6B7280").pixmap(24, 24))
        layout.addWidget(self._icon)

        # 右侧：名称 + 状态
        right = QWidget()
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(2)
        self._name_label = QLabel(name)
        self._name_label.setStyleSheet("font-size: 13px; font-weight: 500; color: #1F2937;")
        self._status_badge = StatusBadge(status)
        right_layout.addWidget(self._name_label)
        right_layout.addWidget(self._status_badge)
        layout.addWidget(right, stretch=1)

    def set_name(self, name):
        self._name_label.setText(name)

    def set_status(self, status):
        self._status_badge.set_status(status)

    def set_selected(self, selected):
        self._selected = selected
        self.setProperty("selected", "true" if selected else "false")
        self.style().unpolish(self)
        self.style().polish(self)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.clicked.emit(self.config_id)
        super().mousePressEvent(event)
