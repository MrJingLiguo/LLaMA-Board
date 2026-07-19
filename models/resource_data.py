import collections
import time


class ResourceSample:
    def __init__(self):
        self.timestamp = time.time()
        self.cpu_percent = 0.0
        self.memory_used = 0
        self.memory_total = 0
        self.gpu_utilization = -1.0
        self.vram_used = 0
        self.vram_total = 0


class ResourceHistory:
    def __init__(self, max_size=1200):
        self.max_size = max_size
        self._buffer = collections.deque(maxlen=max_size)

    def append(self, sample):
        self._buffer.append(sample)

    def get_samples_since(self, timestamp):
        return [s for s in self._buffer if s.timestamp >= timestamp]

    def get_stats(self, metric="cpu_percent"):
        values = [getattr(s, metric) for s in self._buffer if getattr(s, metric, -1) >= 0]
        if not values:
            return {"current": 0, "avg": 0, "peak": 0}
        return {
            "current": values[-1],
            "avg": sum(values) / len(values),
            "peak": max(values),
        }

    def clear(self):
        self._buffer.clear()
