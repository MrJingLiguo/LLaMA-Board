import uuid
from datetime import datetime


class ConfigModel:
    def __init__(self):
        self.id = str(uuid.uuid4())
        self.name = ""
        self.executable_path = ""
        self.pre_command = ""
        self.pre_command_enabled = False
        self.params = {}  # {"-m": "path/model.gguf", "-ngl": "99", ...}
        self.created_at = datetime.now().strftime("%Y/%m/%d")
        self.updated_at = datetime.now().strftime("%Y/%m/%d")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "executable_path": self.executable_path,
            "pre_command": self.pre_command,
            "pre_command_enabled": self.pre_command_enabled,
            "params": self.params,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data):
        config = cls()
        config.id = data.get("id", config.id)
        config.name = data.get("name", "")
        config.executable_path = data.get("executable_path", "")
        config.pre_command = data.get("pre_command", "")
        config.pre_command_enabled = data.get("pre_command_enabled", False)
        config.params = data.get("params", {})
        config.created_at = data.get("created_at", "")
        config.updated_at = data.get("updated_at", "")
        return config

    def get_enabled_count(self):
        return len(self.params)

    def clone(self):
        new = ConfigModel()
        new.id = str(uuid.uuid4())
        new.name = self.name + " (副本)"
        new.executable_path = self.executable_path
        new.pre_command = self.pre_command
        new.pre_command_enabled = self.pre_command_enabled
        new.params = dict(self.params)
        new.created_at = datetime.now().strftime("%Y/%m/%d")
        new.updated_at = new.created_at
        return new
