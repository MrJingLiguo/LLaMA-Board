import subprocess
import os
import time

from models.config_model import ConfigModel
from models.resource_data import ResourceHistory


class ProcessWrapper:
    def __init__(self, config, args):
        self.config = config
        self.args = args  # 参数列表
        self.process = None
        self.pid = None
        self.resource_history = ResourceHistory()
        self._start_time = 0
        self.last_exit_code = None

    def start(self):
        """启动子进程，使用参数列表 + shell=False"""
        try:
            print(f"[ProcessManager] 启动命令: {self.args}")

            self.process = subprocess.Popen(
                self.args,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                stdin=subprocess.DEVNULL,  # 不阻塞等待输入
                shell=False,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            )
            self.pid = self.process.pid
            self._start_time = time.time()
            print(f"[ProcessManager] 进程已启动 PID={self.pid}")
            return True
        except Exception as e:
            print(f"[ProcessManager] 启动失败: {e}")
            import traceback
            traceback.print_exc()
            return False

    def stop(self):
        if self.process is None:
            return True
        try:
            # Windows 上 terminate = TerminateProcess，直接结束进程树
            self.process.terminate()
            try:
                self.process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait(timeout=3)
            print(f"[ProcessManager] 进程 PID={self.pid} 已停止")
            return True
        except Exception as e:
            print(f"[ProcessManager] 停止失败: {e}")
            return False

    def is_running(self):
        if self.process is None:
            return False
        # poll() 返回 None 表示进程仍在运行
        rc = self.process.poll()
        if rc is not None:
            self.last_exit_code = rc
            return False
        return True


class ProcessManager:
    def __init__(self):
        self._processes = {}  # config_id -> ProcessWrapper

    def start_config(self, config, command):
        wrapper = ProcessWrapper(config, command)
        if wrapper.start():
            self._processes[config.id] = wrapper
            return True
        return False

    def stop_config(self, config_id):
        wrapper = self._processes.get(config_id)
        if wrapper:
            success = wrapper.stop()
            if success:
                wrapper.resource_history.clear()
                del self._processes[config_id]
            return success
        return True

    def get_running_ids(self):
        alive = []
        dead = []
        for cid, w in self._processes.items():
            if w.is_running():
                alive.append(cid)
            else:
                dead.append(cid)
        for cid in dead:
            w = self._processes[cid]
            print(f"[ProcessManager] 配置 {cid} 的进程已退出，退出码={w.last_exit_code}")
            w.resource_history.clear()
            del self._processes[cid]
        return alive

    def get_process(self, config_id):
        return self._processes.get(config_id)

    def stop_all(self):
        for cid in list(self._processes.keys()):
            self.stop_config(cid)
