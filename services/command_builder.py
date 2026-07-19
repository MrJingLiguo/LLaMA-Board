from models.param_definition import ParamRegistry


class CommandBuilder:
    @staticmethod
    def build(config, global_executable=None):
        """将配置转换为完整的命令行字符串（用于预览显示）"""
        parts = []
        # 启动前命令
        if config.pre_command_enabled and config.pre_command:
            parts.append(config.pre_command)
        # 可执行文件路径
        exe = config.executable_path or global_executable or "llama-server"
        if " " in exe:
            exe = f'"{exe}"'
        parts.append(exe)
        # 参数
        registry = ParamRegistry.instance()
        for key, value in config.params.items():
            param_def = registry.get_param(key)
            if param_def and param_def.param_type.value == "bool":
                if str(value).lower() in ("true", "1", "yes"):
                    parts.append(key)
            elif value is not None and str(value).strip() != "":
                val_str = str(value)
                if " " in val_str:
                    val_str = f'"{val_str}"'
                parts.append(f"{key} {val_str}")
        return " ".join(parts)

    @staticmethod
    def build_args(config, global_executable=None):
        """将配置转换为参数列表（用于 subprocess.Popen，shell=False）"""
        args = []
        # 启动前命令暂不在此处理（如果需要可单独 shell 执行）
        # 可执行文件路径
        exe = config.executable_path or global_executable or "llama-server"
        args.append(exe)
        # 参数
        registry = ParamRegistry.instance()
        for key, value in config.params.items():
            param_def = registry.get_param(key)
            if param_def and param_def.param_type.value == "bool":
                if str(value).lower() in ("true", "1", "yes"):
                    args.append(key)
            elif value is not None and str(value).strip() != "":
                args.append(key)
                args.append(str(value))
        return args

    @staticmethod
    def get_enabled_count(config):
        return len(config.params)
