from PyQt5.QtWidgets import (QFrame, QVBoxLayout, QHBoxLayout, QLabel,
                              QScrollArea, QPushButton, QWidget, QApplication)
from PyQt5.QtCore import Qt, pyqtSignal, QSize
from PyQt5.QtGui import QCursor
from qtawesome import icon

from app.i18n import tr


class NavigationSidebar(QFrame):
    config_selected = pyqtSignal(str)  # config_id
    open_settings = pyqtSignal()
    add_config = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("sidebar")
        self.setFixedWidth(260)

        self._items = {}  # config_id -> NavListItem

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # 标题栏
        header = QWidget()
        header.setObjectName("sidebarHeader")
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(16, 16, 12, 12)
        header_layout.setSpacing(8)

        self._title_label = QLabel(tr("all_configs"))
        self._title_label.setObjectName("sidebarTitle")
        header_layout.addWidget(self._title_label, stretch=1)

        self._add_btn = QPushButton()
        self._add_btn.setObjectName("iconBtn")
        self._add_btn.setFixedSize(32, 32)
        self._add_btn.setIcon(icon("fa.plus", color="#3B82F6"))
        self._add_btn.setCursor(QCursor(Qt.PointingHandCursor))
        self._add_btn.setToolTip(tr("new_config"))
        self._add_btn.clicked.connect(self.add_config.emit)
        header_layout.addWidget(self._add_btn)

        layout.addWidget(header)

        # 配置列表区域（可滚动）
        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self._scroll.setObjectName("sidebarScroll")

        self._list_container = QWidget()
        self._list_layout = QVBoxLayout(self._list_container)
        self._list_layout.setContentsMargins(8, 0, 8, 8)
        self._list_layout.setSpacing(4)
        self._list_layout.addStretch()

        self._scroll.setWidget(self._list_container)
        layout.addWidget(self._scroll, stretch=1)

        # 底部设置按钮
        bottom = QWidget()
        bottom_layout = QHBoxLayout(bottom)
        bottom_layout.setContentsMargins(16, 8, 12, 16)

        self._settings_btn = QPushButton()
        self._settings_btn.setObjectName("ghostBtn")
        self._settings_btn.setFixedHeight(36)
        self._settings_btn.setCursor(QCursor(Qt.PointingHandCursor))
        settings_icon = icon("fa.cog", color="#6B7280")
        self._settings_btn.setIcon(settings_icon)
        self._settings_btn.setText(f"  {tr('settings')}")
        self._settings_btn.clicked.connect(self.open_settings.emit)
        bottom_layout.addWidget(self._settings_btn)

        layout.addWidget(bottom)

    def refresh(self, configs, running_ids):
        """刷新列表，更新状态"""
        # 清除旧项
        for item in self._items.values():
            self._list_layout.removeWidget(item)
            item.deleteLater()
        self._items.clear()

        # 移除 stretch
        while self._list_layout.count():
            child = self._list_layout.takeAt(0)

        # 添加新项
        from app.constants import ConfigStatus
        from ui.components.nav_list_item import NavListItem

        for config in configs:
            status = ConfigStatus.RUNNING if config.id in running_ids else ConfigStatus.STOPPED
            item = NavListItem(config.id, config.name, status)
            item.clicked.connect(self._on_item_clicked)
            self._list_layout.addWidget(item)
            self._items[config.id] = item

        self._list_layout.addStretch()

        # 更新标题计数
        self._title_label.setText(tr("all_configs") + f" ({len(configs)})")

        # 恢复选中状态
        self._update_selection()

    def select_config(self, config_id):
        for cid, item in self._items.items():
            item.set_selected(cid == config_id)

    def _on_item_clicked(self, config_id):
        self.config_selected.emit(config_id)
        self.select_config(config_id)

    def _update_selection(self):
        pass
