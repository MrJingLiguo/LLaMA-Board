from PyQt5.QtWidgets import QFrame, QHBoxLayout, QVBoxLayout, QLabel
from qtawesome import icon
from app.i18n import tr


class ResourceCard(QFrame):
    """资源统计卡片：显示标题/图标 + 当前值（大号） + 平均/峰值（小号）"""

    def __init__(self, title="", icon_name="", color="#3B82F6", parent=None):
        super().__init__(parent)
        self.setObjectName("resourceCard")
        self._title = title
        self._color = color
        self._unit = "%"

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(4)

        # 标题行：图标 + 名称
        header = QHBoxLayout()
        header.setSpacing(6)
        self._icon_label = QLabel()
        self._icon_label.setFixedSize(18, 18)
        self._icon_label.setPixmap(icon(icon_name, color=color).pixmap(18, 18))
        header.addWidget(self._icon_label)
        self._title_label = QLabel(title)
        self._title_label.setObjectName("statLabel")
        self._title_label.setStyleSheet(f"font-size: 12px; color: {color}; font-weight: 500;")
        header.addWidget(self._title_label)
        header.addStretch()
        layout.addLayout(header)

        # 当前值
        self._current_label = QLabel("0.0")
        self._current_label.setObjectName("statValue")
        self._current_label.setStyleSheet("font-size: 24px; font-weight: 600; color: #1F2937;")
        layout.addWidget(self._current_label)

        # 平均/峰值行
        stats = QHBoxLayout()
        stats.setSpacing(16)
        self._avg_label = QLabel(tr("average") + ": 0.0")
        self._avg_label.setObjectName("statLabel")
        self._avg_label.setStyleSheet("font-size: 11px; color: #9CA3AF;")
        stats.addWidget(self._avg_label)
        self._peak_label = QLabel(tr("peak") + ": 0.0")
        self._peak_label.setObjectName("statLabel")
        self._peak_label.setStyleSheet("font-size: 11px; color: #9CA3AF;")
        stats.addWidget(self._peak_label)
        stats.addStretch()
        layout.addLayout(stats)

    def update_stats(self, current, avg, peak, unit="%", decimals=1):
        self._unit = unit
        self._current_label.setText(f"{current:.{decimals}f} {unit}")
        self._avg_label.setText(f"{tr('average')}: {avg:.{decimals}f}{unit}")
        self._peak_label.setText(f"{tr('peak')}: {peak:.{decimals}f}{unit}")
