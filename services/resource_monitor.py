import subprocess
import os
import time

import psutil
from PyQt5.QtCore import QObject, QTimer, pyqtSignal

from models.resource_data import ResourceSample
from services.gpu_detector import GpuDetector


class ResourceMonitor(QObject):
    resource_updated = pyqtSignal(str, object)  # config_id, ResourceSample
    global_resource_updated = pyqtSignal(object)  # 全局资源快照（状态栏用）

    def __init__(self, process_manager, parent=None):
        super().__init__(parent)
        self._process_manager = process_manager
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._sample)
        self._gpu_detector = GpuDetector.instance()
        self._proc_cache = {}  # pid -> psutil.Process（缓存以保证 cpu_percent 有基准）
        self._last_global_cpu = None  # 全局 CPU 基准

    def start(self, interval_ms=1000):
        self._timer.start(interval_ms)

    def stop(self):
        self._timer.stop()

    def _get_proc(self, pid):
        """获取（或重建）缓存的 psutil.Process 对象"""
        cached = self._proc_cache.get(pid)
        if cached is not None and cached.is_running():
            return cached
        try:
            proc = psutil.Process(pid)
            self._proc_cache[pid] = proc
            # 首次获取时预读一次 cpu_percent 建立基准
            proc.cpu_percent(interval=None)
            return proc
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return None

    def _sample(self):
        # 全局系统资源（状态栏用）
        cpu_percent = psutil.cpu_percent(interval=None)
        mem = psutil.virtual_memory()
        gpu_data = GpuDetector.get_gpu_utilization()

        global_snapshot = {
            "cpu_percent": cpu_percent,
            "cpu_name": self._get_cpu_name(),
            "memory_used": mem.used,
            "memory_total": mem.total,
            "gpu_percent": gpu_data.get("gpu_percent", -1),
            "vram_used": gpu_data.get("vram_used", -1),
            "vram_total": gpu_data.get("vram_total", -1),
            "gpu_name": self._gpu_detector.gpu_info.name if self._gpu_detector.has_gpu else "",
        }
        self.global_resource_updated.emit(global_snapshot)

        # 清理已结束进程的缓存
        dead_pids = [pid for pid in list(self._proc_cache.keys())
                     if pid not in [w.pid for w in self._process_manager._processes.values()]]
        for pid in dead_pids:
            self._proc_cache.pop(pid, None)

        # 每个运行中的进程采样
        for cid, wrapper in self._process_manager._processes.items():
            if not wrapper.is_running():
                continue
            sample = ResourceSample()
            sample.timestamp = time.time()
            try:
                proc = self._get_proc(wrapper.pid)
                if proc is None:
                    continue
                # CPU 百分比（基于缓存对象，第二次调用起才有真实值）
                sample.cpu_percent = proc.cpu_percent(interval=None)
                # 内存：主进程 + 所有子进程的 RSS 累加
                sample.memory_used = self._total_memory(proc)
                sample.memory_total = mem.total
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
            sample.gpu_utilization = gpu_data.get("gpu_percent", -1)
            sample.vram_used = gpu_data.get("vram_used", -1)
            sample.vram_total = gpu_data.get("vram_total", -1)

            wrapper.resource_history.append(sample)
            self.resource_updated.emit(cid, sample)

    def _total_memory(self, proc):
        """累加主进程及所有子进程的 RSS"""
        total = 0
        try:
            total += proc.memory_info().rss
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return 0
        try:
            for child in proc.children(recursive=True):
                try:
                    total += child.memory_info().rss
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
        return total

    def _get_cpu_name(self):
        # CPU 名不会变，缓存避免每秒都启动 wmic 子进程（也会弹窗）
        if getattr(self, '_cached_cpu_name', None):
            return self._cached_cpu_name
        try:
            result = subprocess.run(
                ["wmic", "cpu", "get", "name"],
                capture_output=True, text=True, timeout=3,
                creationflags=0 if os.name != 'nt' else subprocess.CREATE_NO_WINDOW
            )
            lines = [l.strip() for l in result.stdout.strip().split('\n') if l.strip()]
            if len(lines) > 1:
                self._cached_cpu_name = lines[1]
                return self._cached_cpu_name
        except Exception:
            pass
        return "Unknown CPU"
