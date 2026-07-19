from PyQt5.QtCore import QThread, pyqtSignal
import time


class LogReader(QThread):
    log_line = pyqtSignal(str)
    process_finished = pyqtSignal(int)

    def __init__(self, process, parent=None):
        super().__init__(parent)
        self._process = process
        self._running = True

    def run(self):
        while self._running and self._process:
            try:
                line = self._process.stdout.readline()
                if not line:
                    self._process.wait()
                    self.process_finished.emit(self._process.returncode)
                    break
                text = line.decode('utf-8', errors='replace').rstrip('\r\n')
                if text:
                    self.log_line.emit(text)
            except Exception:
                time.sleep(0.1)
                continue

    def stop(self):
        self._running = False
        self.wait(3000)
