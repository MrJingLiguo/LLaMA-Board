import time
import pyqtgraph as pg
from PyQt5.QtCore import Qt
from app.constants import CHART_TIME_WINDOW


class ResourceChart(pg.PlotWidget):
    """pyqtgraph 实时折线图：CPU(蓝色)、GPU(绿色)、内存(紫色)"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setBackground("#F9FAFB")
        self.showGrid(x=True, y=True, alpha=0.3)
        self.setMouseEnabled(x=False, y=False)
        self.setMenuEnabled(False)

        # 图例（放在左上角内部，避免被裁剪）
        self.addLegend(offset=(10, 5))

        # Y轴标签
        self.setLabel('left', text='%')
        self.setLabel('bottom', text='Time')

        # 设置Y轴范围
        self.setYRange(0, 100)

        # X轴范围（相对时间）
        self.setXRange(-CHART_TIME_WINDOW, 0)

        # 保证有足够的绘图空间
        self.setMinimumHeight(260)

        # 三条曲线
        self.cpu_curve = self.plot(
            pen=pg.mkPen('#3B82F6', width=2),
            name='CPU'
        )
        self.gpu_curve = self.plot(
            pen=pg.mkPen('#22C55E', width=2),
            name='GPU'
        )
        self.mem_curve = self.plot(
            pen=pg.mkPen('#A855F7', width=2),
            name='MEM'
        )

        # X轴时间格式
        self.getAxis('bottom').setTicks(self._generate_time_ticks())

    def _generate_time_ticks(self):
        """生成时间刻度"""
        ticks = []
        for s in range(CHART_TIME_WINDOW, 0, -30):
            seconds_part = s % 60
            if seconds_part == 0:
                suffix = "00"
            else:
                suffix = str((seconds_part // 10) * 10)
            ticks.append((-s, f"-{s // 60}m{suffix}s"))
        ticks.append((0, "now"))
        return [ticks]

    def update_data(self, history):
        """更新图表数据"""
        now = time.time()
        samples = history.get_samples_since(now - CHART_TIME_WINDOW)

        if not samples:
            self.cpu_curve.setData([], [])
            self.gpu_curve.setData([], [])
            self.mem_curve.setData([], [])
            return

        timestamps = [s.timestamp - now for s in samples]
        cpu_vals = [s.cpu_percent for s in samples]
        gpu_vals = [s.gpu_utilization if s.gpu_utilization >= 0 else None for s in samples]
        mem_vals = [
            (s.memory_used / s.memory_total * 100)
            if (s.memory_total > 0 and s.memory_used >= 0)
            else None
            for s in samples
        ]

        self.cpu_curve.setData(timestamps, cpu_vals)
        self.gpu_curve.setData(timestamps, gpu_vals)
        self.mem_curve.setData(timestamps, mem_vals)
