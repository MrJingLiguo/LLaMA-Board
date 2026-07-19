"""子进程工具：统一添加 Windows 下隐藏控制台窗口的标志。"""
import os
import subprocess

# Windows 下阻止子进程弹出 cmd 黑窗
_NO_WINDOW_FLAG = subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0


def run_no_window(args, **kwargs):
    """subprocess.run 的封装，Windows 下不弹控制台窗口。"""
    kwargs.setdefault('creationflags', _NO_WINDOW_FLAG)
    return subprocess.run(args, **kwargs)


def creation_flags():
    """返回 creationflags，供 Popen 使用。"""
    return _NO_WINDOW_FLAG
