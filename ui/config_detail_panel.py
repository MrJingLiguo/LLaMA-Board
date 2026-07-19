from PyQt5.QtWidgets import (QScrollArea, QWidget, QVBoxLayout, QHBoxLayout,
                              QLabel, QPushButton, QTextEdit, QApplication)
from PyQt5.QtCore import Qt, pyqtSignal, QTimer
from PyQt5.QtGui import QCursor, QFont, QTextCursor
from qtawesome import icon

from app.i18n import tr
from app.constants import ConfigStatus
from ui.components.status_badge import StatusBadge
from ui.components.resource_chart import ResourceChart
from ui.components.resource_card import ResourceCard


class ConfigDetailPanel(QScrollArea):
    start_requested = pyqtSignal(str)
    stop_requested = pyqtSignal(str)
    edit_requested = pyqtSignal(str)
    copy_requested = pyqtSignal(str)
    delete_requested = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.setFrameShape(QScrollArea.NoFrame)

        self._config = None
        self._is_running = False
        self._auto_scroll = True

        # 主容器
        self._container = QWidget()
        self._layout = QVBoxLayout(self._container)
        self._layout.setContentsMargins(24, 24, 24, 24)
        self._layout.setSpacing(16)
        self._layout.addStretch()
        self.setWidget(self._container)

    def show_config(self, config, is_running=False, pid=None, wrapper=None):
        """显示配置详情"""
        self._config = config
        self._is_running = is_running

        # 清空布局
        self._clear_layout()
        layout = self._layout

        if is_running:
            self._build_running_view(layout, config, pid, wrapper)
        else:
            self._build_stopped_view(layout, config)

        layout.addStretch()

    def _clear_layout(self):
        """清空所有子控件"""
        while self._layout.count():
            item = self._layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
            elif item.layout():
                while item.layout().count():
                    sub = item.layout().takeAt(0)
                    if sub.widget():
                        sub.widget().deleteLater()

    def _build_stopped_view(self, layout, config):
        """已停止状态视图"""
        status = ConfigStatus.STOPPED

        # 标题行：名称 + 状态
        header = QWidget()
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(12)

        self._name_label = QLabel(config.name)
        self._name_label.setObjectName("configTitle")
        self._name_label.setStyleSheet("font-size: 20px; font-weight: 600; color: #1F2937;")
        header_layout.addWidget(self._name_label, stretch=1)

        self._status_badge = StatusBadge(status)
        header_layout.addWidget(self._status_badge)

        # 操作按钮
        self._edit_btn = self._create_icon_button("fa.edit", "#6B7280", tr("edit"))
        self._edit_btn.clicked.connect(lambda: self.edit_requested.emit(config.id))
        header_layout.addWidget(self._edit_btn)

        self._copy_btn = self._create_icon_button("fa.copy", "#6B7280", tr("copy"))
        self._copy_btn.clicked.connect(lambda: self.copy_requested.emit(config.id))
        header_layout.addWidget(self._copy_btn)

        self._delete_btn = self._create_icon_button("fa5s.trash-alt", "#EF4444", tr("delete"))
        self._delete_btn.clicked.connect(lambda: self.delete_requested.emit(config.id))
        header_layout.addWidget(self._delete_btn)

        layout.addWidget(header)

        # 启动按钮
        self._start_btn = QPushButton()
        self._start_btn.setObjectName("successBtn")
        self._start_btn.setFixedHeight(42)
        self._start_btn.setCursor(QCursor(Qt.PointingHandCursor))
        self._start_btn.setIcon(icon("fa.play", color="white"))
        self._start_btn.setText(f"  {tr('start')}")
        self._start_btn.clicked.connect(lambda: self.start_requested.emit(config.id))
        layout.addWidget(self._start_btn)

        # 参数摘要
        param_count = config.get_enabled_count()
        info_label = QLabel(tr("enabled_params", n=param_count))
        info_label.setObjectName("sectionDesc")
        info_label.setStyleSheet("font-size: 12px; color: #9CA3AF;")
        layout.addWidget(info_label)

        date_label = QLabel(config.updated_at)
        date_label.setObjectName("sectionDesc")
        date_label.setStyleSheet("font-size: 12px; color: #9CA3AF;")
        layout.addWidget(date_label)

        # 参数列表
        if config.params:
            sep = QLabel("")
            sep.setFixedHeight(1)
            sep.setStyleSheet("background-color: #E5E7EB;")
            sep.setObjectName("separator")
            layout.addWidget(sep)

            param_title = QLabel(tr("param_summary"))
            param_title.setObjectName("sectionTitle")
            param_title.setStyleSheet("font-size: 14px; font-weight: 500; color: #374151;")
            layout.addWidget(param_title)

            for key, value in config.params.items():
                row = QWidget()
                row_layout = QHBoxLayout(row)
                row_layout.setContentsMargins(8, 4, 8, 4)
                row_layout.setSpacing(8)

                key_label = QLabel(key)
                key_label.setFixedWidth(80)
                key_label.setStyleSheet(
                    "font-family: 'Consolas', monospace; font-size: 12px; color: #6B7280;"
                )
                row_layout.addWidget(key_label)

                val_label = QLabel(str(value))
                val_label.setStyleSheet("font-size: 12px; color: #1F2937;")
                val_label.setWordWrap(True)
                row_layout.addWidget(val_label, stretch=1)

                layout.addWidget(row)

        # 空状态
        if not config.params:
            empty_label = QLabel(tr("click_to_add"))
            empty_label.setAlignment(Qt.AlignCenter)
            empty_label.setStyleSheet("font-size: 13px; color: #9CA3AF; padding: 40px;")
            layout.addWidget(empty_label)

    def _build_running_view(self, layout, config, pid=None, wrapper=None):
        """运行中状态视图"""
        status = ConfigStatus.RUNNING

        # 标题行
        header = QWidget()
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(12)

        name_label = QLabel(config.name)
        name_label.setObjectName("configTitle")
        name_label.setStyleSheet("font-size: 20px; font-weight: 600; color: #1F2937;")
        header_layout.addWidget(name_label, stretch=1)

        badge = StatusBadge(status)
        header_layout.addWidget(badge)

        # 提示文字
        hint = QLabel(tr("stop_before_edit"))
        hint.setObjectName("sectionDesc")
        hint.setStyleSheet("font-size: 12px; color: #F59E0B;")
        header_layout.addWidget(hint)

        layout.addWidget(header)

        # 操作按钮行
        btn_row = QHBoxLayout()
        btn_row.setSpacing(12)

        stop_btn = QPushButton()
        stop_btn.setObjectName("dangerBtn")
        stop_btn.setFixedHeight(38)
        stop_btn.setCursor(QCursor(Qt.PointingHandCursor))
        stop_btn.setIcon(icon("fa.stop", color="white"))
        stop_btn.setText(f"  {tr('stop')}")
        stop_btn.clicked.connect(lambda: self.stop_requested.emit(config.id))
        btn_row.addWidget(stop_btn)

        trend_btn = QPushButton()
        trend_btn.setObjectName("primaryBtn")
        trend_btn.setFixedHeight(38)
        trend_btn.setCursor(QCursor(Qt.PointingHandCursor))
        trend_btn.setIcon(icon("fa5s.chart-line", color="white"))
        trend_btn.setText(f"  {tr('trend')}")
        btn_row.addWidget(trend_btn)

        btn_row.addStretch()
        layout.addLayout(btn_row)

        # 信息行
        param_count = config.get_enabled_count()
        info_text = f"{tr('enabled_params', n=param_count)}"
        if pid:
            info_text += f"  |  PID: {pid}"
        info_text += f"  |  {config.updated_at}"

        info_label = QLabel(info_text)
        info_label.setStyleSheet("font-size: 12px; color: #6B7280;")
        layout.addWidget(info_label)

        # 资源趋势图
        sep1 = QLabel("")
        sep1.setFixedHeight(1)
        sep1.setStyleSheet("background-color: #E5E7EB;")
        sep1.setObjectName("separator")
        layout.addWidget(sep1)

        trend_title = QLabel(tr("resource_trend"))
        trend_title.setObjectName("sectionTitle")
        trend_title.setStyleSheet("font-size: 14px; font-weight: 500; color: #374151;")
        layout.addWidget(trend_title)

        self._chart = ResourceChart()
        if wrapper:
            self._chart.update_data(wrapper.resource_history)
        layout.addWidget(self._chart)

        # 资源统计卡片
        cards_row = QWidget()
        cards_layout = QHBoxLayout(cards_row)
        cards_layout.setContentsMargins(0, 0, 0, 0)
        cards_layout.setSpacing(12)

        self._cpu_card = ResourceCard(tr("cpu"), "fa.microchip", "#3B82F6")
        self._gpu_card = ResourceCard(tr("gpu"), "fa.desktop", "#22C55E")
        self._mem_card = ResourceCard(tr("memory"), "fa5s.memory", "#A855F7")
        self._vram_card = ResourceCard(tr("vram"), "fa.server", "#F59E0B")

        cards_layout.addWidget(self._cpu_card)
        cards_layout.addWidget(self._gpu_card)
        cards_layout.addWidget(self._mem_card)
        cards_layout.addWidget(self._vram_card)

        layout.addWidget(cards_row)

        # 初始化卡片数据
        if wrapper:
            self._update_cards(wrapper.resource_history)

        # 实时日志
        sep2 = QLabel("")
        sep2.setFixedHeight(1)
        sep2.setStyleSheet("background-color: #E5E7EB;")
        sep2.setObjectName("separator")
        layout.addWidget(sep2)

        log_header = QHBoxLayout()
        log_title = QLabel(tr("realtime_log"))
        log_title.setObjectName("sectionTitle")
        log_title.setStyleSheet("font-size: 14px; font-weight: 500; color: #374151;")
        log_header.addWidget(log_title, stretch=1)

        self._bottom_btn = QPushButton(tr("keep_bottom"))
        self._bottom_btn.setObjectName("ghostBtn")
        self._bottom_btn.setFixedHeight(28)
        self._bottom_btn.setCursor(QCursor(Qt.PointingHandCursor))
        self._bottom_btn.setIcon(icon("fa5s.arrow-down", color="#3B82F6"))
        self._bottom_btn.clicked.connect(self._scroll_to_bottom)
        log_header.addWidget(self._bottom_btn)

        layout.addLayout(log_header)

        self._log_viewer = QTextEdit()
        self._log_viewer.setObjectName("logViewer")
        self._log_viewer.setReadOnly(True)
        self._log_viewer.setFont(QFont("Consolas", 10))
        self._log_viewer.setMinimumHeight(200)
        layout.addWidget(self._log_viewer)

    def _update_cards(self, history):
        """更新资源统计卡片"""
        if not hasattr(self, '_cpu_card') or not hasattr(self, '_mem_card'):
            return
        cpu_stats = history.get_stats("cpu_percent")
        self._cpu_card.update_stats(cpu_stats["current"], cpu_stats["avg"], cpu_stats["peak"], "%")

        gpu_stats = history.get_stats("gpu_utilization")
        if gpu_stats["current"] >= 0:
            self._gpu_card.update_stats(gpu_stats["current"], gpu_stats["avg"], gpu_stats["peak"], "%")

        mem_stats = history.get_stats("memory_used")
        if mem_stats["current"] > 0 and mem_stats["peak"] > 0:
            div = 1024 ** 3  # GB
            self._mem_card.update_stats(
                mem_stats["current"] / div,
                mem_stats["avg"] / div,
                mem_stats["peak"] / div,
                "GB", decimals=2
            )

        vram_stats = history.get_stats("vram_used")
        if vram_stats["current"] > 0 and vram_stats["peak"] > 0:
            div = 1024 ** 3
            self._vram_card.update_stats(
                vram_stats["current"] / div,
                vram_stats["avg"] / div,
                vram_stats["peak"] / div,
                "GB", decimals=2
            )

    def update_running_data(self, sample, wrapper=None):
        """更新运行中的实时数据"""
        if wrapper and hasattr(self, '_chart') and hasattr(self, '_mem_card'):
            self._chart.update_data(wrapper.resource_history)
            self._update_cards(wrapper.resource_history)

    def append_log(self, line):
        """追加日志行"""
        if hasattr(self, '_log_viewer'):
            self._log_viewer.append(line)
            if self._auto_scroll:
                self._scroll_to_bottom()

    def _scroll_to_bottom(self):
        """滚动到底部"""
        if hasattr(self, '_log_viewer'):
            cursor = self._log_viewer.textCursor()
            cursor.movePosition(QTextCursor.End)
            self._log_viewer.setTextCursor(cursor)
            self._log_viewer.ensureCursorVisible()

    @staticmethod
    def _create_icon_button(icon_name, color, tooltip):
        btn = QPushButton()
        btn.setObjectName("iconBtn")
        btn.setFixedSize(36, 36)
        btn.setCursor(QCursor(Qt.PointingHandCursor))
        btn.setIcon(icon(icon_name, color=color))
        btn.setToolTip(tooltip)
        return btn
