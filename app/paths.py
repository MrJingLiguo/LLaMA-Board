import os
import sys


def resource_path(relative_path):
    """获取资源文件的绝对路径，兼容开发环境和 PyInstaller 打包环境。

    打包后资源会被解压到 sys._MEIPASS（临时目录），开发时用项目根目录。
    """
    if hasattr(sys, '_MEIPASS'):
        # PyInstaller 打包后
        base = sys._MEIPASS
    else:
        # 开发环境：项目根目录（app/ 的上一级）
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, relative_path)


def app_data_dir():
    """获取应用数据目录（用于读写 configs.json / settings.json）。

    打包后不应写入 _MEIPASS（只读临时目录），改用用户目录或 exe 同级目录。
    """
    if getattr(sys, 'frozen', False):
        # 打包后：exe 同级目录
        return os.path.dirname(sys.executable)
    else:
        # 开发环境：项目根目录下的 data/
        return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
