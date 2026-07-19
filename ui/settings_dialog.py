from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                              QPushButton, QLineEdit, QFileDialog, QApplication)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QCursor
from qtawesome import icon

from app.i18n import tr
from app.constants import ThemeMode, Language
from services.gpu_detector import GpuDetector


class SettingsDialog(QWidget):
    settings_saved = pyqtSignal()
    theme_changed = pyqtSignal(str)
    language_changed = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("slidePanel")
        self.setAttribute(Qt.WA_StyledBackground, True)  # 让 QSS 背景色生效
        self.setAutoFillBackground(True)
        self._theme = ThemeMode.LIGHT
        self._language = Language.ZH_CN
        self._theme_buttons = []
        self._lang_buttons = []

        self.setFixedWidth(640)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(20)

        # 标题栏
        header = QHBoxLayout()
        header.setContentsMargins(0, 0, 0, 0)
        header.setSpacing(12)

        settings_icon = QLabel()
        settings_icon.setPixmap(icon("fa.cog", color="#3B82F6").pixmap(24, 24))
        header.addWidget(settings_icon)

        title = QLabel(tr("settings"))
        title.setObjectName("panelTitle")
        title.setStyleSheet("font-size: 18px; font-weight: 600; color: #1F2937;")
        header.addWidget(title, stretch=1)

        close_btn = QPushButton()
        close_btn.setObjectName("iconBtn")
        close_btn.setFixedSize(32, 32)
        close_btn.setIcon(icon("fa.times", color="#6B7280"))
        close_btn.setCursor(QCursor(Qt.PointingHandCursor))
        close_btn.clicked.connect(self.hide)
        header.addWidget(close_btn)

        layout.addLayout(header)

        # 副标题
        subtitle = QLabel(tr("settings_subtitle"))
        subtitle.setObjectName("sectionDesc")
        subtitle.setStyleSheet("font-size: 12px; color: #6B7280;")
        layout.addWidget(subtitle)

        # === llama.cpp 路径模块 ===
        sep1 = QLabel("")
        sep1.setFixedHeight(1)
        sep1.setStyleSheet("background-color: #E5E7EB;")
        layout.addWidget(sep1)

        path_title = QLabel(tr("exec_path_label"))
        path_title.setObjectName("sectionTitle")
        path_title.setStyleSheet("font-size: 14px; font-weight: 500; color: #1F2937;")
        layout.addWidget(path_title)

        path_desc = QLabel(tr("exec_path_desc"))
        path_desc.setObjectName("sectionDesc")
        path_desc.setStyleSheet("font-size: 12px; color: #6B7280;")
        path_desc.setWordWrap(True)
        layout.addWidget(path_desc)

        path_row = QHBoxLayout()
        path_row.setSpacing(8)

        self._path_input = QLineEdit()
        self._path_input.setPlaceholderText("D:\\Local\\llama\\llama-server.exe")
        self._path_input.setFixedHeight(38)
        path_row.addWidget(self._path_input, stretch=1)

        browse_btn = QPushButton()
        browse_btn.setObjectName("ghostBtn")
        browse_btn.setFixedHeight(38)
        browse_btn.setCursor(QCursor(Qt.PointingHandCursor))
        browse_btn.setIcon(icon("fa.folder-open", color="#6B7280"))
        browse_btn.setText(f"  {tr('select_file')}")
        browse_btn.clicked.connect(self._browse_file)
        path_row.addWidget(browse_btn)

        detect_btn = QPushButton()
        detect_btn.setObjectName("ghostBtn")
        detect_btn.setFixedHeight(38)
        detect_btn.setCursor(QCursor(Qt.PointingHandCursor))
        detect_btn.setIcon(icon("fa.search", color="#6B7280"))
        detect_btn.setText(f"  {tr('auto_detect')}")
        detect_btn.clicked.connect(self._auto_detect)
        path_row.addWidget(detect_btn)

        layout.addLayout(path_row)

        # === 偏好设置模块 ===
        sep2 = QLabel("")
        sep2.setFixedHeight(1)
        sep2.setStyleSheet("background-color: #E5E7EB;")
        layout.addWidget(sep2)

        pref_title = QLabel(tr("preferences"))
        pref_title.setObjectName("sectionTitle")
        pref_title.setStyleSheet("font-size: 14px; font-weight: 500; color: #1F2937;")
        layout.addWidget(pref_title)

        pref_desc = QLabel(tr("preferences_desc"))
        pref_desc.setObjectName("sectionDesc")
        pref_desc.setStyleSheet("font-size: 12px; color: #6B7280;")
        layout.addWidget(pref_desc)

        # 界面语言
        lang_label = QLabel(tr("language"))
        lang_label.setObjectName("sectionDesc")
        lang_label.setStyleSheet("font-size: 12px; color: #6B7280;")
        layout.addWidget(lang_label)

        lang_row = QHBoxLayout()
        lang_row.setSpacing(8)

        self._zh_btn = QPushButton("中文")
        self._zh_btn.setObjectName("langBtn")
        self._zh_btn.setFixedHeight(36)
        self._zh_btn.setCursor(QCursor(Qt.PointingHandCursor))
        self._zh_btn.clicked.connect(lambda: self._select_language(Language.ZH_CN))
        lang_row.addWidget(self._zh_btn)
        self._lang_buttons.append(self._zh_btn)

        self._en_btn = QPushButton("English")
        self._en_btn.setObjectName("langBtn")
        self._en_btn.setFixedHeight(36)
        self._en_btn.setCursor(QCursor(Qt.PointingHandCursor))
        self._en_btn.clicked.connect(lambda: self._select_language(Language.EN_US))
        lang_row.addWidget(self._en_btn)
        self._lang_buttons.append(self._en_btn)

        lang_row.addStretch()
        layout.addLayout(lang_row)

        # 主题
        theme_label = QLabel(tr("theme"))
        theme_label.setObjectName("sectionDesc")
        theme_label.setStyleSheet("font-size: 12px; color: #6B7280;")
        layout.addWidget(theme_label)

        theme_row = QHBoxLayout()
        theme_row.setSpacing(8)

        self._sys_theme_btn = QPushButton()
        self._sys_theme_btn.setObjectName("themeBtn")
        self._sys_theme_btn.setFixedHeight(36)
        self._sys_theme_btn.setCursor(QCursor(Qt.PointingHandCursor))
        self._sys_theme_btn.setIcon(icon("fa.desktop", color="#6B7280"))
        self._sys_theme_btn.setText(f"  {tr('follow_system')}")
        self._sys_theme_btn.clicked.connect(lambda: self._select_theme(ThemeMode.SYSTEM))
        theme_row.addWidget(self._sys_theme_btn)
        self._theme_buttons.append(self._sys_theme_btn)

        self._light_theme_btn = QPushButton()
        self._light_theme_btn.setObjectName("themeBtn")
        self._light_theme_btn.setFixedHeight(36)
        self._light_theme_btn.setCursor(QCursor(Qt.PointingHandCursor))
        self._light_theme_btn.setIcon(icon("fa5s.sun", color="#6B7280"))
        self._light_theme_btn.setText(f"  {tr('light')}")
        self._light_theme_btn.clicked.connect(lambda: self._select_theme(ThemeMode.LIGHT))
        theme_row.addWidget(self._light_theme_btn)
        self._theme_buttons.append(self._light_theme_btn)

        self._dark_theme_btn = QPushButton()
        self._dark_theme_btn.setObjectName("themeBtn")
        self._dark_theme_btn.setFixedHeight(36)
        self._dark_theme_btn.setCursor(QCursor(Qt.PointingHandCursor))
        self._dark_theme_btn.setIcon(icon("fa5s.moon", color="#6B7280"))
        self._dark_theme_btn.setText(f"  {tr('dark')}")
        self._dark_theme_btn.clicked.connect(lambda: self._select_theme(ThemeMode.DARK))
        theme_row.addWidget(self._dark_theme_btn)
        self._theme_buttons.append(self._dark_theme_btn)

        theme_row.addStretch()
        layout.addLayout(theme_row)

        layout.addStretch()

        # 底部操作栏
        bottom = QHBoxLayout()
        bottom.setSpacing(12)

        self._status_label = QLabel(tr("no_changes"))
        self._status_label.setObjectName("sectionDesc")
        self._status_label.setStyleSheet("font-size: 12px; color: #9CA3AF;")
        bottom.addWidget(self._status_label)
        bottom.addStretch()

        cancel_btn = QPushButton(tr("cancel"))
        cancel_btn.setObjectName("ghostBtn")
        cancel_btn.setFixedHeight(38)
        cancel_btn.setCursor(QCursor(Qt.PointingHandCursor))
        cancel_btn.clicked.connect(self.hide)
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

        self._update_theme_buttons()
        self._update_lang_buttons()

    def _select_theme(self, mode):
        self._theme = mode
        self._update_theme_buttons()
        self._status_label.setText(tr("unsaved_changes"))

    def _select_language(self, lang):
        self._language = lang
        self._update_lang_buttons()
        self._status_label.setText(tr("unsaved_changes"))

    def _update_theme_buttons(self):
        theme_map = {
            ThemeMode.SYSTEM: self._sys_theme_btn,
            ThemeMode.LIGHT: self._light_theme_btn,
            ThemeMode.DARK: self._dark_theme_btn,
        }
        for mode, btn in theme_map.items():
            if mode == self._theme:
                btn.setStyleSheet(
                    "QPushButton { background-color: #3B82F6; color: white; "
                    "border: none; border-radius: 6px; padding: 0 16px; font-size: 13px; }"
                )
            else:
                btn.setStyleSheet(
                    "QPushButton { background-color: #FFFFFF; color: #374151; "
                    "border: 1px solid #E5E7EB; border-radius: 6px; padding: 0 16px; font-size: 13px; }"
                    "QPushButton:hover { background-color: #F9FAFB; }"
                )

    def _update_lang_buttons(self):
        lang_map = {
            Language.ZH_CN: self._zh_btn,
            Language.EN_US: self._en_btn,
        }
        for lang, btn in lang_map.items():
            if lang == self._language:
                btn.setStyleSheet(
                    "QPushButton { background-color: #3B82F6; color: white; "
                    "border: none; border-radius: 6px; padding: 0 20px; font-size: 13px; }"
                )
            else:
                btn.setStyleSheet(
                    "QPushButton { background-color: #FFFFFF; color: #374151; "
                    "border: 1px solid #E5E7EB; border-radius: 6px; padding: 0 20px; font-size: 13px; }"
                    "QPushButton:hover { background-color: #F9FAFB; }"
                )

    def _browse_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self, tr("select_file"), self._path_input.text(),
            "Executable (*.exe);;All Files (*)"
        )
        if path:
            self._path_input.setText(path)
            self._status_label.setText(tr("unsaved_changes"))

    def _auto_detect(self):
        detected = GpuDetector.auto_detect_executable()
        if detected:
            self._path_input.setText(detected)
            self._status_label.setText(tr("detect_success", path=detected))
        else:
            self._status_label.setText(tr("detect_failed"))

    def _save(self):
        self.theme_changed.emit(self._theme.value)
        self.language_changed.emit(self._language.value)
        self.settings_saved.emit()
        self._status_label.setText(tr("no_changes"))
        self.hide()

    def show_settings(self, executable_path, language, theme):
        """显示设置面板并加载当前设置"""
        self._path_input.setText(executable_path)
        self._language = Language(language)
        self._theme = ThemeMode(theme)
        self._update_theme_buttons()
        self._update_lang_buttons()
        self._status_label.setText(tr("no_changes"))
        self.show()
