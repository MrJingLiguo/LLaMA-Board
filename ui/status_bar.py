from PyQt5.QtWidgets import QStatusBar, QLabel, QHBoxLayout, QWidget
from PyQt5.QtCore import Qt
from app.constants import APP_VERSION
from app.i18n import tr


class AppStatusBar(QStatusBar):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("statusBar")
        self.setSizeGripEnabled(False)

        # 居中布局
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(16, 4, 16, 4)
        layout.setSpacing(16)

        self._instances_label = QLabel(tr("instances_running", n=0))
        self._instances_label.setObjectName("statusLabel")
        layout.addWidget(self._instances_label)

        layout.addStretch()

        self._cpu_label = QLabel("CPU: --")
        self._cpu_label.setObjectName("statusLabel")
        layout.addWidget(self._cpu_label)

        self._memory_label = QLabel("")
        self._memory_label.setObjectName("statusLabel")
        layout.addWidget(self._memory_label)

        self._gpu_label = QLabel("")
        self._gpu_label.setObjectName("statusLabel")
        layout.addWidget(self._gpu_label)

        layout.addStretch()

        self._version_label = QLabel(APP_VERSION)
        self._version_label.setObjectName("statusLabel")
        layout.addWidget(self._version_label)

        self.addPermanentWidget(container, stretch=1)

    def update_resources(self, snapshot, running_count=0):
        """更新状态栏信息"""
        self._instances_label.setText(tr("instances_running", n=running_count))

        # CPU
        cpu_name = snapshot.get("cpu_name", "")
        cpu_pct = snapshot.get("cpu_percent", 0)
        if cpu_name:
            # 截取短名称
            short_name = cpu_name.replace("Intel(R) Core(TM) ", "").replace(" CPU @", "")
            self._cpu_label.setText(f"CPU: {short_name} {cpu_pct:.0f}%")

        # 内存
        mem_used = snapshot.get("memory_used", 0)
        mem_total = snapshot.get("memory_total", 0)
        if mem_total > 0:
            self._memory_label.setText(
                f"{tr('ram')}: {self._format_bytes(mem_used)} / {self._format_bytes(mem_total)}"
            )

        # GPU
        gpu_name = snapshot.get("gpu_name", "")
        vram_used = snapshot.get("vram_used", -1)
        vram_total = snapshot.get("vram_total", -1)
        if gpu_name and vram_total > 0:
            short_gpu = gpu_name.replace("NVIDIA GeForce ", "").replace("NVIDIA ", "")
            self._gpu_label.setText(
                f"GPU: {short_gpu} {self._format_bytes(vram_used)} / {self._format_bytes(vram_total)}"
            )
        else:
            self._gpu_label.setText("")

    @staticmethod
    def _format_bytes(size):
        """将字节转换为可读格式"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size < 1024:
                if unit == 'B':
                    return f"{size} {unit}"
                return f"{size:.1f} {unit}"
            size /= 1024
        return f"{size:.1f} PB"
