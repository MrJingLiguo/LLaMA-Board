import json
import os
from app.constants import CONFIGS_FILE, SETTINGS_FILE, DATA_DIR, Language, ThemeMode

class ConfigManager:
    def __init__(self):
        os.makedirs(DATA_DIR, exist_ok=True)
        self._settings = {
            "version": 1,
            "executable_path": "",
            "language": "zh_cn",
            "theme": "light",
        }

    def load_configs(self):
        """加载所有配置列表"""
        if not os.path.exists(CONFIGS_FILE):
            return []
        try:
            with open(CONFIGS_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get("configs", [])
        except Exception:
            return []

    def save_configs(self, configs):
        """保存所有配置列表"""
        data = {"version": 1, "configs": configs}
        with open(CONFIGS_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def load_settings(self):
        """加载应用设置"""
        if not os.path.exists(SETTINGS_FILE):
            return self._settings
        try:
            with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self._settings.update(data)
        except Exception:
            pass
        return self._settings

    def save_settings(self):
        """保存应用设置"""
        with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
            json.dump(self._settings, f, indent=2, ensure_ascii=False)

    @property
    def executable_path(self):
        return self._settings.get("executable_path", "")

    @executable_path.setter
    def executable_path(self, value):
        self._settings["executable_path"] = value

    @property
    def language(self):
        return self._settings.get("language", "zh_cn")

    @language.setter
    def language(self, value):
        self._settings["language"] = value

    @property
    def theme(self):
        return self._settings.get("theme", "light")

    @theme.setter
    def theme(self, value):
        self._settings["theme"] = value
