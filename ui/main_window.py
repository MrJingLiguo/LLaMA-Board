from PyQt5.QtWidgets import (QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
                              QGraphicsBlurEffect, QMessageBox, QApplication,
                              QSystemTrayIcon, QMenu, QAction)
from PyQt5.QtCore import Qt, QTimer, QPropertyAnimation, QRect, pyqtSignal
from PyQt5.QtGui import QFont, QMouseEvent, QIcon, QPixmap
from qtawesome import icon

from app.context import AppContext
from app.constants import ConfigStatus
from app.i18n import tr
from services.command_builder import CommandBuilder
from services.log_reader import LogReader
from ui.navigation_sidebar import NavigationSidebar
from ui.config_detail_panel import ConfigDetailPanel
from ui.config_editor_dialog import ConfigEditorDialog
from ui.settings_dialog import SettingsDialog
from ui.status_bar import AppStatusBar


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(tr("app_title"))
        self.setMinimumSize(1100, 700)
        self.resize(1200, 800)

        self._ctx = AppContext.instance()
        self._log_readers = {}  # config_id -> LogReader

        self._init_ui()
        self._connect_signals()
        self._refresh_sidebar()
        self._start_status_timer()

        # 启动资源监控
        self._ctx.resource_monitor.global_resource_updated.connect(self._on_global_resource)
        self._ctx.resource_monitor.resource_updated.connect(self._on_resource_updated)
        self._ctx.resource_monitor.start()

        # 初始化系统托盘
        self._init_tray()
        self._force_quit = False  # 标记是否真正退出（托盘菜单触发）

    def _init_tray(self):
        """初始化系统托盘图标"""
        # 托盘图标（用 qtawesome 生成 QPixmap 转 QIcon）
        tray_pixmap = icon("fa5s.server", color="#3B82F6").pixmap(32, 32)
        tray_icon = QIcon(tray_pixmap)

        self._tray = QSystemTrayIcon(tray_icon, self)
        self._tray.setToolTip(tr("app_title"))
        self._tray.activated.connect(self._on_tray_activated)

        # 托盘右键菜单
        menu = QMenu()
        show_action = QAction(tr("show_window"), self)
        show_action.triggered.connect(self._show_from_tray)
        menu.addAction(show_action)

        menu.addSeparator()

        quit_action = QAction(tr("quit"), self)
        quit_action.triggered.connect(self._quit_from_tray)
        menu.addAction(quit_action)

        self._tray.setContextMenu(menu)
        self._tray.show()

    def _on_tray_activated(self, reason):
        """双击托盘图标显示窗口"""
        if reason == QSystemTrayIcon.DoubleClick:
            self._show_from_tray()

    def _show_from_tray(self):
        """从托盘恢复窗口"""
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def _quit_from_tray(self):
        """从托盘菜单真正退出"""
        self._force_quit = True
        self._tray.hide()
        self.close()

    def changeEvent(self, event):
        """窗口最小化时隐藏到托盘（可选：最小化也进托盘）"""
        super().changeEvent(event)

    def _init_ui(self):
        """构建主界面布局"""
        central = QWidget()
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # 左侧导航栏
        self._sidebar = NavigationSidebar()
        main_layout.addWidget(self._sidebar)

        # 右侧内容面板
        self._detail_panel = ConfigDetailPanel()
        main_layout.addWidget(self._detail_panel, stretch=1)

        self.setCentralWidget(central)

        # 底部状态栏
        self._status_bar = AppStatusBar()
        self.setStatusBar(self._status_bar)

        # 配置编辑器（右侧滑出面板）
        self._editor = ConfigEditorDialog(self)
        self._editor.hide()

        # 设置面板
        self._settings = SettingsDialog(self)
        self._settings.hide()

        # 遮罩层（弹出面板时模糊背景）
        # 遮罩层
        self._overlay = _OverlayWidget(self)
        self._overlay.clicked.connect(self._close_panel)

    def _connect_signals(self):
        """连接所有信号"""
        # 侧边栏信号
        self._sidebar.config_selected.connect(self._on_config_selected)
        self._sidebar.add_config.connect(self._on_add_config)
        self._sidebar.open_settings.connect(self._on_open_settings)

        # 详情面板信号
        self._detail_panel.start_requested.connect(self._on_start_config)
        self._detail_panel.stop_requested.connect(self._on_stop_config)
        self._detail_panel.edit_requested.connect(self._on_edit_config)
        self._detail_panel.copy_requested.connect(self._on_copy_config)
        self._detail_panel.delete_requested.connect(self._on_delete_config)

        # 编辑器信号
        self._editor.config_saved.connect(self._on_editor_saved)

        # 设置信号
        self._settings.settings_saved.connect(self._on_settings_saved)
        self._settings.theme_changed.connect(self._on_theme_changed)
        self._settings.language_changed.connect(self._on_language_changed)
        self._settings.hide()

    def _refresh_sidebar(self):
        """刷新侧边栏列表"""
        running_ids = set(self._ctx.get_running_config_ids())
        self._sidebar.refresh(self._ctx.configs, running_ids)

        # 如果有选中项，恢复选中
        if self._ctx.selected_config_id:
            self._sidebar.select_config(self._ctx.selected_config_id)
        elif self._ctx.configs:
            # 默认选中第一个
            self._ctx.selected_config_id = self._ctx.configs[0].id
            self._sidebar.select_config(self._ctx.configs[0].id)
            self._show_selected_config()

    def _show_selected_config(self):
        """显示当前选中的配置详情"""
        config_id = self._ctx.selected_config_id
        if not config_id:
            return

        config = self._ctx.get_config(config_id)
        if not config:
            return

        running_ids = set(self._ctx.get_running_config_ids())
        is_running = config_id in running_ids

        wrapper = None
        pid = None
        if is_running:
            wrapper = self._ctx.process_manager.get_process(config_id)
            if wrapper:
                pid = wrapper.pid

        self._detail_panel.show_config(config, is_running=is_running, pid=pid, wrapper=wrapper)

    def _on_config_selected(self, config_id):
        """配置被选中"""
        self._ctx.selected_config_id = config_id
        # 切换配置时同步状态标记，避免误重建
        running_ids = set(self._ctx.get_running_config_ids())
        self._selected_was_running = config_id in running_ids
        self._show_selected_config()

    def _on_add_config(self):
        """添加新配置"""
        self._editor._new_config()
        self._show_panel(self._editor)

    def _on_edit_config(self, config_id):
        """编辑配置"""
        config = self._ctx.get_config(config_id)
        if not config:
            return
        # 检查是否在运行
        running_ids = set(self._ctx.get_running_config_ids())
        if config_id in running_ids:
            QMessageBox.information(self, tr("app_title"), tr("stop_before_edit"))
            return
        self._editor.load_config(config)
        self._show_panel(self._editor)

    def _on_copy_config(self, config_id):
        """复制配置"""
        config = self._ctx.get_config(config_id)
        if config:
            new_config = config.clone()
            self._ctx.add_config(new_config)
            self._refresh_sidebar()

    def _on_delete_config(self, config_id):
        """删除配置"""
        config = self._ctx.get_config(config_id)
        if not config:
            return

        running_ids = set(self._ctx.get_running_config_ids())
        if config_id in running_ids:
            QMessageBox.warning(self, tr("app_title"), tr("stop_before_edit"))
            return

        reply = QMessageBox.question(
            self, tr("confirm_delete"),
            tr("confirm_delete_msg", name=config.name),
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self._ctx.delete_config(config_id)
            if self._ctx.selected_config_id == config_id:
                self._ctx.selected_config_id = None
                if self._ctx.configs:
                    self._ctx.selected_config_id = self._ctx.configs[0].id
            self._refresh_sidebar()
            self._show_selected_config()

    def _on_start_config(self, config_id):
        """启动配置"""
        config = self._ctx.get_config(config_id)
        if not config:
            return

        command_args = CommandBuilder.build_args(
            config,
            global_executable=self._ctx.config_manager.executable_path
        )
        success = self._ctx.process_manager.start_config(config, command_args)
        if success:
            # 启动日志读取线程
            wrapper = self._ctx.process_manager.get_process(config_id)
            if wrapper and wrapper.process:
                reader = LogReader(wrapper.process)
                reader.log_line.connect(lambda line, cid=config_id: self._on_log_line(cid, line))
                reader.process_finished.connect(lambda code, cid=config_id: self._on_process_finished(cid, code))
                reader.start()
                self._log_readers[config_id] = reader

            self._refresh_sidebar()
            self._selected_was_running = True
            self._show_selected_config()
        else:
            QMessageBox.critical(self, tr("app_title"), f"Failed to start: {command}")

    def _on_stop_config(self, config_id):
        """停止配置"""
        self._ctx.process_manager.stop_config(config_id)

        # 停止日志读取线程
        reader = self._log_readers.pop(config_id, None)
        if reader:
            reader.stop()

        self._refresh_sidebar()
        self._selected_was_running = False
        self._show_selected_config()

    def _on_log_line(self, config_id, line):
        """处理日志行"""
        if config_id == self._ctx.selected_config_id:
            self._detail_panel.append_log(line)

    def _on_process_finished(self, config_id, exit_code):
        """进程退出"""
        reader = self._log_readers.pop(config_id, None)
        if reader:
            reader.stop()

        self._refresh_sidebar()
        if config_id == self._ctx.selected_config_id:
            self._show_selected_config()

    def _on_editor_saved(self):
        """配置保存后"""
        config = self._editor._config
        if config:
            # 判断是新建还是更新
            existing = self._ctx.get_config(config.id)
            if existing:
                self._ctx.update_config(config)
            else:
                self._ctx.add_config(config)
                self._ctx.selected_config_id = config.id
        self._close_panel()
        self._refresh_sidebar()
        self._show_selected_config()

    def _on_settings_saved(self):
        """设置保存后"""
        self._close_panel()

    def _on_open_settings(self):
        """打开设置面板"""
        settings = self._ctx.config_manager.load_settings()
        self._settings.show_settings(
            settings.get("executable_path", ""),
            settings.get("language", "zh_cn"),
            settings.get("theme", "light")
        )
        self._show_panel(self._settings)

    def _on_theme_changed(self, theme_value):
        """主题切换"""
        from app.constants import ThemeMode
        from app.theme import ThemeManager
        ThemeManager.apply(ThemeMode(theme_value))
        self._ctx.config_manager.theme = theme_value
        self._ctx.save_settings()

    def _on_language_changed(self, lang_value):
        """语言切换"""
        from app.i18n import set_language
        set_language(lang_value)
        self._ctx.config_manager.language = lang_value
        self._ctx.save_settings()

    def _on_global_resource(self, snapshot):
        """全局资源更新"""
        running_count = len(self._ctx.get_running_config_ids())
        self._status_bar.update_resources(snapshot, running_count)

    def _on_resource_updated(self, config_id, sample):
        """进程资源更新"""
        if config_id == self._ctx.selected_config_id:
            wrapper = self._ctx.process_manager.get_process(config_id)
            if wrapper:
                self._detail_panel.update_running_data(sample, wrapper)

    def _show_panel(self, panel):
        """显示右侧面板（带遮罩）"""
        # 显示遮罩
        self._overlay.setGeometry(self.centralWidget().rect())
        self._overlay.raise_()
        self._overlay.show()

        # 模糊效果
        blur = QGraphicsBlurEffect()
        blur.setBlurRadius(8)
        self._detail_panel.setGraphicsEffect(blur)
        self._sidebar.setGraphicsEffect(QGraphicsBlurEffect())

        # 面板定位：用 setGeometry 精确控制，确保 layout 在正确高度下计算
        panel.setParent(self)
        w = panel.width()
        h = self.height()
        panel.setGeometry(self.width() - w, 0, w, h)
        panel.show()
        panel.raise_()
        # 强制 layout 重新计算
        panel.updateGeometry()

    def _close_panel(self):
        """关闭右侧面板"""
        self._overlay.hide()
        self._detail_panel.setGraphicsEffect(None)
        self._sidebar.setGraphicsEffect(None)
        self._editor.hide()
        self._settings.hide()

    def _start_status_timer(self):
        """启动状态刷新定时器（检测进程存活）"""
        self._status_timer = QTimer(self)
        self._status_timer.timeout.connect(self._check_processes)
        self._status_timer.start(2000)

    def _check_processes(self):
        """定期检查进程状态：只在运行状态变化时重建视图，避免清空日志"""
        running_ids = set(self._ctx.get_running_config_ids())

        # 记录当前选中配置之前的运行状态
        prev_running = getattr(self, '_selected_was_running', False)

        # 刷新侧边栏（只更新状态徽章，不重建详情）
        self._refresh_sidebar()

        # 只有当选中配置的运行状态发生变化时，才重建详情视图
        if self._ctx.selected_config_id:
            config = self._ctx.get_config(self._ctx.selected_config_id)
            if config:
                is_running = self._ctx.selected_config_id in running_ids
                if is_running != prev_running and hasattr(self, '_detail_panel'):
                    wrapper = self._ctx.process_manager.get_process(self._ctx.selected_config_id)
                    pid = wrapper.pid if wrapper else None
                    self._detail_panel.show_config(
                        config, is_running=is_running, pid=pid, wrapper=wrapper
                    )
                self._selected_was_running = is_running

    def resizeEvent(self, event):
        """窗口大小变化时调整面板位置"""
        super().resizeEvent(event)
        if self._editor.isVisible():
            self._editor.setGeometry(self.width() - self._editor.width(), 0,
                                     self._editor.width(), self.height())
        if self._settings.isVisible():
            self._settings.setGeometry(self.width() - self._settings.width(), 0,
                                        self._settings.width(), self.height())
        self._overlay.setGeometry(self.centralWidget().rect())

    def closeEvent(self, event):
        """点击 X：最小化到托盘；托盘退出：真正关闭"""
        if not self._force_quit:
            # 隐藏到托盘，阻止关闭
            event.ignore()
            self.hide()
            self._tray.showMessage(
                tr("app_title"),
                tr("minimized_to_tray"),
                QSystemTrayIcon.Information,
                2000
            )
            return

        # 真正退出：停止所有进程
        self._ctx.process_manager.stop_all()
        for reader in self._log_readers.values():
            reader.stop()
        self._ctx.resource_monitor.stop()
        event.accept()


class _OverlayWidget(QWidget):
    """半透明遮罩层，点击时发出 clicked 信号"""
    clicked = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("overlay")
        self.setStyleSheet("background-color: rgba(0, 0, 0, 0.3);")
        self.hide()

    def mousePressEvent(self, event):
        self.clicked.emit()

