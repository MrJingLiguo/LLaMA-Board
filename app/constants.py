import os
import sys
from enum import Enum

APP_NAME = "LLaMA Board"
APP_VERSION = "v0.1.0"


def _get_data_dir():
    """数据目录：打包后用 exe 同级，开发时用项目根目录下的 data/"""
    if getattr(sys, 'frozen', False):
        base = os.path.dirname(sys.executable)
    else:
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, "data")


DATA_DIR = _get_data_dir()
CONFIGS_FILE = os.path.join(DATA_DIR, "configs.json")
SETTINGS_FILE = os.path.join(DATA_DIR, "settings.json")

CHART_TIME_WINDOW = 120  # 趋势图时间窗口（秒）
RESOURCE_SAMPLE_INTERVAL = 1000  # 资源采样间隔（毫秒）
MAX_RESOURCE_HISTORY = 1200  # 最大历史数据点


class ConfigStatus(Enum):
    RUNNING = "running"
    STOPPED = "stopped"


class ThemeMode(Enum):
    SYSTEM = "system"
    LIGHT = "light"
    DARK = "dark"


class Language(Enum):
    ZH_CN = "zh_cn"
    EN_US = "en_us"


class ParamTab(Enum):
    MODEL = "model"
    GPU = "gpu"
    CONTEXT = "context"
    BATCH = "batch"
    SERVER = "server"
    LOG = "log"
    ADVANCED = "advanced"


class ParamType(Enum):
    STRING = "string"
    INT = "int"
    FLOAT = "float"
    BOOL = "bool"
    CHOICE = "choice"
    PATH_FILE = "path_file"
    PATH_DIR = "path_dir"
