# 🦙 LLaMA Board

一个基于 PyQt5 的 [llama.cpp](https://github.com/ggerganov/llama.cpp) 模型服务器管理桌面应用。通过可视化界面管理多个模型配置、一键启停 `llama-server` 进程、实时监控 CPU/GPU/内存/显存，告别繁琐的命令行参数。

![version](https://img.shields.io/badge/version-v0.1.0-blue)
![python](https://img.shields.io/badge/python-3.8%2B-green)
![pyqt](https://img.shields.io/badge/PyQt5-5.15-orange)
![platform](https://img.shields.io/badge/platform-Windows-lightgrey)

---

## ✨ 功能特性

- **配置管理** — 可视化创建/编辑/复制/删除多个模型配置，参数按"模型/GPU/上下文/批次/服务器/日志/高级"7 个分类标签页组织，覆盖 59 个 llama.cpp 常用参数
- **一键启停** — 点击启动按钮即可拉起 `llama-server` 子进程，实时捕获 stdout 日志
- **实时资源监控** — pyqtgraph 折线图展示 CPU/GPU/内存使用率趋势，4 个统计卡片显示当前/平均/峰值（支持 NVIDIA GPU 显存监控）
- **实时日志** — 深色终端风格日志查看器，自动滚动到底部
- **完整命令预览** — 编辑参数时实时生成最终启动命令，支持一键复制
- **系统托盘** — 点击关闭按钮最小化到托盘，后台保持模型运行
- **主题切换** — 浅色/深色/跟随系统三种主题
- **国际化** — 中文 / English 双语界面
- **数据持久化** — 配置和设置以 JSON 存储，重启不丢失

## 🖼️ 界面预览

| 主界面（运行中） | 配置编辑器 | 设置面板 |
|:---:|:---:|:---:|
| ![运行视图](docs/images/img.png) | ![编辑器](docs/images/img_2.png) | ![设置](docs/images/img_3.png) |

## 🛠️ 技术栈

| 组件 | 用途 |
|------|------|
| [PyQt5](https://www.riverbankcomputing.com/software/pyqt/) 5.15 | GUI 框架 |
| [pyqtgraph](https://pyqtgraph.org/) 0.13 | 实时资源趋势折线图 |
| [QtAwesome](https://github.com/spyder-ide/qtawesome) 1.3 | FontAwesome 矢量图标 |
| [psutil](https://github.com/giampaolo/psutil) 5.9 | CPU / 内存监控 |
| [pynvml](https://pypi.org/project/pynvml/) 11.5 | NVIDIA GPU / 显存监控 |
| [PyInstaller](https://pyinstaller.org/) 6.11 | 打包成 exe |

## 📦 环境要求

- **操作系统**：Windows 10/11（其他平台理论上可用，GPU 监控依赖 NVIDIA 显卡）
- **Python**：3.8 及以上
- **llama.cpp**：需要预编译的 `llama-server`（或 `llama-server.exe`）可执行文件
- **NVIDIA 显卡**（可选）：用于 GPU/显存监控，无显卡时该部分自动禁用

## 🚀 快速开始

### 1. 克隆并安装依赖

```bash
git clone <repo-url>
cd PyLlanacppHub

# 建议用 conda 创建独立环境
conda create -n LLaMA python=3.11 -y
conda activate LLaMA
pip install -r requirements.txt
```

### 2. 运行

```bash
python main.py
```

或使用 conda run（无需激活环境）：

```bash
conda run -n LLaMA python main.py
```

### 3. 首次配置

1. 打开应用后点击左下角 **设置**（齿轮图标）
2. 填写 `llama.cpp 可执行文件路径`（指向 `llama-server.exe`），或点击 **自动检测**
3. 点击 **+** 新建模型配置，填写配置名、模型路径（`-m` 参数）等
4. 保存后点击 **启动** 即可拉起服务

## 📊 打包成 exe

使用 PyInstaller 打包成可分发的 Windows 可执行程序：

```bash
# 在干净的 conda 环境中打包（避免 Qt 绑定冲突）
conda create -n LLaMA python=3.11 -y
conda run -n LLaMA pip install -r requirements.txt
conda run -n LLaMA pyinstaller build.spec --noconfirm
```

产物位于 `dist/LLaMA Board/`，将整个文件夹拷贝到目标机器即可运行，无需安装 Python。

> 打包细节（numpy 收集、qtawesome 字体、路径兼容、弹窗修复等）见 `build.spec`。

## 📁 项目结构

```
PyLlanacppHub/
├── main.py                     # 应用入口
├── requirements.txt            # 依赖清单
├── build.spec                  # PyInstaller 打包配置
├── data/                       # 运行时数据（自动创建）
│   ├── configs.json            # 模型配置列表
│   └── settings.json           # 应用设置
├── docs/images/                # 界面截图
├── app/                        # 应用层
│   ├── constants.py            # 常量与枚举
│   ├── paths.py                # 资源/数据路径（兼容打包）
│   ├── config.py               # 配置 JSON 读写
│   ├── context.py              # 全局上下文单例
│   ├── i18n.py                 # 中英文翻译字典
│   └── theme.py                # QSS 主题管理
├── models/                     # 数据模型
│   ├── config_model.py         # 配置数据模型
│   ├── param_definition.py     # llama.cpp 参数注册表（59 个）
│   └── resource_data.py        # 资源采样历史（环形缓冲）
├── services/                   # 业务服务
│   ├── process_manager.py      # 子进程启停管理
│   ├── resource_monitor.py     # 系统资源采样
│   ├── command_builder.py      # 配置 → 命令行
│   ├── log_reader.py           # 子进程日志读取线程
│   ├── gpu_detector.py         # GPU 检测（pynvml/nvidia-smi）
│   └── subprocess_utils.py     # 无窗口子进程封装
└── ui/                         # 界面层
    ├── main_window.py          # 主窗口
    ├── navigation_sidebar.py   # 左侧配置列表
    ├── config_detail_panel.py  # 右侧详情（运行/停止双视图）
    ├── config_editor_dialog.py # 配置编辑器
    ├── settings_dialog.py      # 设置面板
    ├── status_bar.py           # 底部状态栏
    ├── components/             # 可复用控件
    └── styles/                 # light.qss / dark.qss
```

## ⚙️ 配置文件说明

### `data/configs.json`

存储所有模型配置，每个配置包含名称、可执行文件路径、启动前命令、已启用的参数键值对等：

```json
{
  "version": 1,
  "configs": [
    {
      "id": "uuid",
      "name": "Qwen2.5-7B",
      "executable_path": "",
      "params": { "-m": "D:/models/qwen.gguf", "-ngl": 99, "-c": 8192 },
      "created_at": "2026/07/19"
    }
  ]
}
```

### `data/settings.json`

全局设置（llama.cpp 默认路径、语言、主题）。

## 🧩 支持的 llama.cpp 参数

配置编辑器内置 59 个常用参数，按标签页分类：

| 标签页 | 示例参数 |
|--------|---------|
| 模型 | `-m` `-mu` `-a` `--lora` `--grammar` |
| GPU | `-ngl` `-sm` `-ts` `-mg` |
| 上下文 | `-c` `--rope-scaling` `--rope-freq-base` |
| 批次 | `-b` `-ub` `-np` `--cont-batching` |
| 服务器 | `-h` `-p` `--api-key` `--ssl-cert-file` |
| 日志 | `--log-disable` `--log-file` `-v` |
| 高级 | `-t` `--mlock` `-fa` `--temp` `--top-k` `--top-p` `--seed` |

每个参数都有中文说明和帮助提示。

## 🔧 开发说明

- **架构分层**：`app`（应用配置）/ `models`（数据）/ `services`（业务）/ `ui`（界面）严格分离，UI 通过 `AppContext` 单例访问数据层
- **主题**：所有样式集中在 `ui/styles/*.qss`，通过 `QApplication.setStyleSheet()` 全局应用
- **国际化**：所有 UI 文本通过 `tr("key")` 获取，翻译字典在 `app/i18n.py`
- **子进程**：所有 `subprocess` 调用使用 `CREATE_NO_WINDOW` 标志，避免弹出 cmd 黑窗

