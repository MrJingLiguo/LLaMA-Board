# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller 打包配置 - LLaMA Board

打包命令：
    conda run -n qt pyinstaller build.spec

输出：dist/LLaMA Board/LLaMA Board.exe
"""

import os
from PyInstaller.utils.hooks import collect_data_files, collect_submodules, collect_all

block_cipher = None

# 0. 完整收集 numpy（pyqtgraph 依赖，2.x 版本有子模块需显式收集）
numpy_datas, numpy_binaries, numpy_hiddenimports = collect_all('numpy')

# 1. 收集 qtawesome 的字体和图标资源（关键，否则图标无法显示）
qtawesome_datas = collect_data_files('qtawesome')

# 2. 收集 pyqtgraph 资源
pyqtgraph_datas = collect_data_files('pyqtgraph')
pyqtgraph_hiddenimports = collect_submodules('pyqtgraph')

# 3. 项目自带的 QSS 样式文件
project_base = os.path.abspath('.')
qss_datas = [
    (os.path.join(project_base, 'ui', 'styles', 'light.qss'), 'ui/styles'),
    (os.path.join(project_base, 'ui', 'styles', 'dark.qss'), 'ui/styles'),
]

all_datas = numpy_datas + qtawesome_datas + pyqtgraph_datas + qss_datas
all_binaries = list(numpy_binaries)

# 4. 隐式导入（PyInstaller 可能漏掉的模块）
hiddenimports = [
    'qtawesome',
    'qtawesome.iconic_font',
    'qtawesome.fonts',  # 字体资源
    'pyqtgraph',
    'psutil',
    'pynvml',
    'PyQt5.QtSvg',  # qtawesome 可能用到
    'PyQt5.QtXml',
] + numpy_hiddenimports + pyqtgraph_hiddenimports

a = Analysis(
    ['main.py'],
    pathex=[project_base],
    binaries=all_binaries,
    datas=all_datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'tkinter',
        'matplotlib.tests',
        'numpy.tests',

        # 其他 Qt 绑定，必须排除（与 PyQt5 冲突）
        'PySide6',
        'PySide2',
        'PyQt6',
        'PyQt4',
        'shiboken2',
        'shiboken6',

        # PyQt5 中不需要的模块（减小体积）
        'PyQt5.QtQml',
        'PyQt5.QtQuick',
        'PyQt5.QtMultimedia',
        'PyQt5.QtWebEngineCore',
        'PyQt5.QtWebEngineWidgets',
        'PyQt5.QtWebSockets',
        'PyQt5.QtSql',
        'PyQt5.QtTest',
        'PyQt5.QtBluetooth',
        'PyQt5.QtPositioning',
        'PyQt5.QtLocation',
        'PyQt5.QtSensors',
        'PyQt5.QtSerialPort',
        'PyQt5.Qt3DCore',
        'PyQt5.QtCharts',
        'PyQt5.QtDataVisualization',

        # 环境里全局装但本应用不需要的大包
        'cv2',
        'pygame',
        'cryptography',
        'bcrypt',
        'nacl',
        'pynacl',
        'zmq',
        'pyzmq',
        'tornado',
        'IPython',
        'jupyter',
        'notebook',
        'pytest',
        'yapf',
        'yapf_third_party',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='LLaMA Board',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,  # 无控制台窗口（GUI 应用）
    disable_windowed_traceback=False,
    icon=None,  # 如有 .ico 图标可填路径
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name='LLaMA Board',
)
