from app.config import ConfigManager
from services.process_manager import ProcessManager
from services.resource_monitor import ResourceMonitor
from models.config_model import ConfigModel

class AppContext:
    _instance = None

    def __init__(self):
        self.config_manager = ConfigManager()
        self.process_manager = ProcessManager()
        self.resource_monitor = ResourceMonitor(self.process_manager)
        self._configs = []  # list of ConfigModel
        self._selected_config_id = None

        self._load_configs()

    @classmethod
    def instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def _load_configs(self):
        settings = self.config_manager.load_settings()
        from app.i18n import set_language
        set_language(settings.get("language", "zh_cn"))
        from app.constants import ThemeMode
        from app.theme import ThemeManager
        ThemeManager.apply(ThemeMode(settings.get("theme", "light")))

        raw_configs = self.config_manager.load_configs()
        self._configs = [ConfigModel.from_dict(d) for d in raw_configs]

    def save_configs(self):
        self.config_manager.save_configs([c.to_dict() for c in self._configs])

    def save_settings(self):
        self.config_manager.save_settings()

    @property
    def configs(self):
        return self._configs

    @property
    def selected_config_id(self):
        return self._selected_config_id

    @selected_config_id.setter
    def selected_config_id(self, value):
        self._selected_config_id = value

    def get_config(self, config_id):
        for c in self._configs:
            if c.id == config_id:
                return c
        return None

    def add_config(self, config):
        self._configs.append(config)
        self.save_configs()

    def update_config(self, config):
        for i, c in enumerate(self._configs):
            if c.id == config.id:
                self._configs[i] = config
                break
        self.save_configs()

    def delete_config(self, config_id):
        self._configs = [c for c in self._configs if c.id != config_id]
        self.save_configs()

    def get_running_config_ids(self):
        return self.process_manager.get_running_ids()
