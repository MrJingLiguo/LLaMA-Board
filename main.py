import sys
import os

# 将项目根目录添加到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QFont

from app.context import AppContext
from app.theme import ThemeManager
from ui.main_window import MainWindow


def main():
    # 创建应用实例
    app = QApplication(sys.argv)
    app.setFont(QFont("Microsoft YaHei", 10))

    # 初始化全局上下文（加载配置、应用主题）
    ctx = AppContext.instance()

    # 应用主题
    settings = ctx.config_manager.load_settings()
    from app.constants import ThemeMode
    ThemeManager.apply(ThemeMode(settings.get("theme", "light")))

    # 创建并显示主窗口
    window = MainWindow()
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
