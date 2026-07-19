from PyQt5.QtWidgets import (QWidget, QHBoxLayout, QCheckBox, QLabel, QLineEdit,
                              QSpinBox, QDoubleSpinBox, QComboBox, QToolButton,
                              QFileDialog, QSizePolicy)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QCursor
from qtawesome import icon
from app.constants import ParamType
from models.param_definition import ParamDefinition
from app.i18n import tr


class ParamRow(QWidget):
    """参数行组件：复选框 + 参数名 + 说明 + 输入控件 + 帮助按钮"""

    value_changed = pyqtSignal(str, object)  # key, value
    enabled_changed = pyqtSignal(str, bool)   # key, enabled

    def __init__(self, param_def, value=None, parent=None):
        super().__init__(parent)

        self.param_def = param_def
        self._enabled = value is not None

        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(8)


        # 复选框
        self._checkbox = QCheckBox()
        self._checkbox.setChecked(self._enabled)
        self._checkbox.stateChanged.connect(self._on_check_changed)
        layout.addWidget(self._checkbox)

        # 参数名
        self._key_label = QLabel(param_def.key)
        self._key_label.setMinimumWidth(60)
        self._key_label.setStyleSheet("font-family: 'Consolas', monospace; font-size: 12px; color: #374151;")
        layout.addWidget(self._key_label)

        # 说明
        self._desc_label = QLabel(param_def.get_desc())
        self._desc_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        self._desc_label.setMinimumWidth(40)
        self._desc_label.setWordWrap(False)
        self._desc_label.setStyleSheet("font-size: 12px; color: #9CA3AF;")
        layout.addWidget(self._desc_label)

        # 输入控件
        self._input_widget = self._create_input(value)
        self._input_widget.setMinimumWidth(120)
        layout.addWidget(self._input_widget)

        # 帮助按钮
        help_btn = QToolButton()
        help_btn.setFixedSize(22, 22)
        help_btn.setIcon(icon("fa.question-circle", color="#9CA3AF"))
        help_btn.setToolTip(param_def.get_help())
        help_btn.setCursor(QCursor(Qt.PointingHandCursor))
        layout.addWidget(help_btn)

        self._update_state()

    def _create_input(self, value):
        pt = self.param_def.param_type
        if pt == ParamType.INT:
            w = QSpinBox()
            w.setRange(-999999, 999999)
            if value is not None:
                w.setValue(int(value))
            elif self.param_def.default_value is not None:
                w.setValue(int(self.param_def.default_value))
            w.valueChanged.connect(lambda v: self._on_value_changed(str(v)))
        elif pt == ParamType.FLOAT:
            w = QDoubleSpinBox()
            w.setRange(-999999.0, 999999.0)
            w.setDecimals(4)
            w.setSingleStep(0.1)
            if value is not None:
                w.setValue(float(value))
            elif self.param_def.default_value is not None:
                w.setValue(float(self.param_def.default_value))
            w.valueChanged.connect(lambda v: self._on_value_changed(str(v)))
        elif pt == ParamType.CHOICE:
            w = QComboBox()
            w.addItems(self.param_def.choices)
            if value in self.param_def.choices:
                w.setCurrentText(value)
            elif self.param_def.default_value in self.param_def.choices:
                w.setCurrentText(self.param_def.default_value)
            w.currentTextChanged.connect(lambda t: self._on_value_changed(t))
        elif pt == ParamType.BOOL:
            w = QComboBox()
            w.addItems(["true", "false"])
            if value is not None:
                w.setCurrentText("true" if str(value).lower() in ("true", "1", "yes") else "false")
            elif self.param_def.default_value:
                w.setCurrentText("true")
            w.currentTextChanged.connect(lambda t: self._on_value_changed(t))
        elif pt in (ParamType.PATH_FILE, ParamType.PATH_DIR):
            container = QWidget()
            container.setMinimumWidth(160)

            h = QHBoxLayout(container)
            h.setContentsMargins(0, 0, 0, 0)
            h.setSpacing(4)
            self._line_edit = QLineEdit()
            self._line_edit.setPlaceholderText("...")
            if value:
                self._line_edit.setText(str(value))
            self._line_edit.textChanged.connect(lambda t: self._on_value_changed(t))
            h.addWidget(self._line_edit)
            browse_btn = QToolButton()
            browse_btn.setIcon(icon("fa.folder-open", color="#6B7280"))
            browse_btn.setCursor(QCursor(Qt.PointingHandCursor))
            browse_btn.clicked.connect(lambda: self._browse_file(self._line_edit))
            h.addWidget(browse_btn)
            w = container  # 返回 container 而不是 QLineEdit
        else:  # STRING
            w = QLineEdit()
            w.setPlaceholderText("...")
            if value is not None:
                w.setText(str(value))
            elif self.param_def.default_value is not None:
                w.setText(str(self.param_def.default_value))
            w.textChanged.connect(lambda t: self._on_value_changed(t))

        return w

    def _browse_file(self, line_edit):
        from app.constants import ParamType
        if self.param_def.param_type == ParamType.PATH_FILE:
            path, _ = QFileDialog.getOpenFileName(self, tr("select_file"), line_edit.text())
        else:
            path = QFileDialog.getExistingDirectory(self, tr("select_file"), line_edit.text())
        if path:
            line_edit.setText(path)

    def _on_check_changed(self, state):
        self._enabled = state == Qt.Checked
        self.enabled_changed.emit(self.param_def.key, self._enabled)
        self._update_state()

    def _on_value_changed(self, value):
        self.value_changed.emit(self.param_def.key, value)

    def _update_state(self):
        enabled = self._enabled
        self._key_label.setEnabled(enabled)
        self._desc_label.setEnabled(enabled)
        if hasattr(self, '_line_edit'):
            # PATH_FILE / PATH_DIR container
            self._line_edit.setEnabled(enabled)
        else:
            self._input_widget.setEnabled(enabled)

    def get_value(self):
        # PATH_FILE / PATH_DIR: 返回内部 line edit 的文本
        if hasattr(self, '_line_edit'):
            return self._line_edit.text()
        w = self._input_widget
        if hasattr(w, 'value'):  # QSpinBox / QDoubleSpinBox
            return w.value()
        elif hasattr(w, 'currentText'):  # QComboBox
            return w.currentText()
        elif hasattr(w, 'text'):  # QLineEdit
            return w.text()
        return None

    def is_enabled(self):
        return self._checkbox.isChecked()

    def set_value(self, value):
        if value is None:
            self._checkbox.setChecked(False)
            return
        self._checkbox.setChecked(True)
        # PATH_FILE / PATH_DIR: 设置内部 line edit 的文本
        if hasattr(self, '_line_edit'):
            self._line_edit.setText(str(value))
            return
        w = self._input_widget
        if hasattr(w, 'setValue'):
            w.setValue(value)
        elif hasattr(w, 'setCurrentText'):
            w.setCurrentText(str(value))
        elif hasattr(w, 'setText'):
            w.setText(str(value))
