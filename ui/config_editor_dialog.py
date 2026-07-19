from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QLineEdit, QTabWidget, QScrollArea,
                             QFileDialog, QApplication)
from PyQt5.QtCore import Qt, pyqtSignal, QTimer, QPropertyAnimation, QEasingCurve
from PyQt5.QtGui import QCursor
from qtawesome import icon

from app.i18n import tr
from app.constants import ParamTab
from models.config_model import ConfigModel
from models.param_definition import ParamRegistry
from services.command_builder import CommandBuilder
from ui.components.param_row import ParamRow
from ui.components.command_preview import CommandPreview
from ui.components.toggle_switch import ToggleSwitch


class ConfigEditorDialog(QWidget):
    config_saved = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("slidePanel")
        self.setAttribute(Qt.WA_StyledBackground, True)  # 让 QSS 背景色生效
        self.setAutoFillBackground(True)
        self._config = None
        self._param_rows = {}
        self._current_tab = ParamTab.MODEL

        self.setFixedWidth(640)
        self.setMinimumHeight(400)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        # 标题栏
        header = QHBoxLayout()
        header.setContentsMargins(0, 0, 0, 0)

        title = QLabel(tr("config_editor"))
        title.setObjectName("panelTitle")
        title.setStyleSheet("font-size: 18px; font-weight: 600; color: #1F2937;")
        header.addWidget(title, stretch=1)

        close_btn = QPushButton()
        close_btn.setObjectName("iconBtn")
        close_btn.setFixedSize(32, 32)
        close_btn.setIcon(icon("fa.times", color="#6B7280"))
        close_btn.setCursor(QCursor(Qt.PointingHandCursor))
        close_btn.clicked.connect(self._on_close)
        header.addWidget(close_btn)

        layout.addLayout(header)

        # 配置名称
        name_label = QLabel(tr("config_name"))
        name_label.setObjectName("sectionDesc")
        name_label.setStyleSheet("font-size: 12px; color: #6B7280;")
        layout.addWidget(name_label)

        self._name_input = QLineEdit()
        self._name_input.setPlaceholderText(tr("config_name_placeholder"))
        self._name_input.setFixedHeight(38)
        layout.addWidget(self._name_input)

        # 可执行文件选择
        exe_label = QLabel(tr("select_executable"))
        exe_label.setObjectName("sectionDesc")
        exe_label.setStyleSheet("font-size: 12px; color: #6B7280;")
        layout.addWidget(exe_label)

        exe_row = QHBoxLayout()
        exe_row.setSpacing(8)

        self._exe_input = QLineEdit()
        self._exe_input.setPlaceholderText(tr("exec_path_placeholder"))
        self._exe_input.setFixedHeight(38)
        exe_row.addWidget(self._exe_input, stretch=1)

        self._exe_browse_btn = QPushButton()
        self._exe_browse_btn.setObjectName("successBtn")
        self._exe_browse_btn.setFixedHeight(38)
        self._exe_browse_btn.setCursor(QCursor(Qt.PointingHandCursor))
        self._exe_browse_btn.setIcon(icon("fa.folder-open", color="white"))
        self._exe_browse_btn.setText(f"  {tr('select_file')}")
        self._exe_browse_btn.clicked.connect(self._browse_executable)
        exe_row.addWidget(self._exe_browse_btn)

        layout.addLayout(exe_row)

        # 启动前命令
        pre_cmd_label = QLabel(tr("pre_command"))
        pre_cmd_label.setObjectName("sectionDesc")
        pre_cmd_label.setStyleSheet("font-size: 12px; color: #6B7280;")
        layout.addWidget(pre_cmd_label)

        pre_desc = QLabel(tr("pre_command_desc"))
        pre_desc.setObjectName("sectionDesc")
        pre_desc.setStyleSheet("font-size: 11px; color: #9CA3AF;")
        layout.addWidget(pre_desc)

        pre_row = QHBoxLayout()
        pre_row.setSpacing(8)
        self._pre_cmd_switch = ToggleSwitch()
        pre_row.addWidget(self._pre_cmd_switch)
        self._pre_cmd_input = QLineEdit()
        self._pre_cmd_input.setPlaceholderText("...")
        self._pre_cmd_input.setFixedHeight(36)
        self._pre_cmd_input.setEnabled(False)
        pre_row.addWidget(self._pre_cmd_input, stretch=1)
        layout.addLayout(pre_row)

        self._pre_cmd_switch.toggled.connect(self._pre_cmd_input.setEnabled)

        # 命令预览
        self._cmd_preview = CommandPreview()
        layout.addWidget(self._cmd_preview)

        # 分隔线
        sep = QLabel("")
        sep.setFixedHeight(1)
        sep.setStyleSheet("background-color: #E5E7EB;")
        layout.addWidget(sep)

        # 标签页
        self._tab_widget = QTabWidget()
        self._tab_widget.setObjectName("paramTabs")

        tab_names = [
            (ParamTab.MODEL, "fa.cube", tr("tab_model")),
            (ParamTab.GPU, "fa.desktop", tr("tab_gpu")),
            (ParamTab.CONTEXT, "fa.expand", tr("tab_context")),
            (ParamTab.BATCH, "fa.layer-group", tr("tab_batch")),
            (ParamTab.SERVER, "fa.server", tr("tab_server")),
            (ParamTab.LOG, "fa.file-alt", tr("tab_log")),
            (ParamTab.ADVANCED, "fa.cogs", tr("tab_advanced")),
        ]

        for tab_enum, ico_name, tab_label in tab_names:
            tab_page = QScrollArea()
            tab_page.setWidgetResizable(True)
            tab_page.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
            tab_page.setFrameShape(QScrollArea.NoFrame)

            tab_content = QWidget()
            tab_layout = QVBoxLayout(tab_content)
            tab_layout.setContentsMargins(8, 12, 8, 20)
            tab_layout.setSpacing(12)

            tab_page.setWidget(tab_content)
            tab_layout.addStretch()
            self._tab_widget.addTab(tab_page, tab_label)

        self._tab_widget.currentChanged.connect(self._on_tab_changed)
        layout.addWidget(self._tab_widget, stretch=1)

        # 底部操作栏
        bottom = QHBoxLayout()
        bottom.setSpacing(12)

        self._new_config_btn = QPushButton()
        self._new_config_btn.setObjectName("linkBtn")
        self._new_config_btn.setCursor(QCursor(Qt.PointingHandCursor))
        self._new_config_btn.setText(tr("new_config"))
        self._new_config_btn.setStyleSheet(
            "QPushButton { background: transparent; border: none; color: #3B82F6; "
            "font-size: 12px; padding: 4px; } "
            "QPushButton:hover { text-decoration: underline; }"
        )
        self._new_config_btn.clicked.connect(self._new_config)
        bottom.addWidget(self._new_config_btn)

        bottom.addStretch()

        cancel_btn = QPushButton(tr("cancel"))
        cancel_btn.setObjectName("ghostBtn")
        cancel_btn.setFixedHeight(38)
        cancel_btn.setCursor(QCursor(Qt.PointingHandCursor))
        cancel_btn.clicked.connect(self._on_close)
        bottom.addWidget(cancel_btn)

        self._save_btn = QPushButton()
        self._save_btn.setObjectName("primaryBtn")
        self._save_btn.setFixedHeight(38)
        self._save_btn.setCursor(QCursor(Qt.PointingHandCursor))
        self._save_btn.setIcon(icon("fa.save", color="white"))
        self._save_btn.setText(f"  {tr('save')}")
        self._save_btn.clicked.connect(self._save)
        bottom.addWidget(self._save_btn)

        layout.addLayout(bottom)

        # 初始化所有标签页的参数行
        self._init_param_tabs()

    def _init_param_tabs(self):
        """初始化所有标签页的参数行"""
        registry = ParamRegistry.instance()
        for tab_enum in ParamTab:
            params = registry.get_params_by_tab(tab_enum)
            tab_index = list(ParamTab).index(tab_enum)
            scroll_area = self._tab_widget.widget(tab_index)
            tab_content = scroll_area.widget()
            tab_layout = tab_content.layout()

            for param_def in params:
                row = ParamRow(param_def)
                row.value_changed.connect(self._on_param_value_changed)
                tab_layout.addWidget(row)

                self._param_rows[param_def.key] = row
            tab_layout.setContentsMargins(11, 11, 11, 40)

            tab_layout.addStretch()

    def load_config(self, config):
        """加载配置到编辑器"""
        self._config = config
        self._name_input.setText(config.name)
        self._exe_input.setText(config.executable_path)
        self._pre_cmd_input.setText(config.pre_command)
        self._pre_cmd_switch.setChecked(config.pre_command_enabled)

        # 加载参数值
        for key, value in config.params.items():
            row = self._param_rows.get(key)
            if row:
                row.set_value(value)

        # 清除其他未设置的参数
        for key, row in self._param_rows.items():
            if key not in config.params:
                row._checkbox.setChecked(False)

        self._update_command_preview()

    def _on_param_value_changed(self, key, value):
        QTimer.singleShot(100, self._update_command_preview)

    def _update_command_preview(self):
        """更新命令预览"""
        if not self._config:
            return
        # 构建临时配置
        temp_config = ConfigModel()
        temp_config.name = self._name_input.text()
        temp_config.executable_path = self._exe_input.text()
        temp_config.pre_command = self._pre_cmd_input.text()
        temp_config.pre_command_enabled = self._pre_cmd_switch.isChecked()

        params = {}
        for key, row in self._param_rows.items():
            if row.is_enabled():
                params[key] = row.get_value()
        temp_config.params = params

        command = CommandBuilder.build(temp_config)
        self._cmd_preview.set_command(command, len(params))

    def _on_tab_changed(self, index):
        pass

    def _browse_executable(self):
        path, _ = QFileDialog.getOpenFileName(
            self, tr("select_file"), self._exe_input.text(),
            "Executable (*.exe);;All Files (*)"
        )
        if path:
            self._exe_input.setText(path)
            self._update_command_preview()

    def _save(self):
        if not self._config:
            return

        self._config.name = self._name_input.text() or self._config.name
        self._config.executable_path = self._exe_input.text()
        self._config.pre_command = self._pre_cmd_input.text()
        self._config.pre_command_enabled = self._pre_cmd_switch.isChecked()

        params = {}
        for key, row in self._param_rows.items():
            if row.is_enabled():
                val = row.get_value()
                if val is not None:
                    params[key] = str(val) if not isinstance(val, (int, float)) else val
        self._config.params = params

        from datetime import datetime
        self._config.updated_at = datetime.now().strftime("%Y/%m/%d")

        self.config_saved.emit()
        self.hide()

    def _new_config(self):
        """新建配置"""
        self._config = ConfigModel()
        self.load_config(self._config)
        self._name_input.clear()

    def _on_close(self):
        self.hide()

    def show_editor(self, config=None):
        """显示编辑器，可选加载配置"""
        if config:
            self.load_config(config)
        else:
            self._new_config()
        self.show()
