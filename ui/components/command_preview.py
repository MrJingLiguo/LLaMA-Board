from PyQt5.QtWidgets import QFrame, QHBoxLayout, QVBoxLayout, QLabel, QPushButton, QApplication
from PyQt5.QtCore import Qt, pyqtSignal, QTimer
from PyQt5.QtGui import QCursor
from qtawesome import icon
from app.i18n import tr


class CommandPreview(QFrame):
    """命令预览区域：命令文本 + 复制按钮 + 已启用参数计数标签"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("commandPreview")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        # 标题行：标题 + 参数计数
        header = QHBoxLayout()
        header.setSpacing(8)
        title = QLabel(tr("command_preview"))
        title.setObjectName("sectionTitle")
        header.addWidget(title, stretch=1)
        self._count_badge = QLabel(tr("enabled_params", n=0))
        self._count_badge.setObjectName("countBadge")
        self._count_badge.setFixedHeight(22)
        header.addWidget(self._count_badge)
        layout.addLayout(header)

        # 命令显示区
        cmd_container = QFrame()
        cmd_container.setObjectName("cmdContainer")
        cmd_layout = QHBoxLayout(cmd_container)
        cmd_layout.setContentsMargins(12, 8, 12, 8)

        label = QLabel(tr("service_command"))
        label.setObjectName("cmdLabel")
        label.setFixedWidth(80)
        cmd_layout.addWidget(label)

        self._cmd_text = QLabel("llama-server")
        self._cmd_text.setObjectName("cmdText")
        self._cmd_text.setWordWrap(True)
        self._cmd_text.setTextInteractionFlags(Qt.TextSelectableByMouse)
        cmd_layout.addWidget(self._cmd_text, stretch=1)

        self._copy_btn = QPushButton()
        self._copy_btn.setFixedSize(32, 32)
        self._copy_btn.setIcon(icon("fa.copy", color="#6B7280"))
        self._copy_btn.setCursor(QCursor(Qt.PointingHandCursor))
        self._copy_btn.setToolTip(tr("copy"))
        self._copy_btn.clicked.connect(self._copy_to_clipboard)
        cmd_layout.addWidget(self._copy_btn)

        layout.addWidget(cmd_container)

    def set_command(self, command, param_count=0):
        self._cmd_text.setText(command)
        self._count_badge.setText(tr("enabled_params", n=param_count))

    def _copy_to_clipboard(self):
        clipboard = QApplication.clipboard()
        clipboard.setText(self._cmd_text.text())
        self._copy_btn.setIcon(icon("fa.check", color="#22C55E"))
        # 2秒后恢复图标
        QTimer.singleShot(2000, lambda: self._copy_btn.setIcon(icon("fa.copy", color="#6B7280")))
