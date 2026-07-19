import subprocess
import os
import shutil


class GpuInfo:
    def __init__(self, name="", memory_total=0, driver_version=""):
        self.name = name
        self.memory_total = memory_total  # bytes
        self.driver_version = driver_version


class GpuDetector:
    _instance = None
    _gpu_info = None

    def __init__(self):
        self._detect()

    @classmethod
    def instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def _detect(self):
        # 尝试 pynvml
        try:
            import pynvml
            pynvml.nvmlInit()
            handle = pynvml.nvmlDeviceGetHandleByIndex(0)
            name = pynvml.nvmlDeviceGetName(handle)
            if isinstance(name, bytes):
                name = name.decode('utf-8')
            mem = pynvml.nvmlDeviceGetMemoryInfo(handle)
            driver = pynvml.nvmlSystemGetDriverVersion()
            if isinstance(driver, bytes):
                driver = driver.decode('utf-8')
            self._gpu_info = GpuInfo(
                name=name,
                memory_total=mem.total,
                driver_version=driver
            )
            pynvml.nvmlShutdown()
            return
        except Exception:
            pass

        # 回退到 nvidia-smi
        try:
            result = subprocess.run(
                ["nvidia-smi", "--query-gpu=name,memory.total,driver_version",
                 "--format=csv,noheader,nounits"],
                capture_output=True, text=True, timeout=5,
                creationflags=0 if os.name != 'nt' else subprocess.CREATE_NO_WINDOW
            )
            if result.returncode == 0:
                parts = [p.strip() for p in result.stdout.strip().split(",")]
                if len(parts) >= 3:
                    self._gpu_info = GpuInfo(
                        name=parts[0],
                        memory_total=int(float(parts[1]) * 1024 * 1024),
                        driver_version=parts[2]
                    )
        except Exception:
            pass

    @property
    def gpu_info(self):
        return self._gpu_info

    @property
    def has_gpu(self):
        return self._gpu_info is not None

    @staticmethod
    def get_gpu_utilization():
        """获取当前 GPU 利用率和显存使用"""
        try:
            import pynvml
            pynvml.nvmlInit()
            handle = pynvml.nvmlDeviceGetHandleByIndex(0)
            util = pynvml.nvmlDeviceGetUtilizationRates(handle)
            mem = pynvml.nvmlDeviceGetMemoryInfo(handle)
            pynvml.nvmlShutdown()
            return {
                "gpu_percent": float(util.gpu),
                "vram_used": mem.used,
                "vram_total": mem.total,
            }
        except Exception:
            pass

        # 回退到 nvidia-smi
        try:
            result = subprocess.run(
                ["nvidia-smi", "--query-gpu=utilization.gpu,memory.used,memory.total",
                 "--format=csv,noheader,nounits"],
                capture_output=True, text=True, timeout=5,
                creationflags=0 if os.name != 'nt' else subprocess.CREATE_NO_WINDOW
            )
            if result.returncode == 0:
                parts = [p.strip() for p in result.stdout.strip().split(",")]
                if len(parts) >= 3:
                    return {
                        "gpu_percent": float(parts[0]),
                        "vram_used": int(float(parts[1]) * 1024 * 1024),
                        "vram_total": int(float(parts[2]) * 1024 * 1024),
                    }
        except Exception:
            pass

        return {"gpu_percent": -1, "vram_used": -1, "vram_total": -1}

    @staticmethod
    def auto_detect_executable():
        """自动搜索系统中的 llama-server / llama-server.exe"""
        exe_name = "llama-server.exe" if os.name == 'nt' else "llama-server"
        found = shutil.which(exe_name)
        if found:
            return found

        search_paths = [
            os.path.join(os.path.expanduser("~"), "llama.cpp"),
            "C:\\llama.cpp",
            "D:\\llama.cpp",
            "C:\\Local\\llama",
            "D:\\Local\\llama",
            "E:\\llama.cpp",
        ]
        for base in search_paths:
            exe = os.path.join(base, exe_name)
            if os.path.isfile(exe):
                return exe

        return ""
