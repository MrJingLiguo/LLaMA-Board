import os
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QSettings
from app.constants import ThemeMode
from app.paths import resource_path


class ThemeManager:
    _current_mode = ThemeMode.LIGHT

    @classmethod
    def current_mode(cls):
        return cls._current_mode

    @classmethod
    def apply(cls, mode=None):
        if mode is not None:
            cls._current_mode = mode

        if cls._current_mode == ThemeMode.SYSTEM:
            mode = cls._detect_system_theme()
        else:
            mode = cls._current_mode

        if mode == ThemeMode.DARK:
            qss_path = resource_path(os.path.join("ui", "styles", "dark.qss"))
        else:
            qss_path = resource_path(os.path.join("ui", "styles", "light.qss"))

        app = QApplication.instance()
        if app and os.path.exists(qss_path):
            with open(qss_path, 'r', encoding='utf-8') as f:
                app.setStyleSheet(f.read())
        elif app:
            app.setStyleSheet("")

    @classmethod
    def _detect_system_theme(cls):
        try:
            settings = QSettings("HKEY_CURRENT_USER\\Software\\Microsoft\\Windows\\CurrentVersion\\Themes\\Personalize",
                                 QSettings.NativeFormat)
            if settings.value("AppsUseLightTheme", 1) == 0:
                return ThemeMode.DARK
        except Exception:
            pass
        return ThemeMode.LIGHT
