from app.constants import ParamTab, ParamType


class ParamDefinition:
    def __init__(self, key, name_zh, name_en, desc_zh="", desc_en="",
                 help_zh="", help_en="", param_type=ParamType.STRING,
                 default_value=None, choices=None, tab=ParamTab.MODEL,
                 order=0, has_value=True):
        self.key = key
        self.name_zh = name_zh
        self.name_en = name_en
        self.desc_zh = desc_zh
        self.desc_en = desc_en
        self.help_zh = help_zh
        self.help_en = help_en
        self.param_type = param_type
        self.default_value = default_value
        self.choices = choices or []
        self.tab = tab
        self.order = order
        self.has_value = has_value

    def get_name(self, lang="zh_cn"):
        return self.name_zh if lang == "zh_cn" else self.name_en

    def get_desc(self, lang="zh_cn"):
        return self.desc_zh if lang == "zh_cn" else self.desc_en

    def get_help(self, lang="zh_cn"):
        return self.help_zh if lang == "zh_cn" else self.help_en


class ParamRegistry:
    _instance = None

    def __init__(self):
        self._params = {}
        self._register_all()

    @classmethod
    def instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def _register_all(self):
        # ================================================================
        # 模型 (Model) 标签页
        # ================================================================
        self.register(ParamDefinition(
            key="-m",
            name_zh="模型路径", name_en="Model Path",
            desc_zh="指定要加载的 GGUF 模型文件路径",
            desc_en="Path to the GGUF model file to load",
            help_zh="这是 llama.cpp 最核心的参数，指定要加载的模型文件。支持绝对路径和相对路径。"
                    "GGUF 是 llama.cpp 的原生模型格式，由 llama.cpp 或其他工具转换而来。",
            help_en="The most important parameter for llama.cpp. Specifies the model file to load. "
                    "Supports both absolute and relative paths. GGUF is the native model format.",
            param_type=ParamType.PATH_FILE,
            tab=ParamTab.MODEL, order=1,
        ))
        self.register(ParamDefinition(
            key="-mm",
            name_zh="多模态解析模型",
            name_en="Multimodal Model",
            desc_zh="加载多模态解析模型(mmproj)",
            desc_en="Load multimodal projector model",
            help_zh="指定多模态解析模型路径，例如 mmproj-model-f16.gguf。"
                    "用于图片理解、OCR、视觉问答等任务。",
            help_en="Specify multimodal projector path for image understanding, "
                    "OCR and vision-language tasks.",
            param_type=ParamType.PATH_FILE,
            tab=ParamTab.MODEL,
            order=2,
        ))

        self.register(ParamDefinition(
            key="-mu",
            name_zh="模型别名", name_en="Model Alias",
            desc_zh="为模型指定一个自定义别名，用于标识不同的模型配置",
            desc_en="Specify a custom alias for the model",
            help_zh="在服务器模式下，客户端可以通过别名来引用模型。"
                    "当管理多个模型时，别名可以方便区分不同的配置。",
            help_en="In server mode, clients can reference the model by its alias. "
                    "Useful when managing multiple model configurations.",
            param_type=ParamType.STRING,
            tab=ParamTab.MODEL, order=2,
        ))
        self.register(ParamDefinition(
            key="-a",
            name_zh="对齐", name_en="Alignment",
            desc_zh="模型权重对齐大小（字节）",
            desc_en="Model weight alignment size in bytes",
            help_zh="指定模型权重的内存对齐大小。较大的对齐值可能提高某些硬件上的性能，"
                    "但会增加内存使用量。默认为32。",
            help_en="Specify the memory alignment size for model weights. Larger values may "
                    "improve performance on some hardware but increase memory usage. Default is 32.",
            param_type=ParamType.INT,
            default_value=32,
            tab=ParamTab.MODEL, order=3,
        ))
        self.register(ParamDefinition(
            key="--override-kv",
            name_zh="覆盖KV", name_en="Override KV",
            desc_zh="覆盖模型元数据中的键值对（格式：key=type:value）",
            desc_en="Override model metadata key-value pairs (format: key=type:value)",
            help_zh="用于修改模型文件中嵌入的元数据。格式为 key=type:value，"
                    "例如 general.alignment=uint32:64。可用于调整模型参数而不重新转换模型。",
            help_en="Modify metadata embedded in the model file. Format: key=type:value. "
                    "For example, general.alignment=uint32:64. Useful for adjusting model "
                    "parameters without re-converting the model.",
            param_type=ParamType.STRING,
            tab=ParamTab.MODEL, order=4,
        ))
        self.register(ParamDefinition(
            key="--lora",
            name_zh="LoRA 适配器", name_en="LoRA Adapter",
            desc_zh="应用 LoRA（低秩自适应）适配器到基础模型",
            desc_en="Apply LoRA (Low-Rank Adaptation) adapter to the base model",
            help_zh="加载一个或多个 LoRA 适配器来修改模型行为。LoRA 是一种参数高效微调方法，"
                    "可以在不修改原始权重的情况下改变模型输出。支持 GGUF 格式的 LoRA 文件。",
            help_en="Load one or more LoRA adapters to modify model behavior. LoRA is a "
                    "parameter-efficient fine-tuning method that can change model output "
                    "without modifying original weights. Supports GGUF format LoRA files.",
            param_type=ParamType.STRING,
            tab=ParamTab.MODEL, order=5,
        ))
        self.register(ParamDefinition(
            key="--control-vector",
            name_zh="控制向量", name_en="Control Vector",
            desc_zh="应用控制向量来引导模型生成方向",
            desc_en="Apply control vectors to guide model generation direction",
            help_zh="控制向量是一种通过方向性激活来引导模型行为的机制。"
                    "可以用于限制或增强模型的特定行为模式。",
            help_en="Control vectors are a mechanism to guide model behavior through "
                    "directional activation manipulation. Can be used to constrain or "
                    "enhance specific behavior patterns of the model.",
            param_type=ParamType.STRING,
            tab=ParamTab.MODEL, order=6,
        ))
        self.register(ParamDefinition(
            key="--frequency-penalty",
            name_zh="频率惩罚", name_en="Frequency Penalty",
            desc_zh="根据 token 出现频率降低其重复概率",
            desc_en="Reduce repetition probability based on token frequency",
            help_zh="频率惩罚会根据 token 在生成过程中已经出现的频率来降低其被再次选择的概率。"
                    "正值减少重复，负值增加重复。推荐范围：-2.0 到 2.0。",
            help_en="Frequency penalty reduces the probability of a token being selected again "
                    "based on how frequently it has already appeared during generation. "
                    "Positive values reduce repetition, negative values increase it. "
                    "Recommended range: -2.0 to 2.0.",
            param_type=ParamType.FLOAT,
            default_value=0.0,
            tab=ParamTab.MODEL, order=7,
        ))
        self.register(ParamDefinition(
            key="--presence-penalty",
            name_zh="存在惩罚", name_en="Presence Penalty",
            desc_zh="对已出现过的 token 施加统一的惩罚",
            desc_en="Apply a uniform penalty to all tokens that have appeared",
            help_zh="存在惩罚会对所有已经出现过的 token 施加统一的惩罚值，"
                    "鼓励模型使用更多样的词汇。正值增加主题多样性，负值则集中讨论。"
                    "推荐范围：-2.0 到 2.0。",
            help_en="Presence penalty applies a uniform penalty to all tokens that have already "
                    "appeared, encouraging the model to use more diverse vocabulary. "
                    "Positive values increase topical diversity, negative values focus discussion. "
                    "Recommended range: -2.0 to 2.0.",
            param_type=ParamType.FLOAT,
            default_value=0.0,
            tab=ParamTab.MODEL, order=8,
        ))
        self.register(ParamDefinition(
            key="--grammar",
            name_zh="语法规则", name_en="Grammar",
            desc_zh="使用 GBNF 语法约束模型输出格式",
            desc_en="Constrain model output format using GBNF grammar",
            help_zh="通过提供 GBNF (GGML BNF) 语法定义来约束模型的输出格式。"
                    "适用于需要模型生成特定格式输出的场景，如 JSON、XML、代码等。"
                    "语法可以直接以字符串形式传入。",
            help_en="Constrain model output format by providing a GBNF (GGML BNF) grammar "
                    "definition. Useful for scenarios requiring specific output formats "
                    "such as JSON, XML, code, etc. Grammar can be passed as a string.",
            param_type=ParamType.STRING,
            tab=ParamTab.MODEL, order=9,
        ))
        self.register(ParamDefinition(
            key="--grammar-file",
            name_zh="语法文件", name_en="Grammar File",
            desc_zh="从文件加载 GBNF 语法规则",
            desc_en="Load GBNF grammar rules from a file",
            help_zh="与 --grammar 类似，但从外部文件加载语法定义。适合语法规则较长或需要复用的场景。"
                    "文件内容应为 GBNF 格式的语法定义。",
            help_en="Similar to --grammar, but loads the grammar definition from an external "
                    "file. Suitable for longer grammar rules or when reuse is needed. "
                    "File content should be in GBNF format.",
            param_type=ParamType.PATH_FILE,
            tab=ParamTab.MODEL, order=10,
        ))

        # ================================================================
        # GPU 标签页
        # ================================================================
        self.register(ParamDefinition(
            key="-ngl",
            name_zh="GPU 层数", name_en="GPU Layers",
            desc_zh="将模型层卸载到 GPU 的数量",
            desc_en="Number of model layers to offload to GPU",
            help_zh="指定将多少层模型参数加载到 GPU 显存中。设置为 0 表示完全使用 CPU 运行。"
                    "设置为 -1 表示将所有层都加载到 GPU。较大的值可以提高推理速度，"
                    "但需要更多的显存。建议在显存允许的情况下尽可能调高此值。",
            help_en="Specify how many model layers to load into GPU VRAM. 0 means CPU-only. "
                    "-1 means offload all layers to GPU. Higher values improve inference speed "
                    "but require more VRAM. Set as high as your VRAM allows.",
            param_type=ParamType.INT,
            default_value=0,
            tab=ParamTab.GPU, order=101,
        ))
        self.register(ParamDefinition(
            key="-sm",
            name_zh="拆分模式", name_en="Split Mode",
            desc_zh="指定多 GPU 时的模型拆分策略",
            desc_en="Specify model split strategy for multi-GPU",
            help_zh="在多 GPU 环境下，控制模型在 GPU 之间的拆分方式。"
                    "不同的拆分模式适用于不同的硬件配置和模型大小。"
                    "可选值包括: none, layer, row 等。",
            help_en="In multi-GPU environments, control how the model is split across GPUs. "
                    "Different split modes suit different hardware configurations and model sizes. "
                    "Options include: none, layer, row, etc.",
            param_type=ParamType.STRING,
            tab=ParamTab.GPU, order=102,
        ))
        self.register(ParamDefinition(
            key="-ts",
            name_zh="张量分割", name_en="Tensor Split",
            desc_zh="指定多 GPU 时张量在各 GPU 上的分割比例",
            desc_en="Specify tensor split ratios across multiple GPUs",
            help_zh="在多 GPU 环境下，以逗号分隔的列表指定每个 GPU 分配的张量比例。"
                    "例如 -ts 1,1 表示两张 GPU 平均分配。"
                    "显存不同的 GPU 可以设置不同的比例。",
            help_en="In multi-GPU environments, a comma-separated list specifying the tensor "
                    "allocation ratio for each GPU. For example, -ts 1,1 means equal distribution "
                    "across two GPUs. GPUs with different VRAM can have different ratios.",
            param_type=ParamType.STRING,
            tab=ParamTab.GPU, order=103,
        ))
        self.register(ParamDefinition(
            key="-mg",
            name_zh="主 GPU", name_en="Main GPU",
            desc_zh="指定用于处理初始 prompt 的主 GPU 编号",
            desc_en="Specify the main GPU ID for processing initial prompt",
            help_zh="在多 GPU 配置中，指定哪张 GPU 作为主 GPU 处理初始 prompt 的评估。"
                    "通常应选择显存最大或性能最强的 GPU 作为主 GPU。",
            help_en="In multi-GPU configurations, specify which GPU handles the initial prompt "
                    "evaluation. Typically, the GPU with the most VRAM or best performance "
                    "should be the main GPU.",
            param_type=ParamType.INT,
            default_value=0,
            tab=ParamTab.GPU, order=104,
        ))
        self.register(ParamDefinition(
            key="--override-tensor",
            name_zh="覆盖张量", name_en="Override Tensor",
            desc_zh="覆盖张量数据类型（格式：name=type）",
            desc_en="Override tensor data type (format: name=type)",
            help_zh="允许覆盖特定张量的数据类型。格式为 name=type，例如 "
                    "output.feed_forward.w2=f16。可用于在不重新量化模型的情况下改变部分层的精度。",
            help_en="Allows overriding the data type of specific tensors. Format: name=type. "
                    "For example, output.feed_forward.w2=f16. Useful for changing precision "
                    "of specific layers without re-quantizing the model.",
            param_type=ParamType.STRING,
            tab=ParamTab.GPU, order=105,
        ))
        self.register(ParamDefinition(
            key="-dev",
            name_zh="设备", name_en="Device",
            desc_zh="指定计算设备类型",
            desc_en="Specify the compute device type",
            help_zh="指定用于计算的设备类型。不同的编译版本支持不同的设备后端，"
                    "如 CUDA (NVIDIA GPU)、Vulkan、OpenCL、Metal (Apple) 等。"
                    "可用选项取决于 llama.cpp 的编译配置。",
            help_en="Specify the compute device type. Different build versions support different "
                    "device backends such as CUDA (NVIDIA GPU), Vulkan, OpenCL, Metal (Apple), etc. "
                    "Available options depend on the llama.cpp build configuration.",
            param_type=ParamType.STRING,
            tab=ParamTab.GPU, order=106,
        ))

        # ================================================================
        # 上下文 (Context) 标签页
        # ================================================================
        self.register(ParamDefinition(
            key="-c",
            name_zh="上下文大小", name_en="Context Size",
            desc_zh="模型处理文本的最大上下文窗口长度（token 数）",
            desc_en="Maximum context window length in tokens",
            help_zh="定义模型一次能处理的最大 token 数量，包括输入和输出。"
                    "较大的值允许更长的对话和文档处理，但会显著增加内存使用。"
                    "常见值: 512, 2048, 4096, 8192, 32768 等。"
                    "部分模型通过 RoPE 缩放可以支持更大的上下文。",
            help_en="Define the maximum number of tokens the model can process at once, "
                    "including both input and output. Larger values allow longer conversations "
                    "and document processing but significantly increase memory usage. "
                    "Common values: 512, 2048, 4096, 8192, 32768, etc. Some models support "
                    "larger contexts through RoPE scaling.",
            param_type=ParamType.INT,
            default_value=512,
            tab=ParamTab.CONTEXT, order=201,
        ))
        self.register(ParamDefinition(
            key="--rope-scaling",
            name_zh="RoPE 缩放", name_en="RoPE Scaling",
            desc_zh="RoPE（旋转位置编码）的缩放方法",
            desc_en="RoPE (Rotary Position Embedding) scaling method",
            help_zh="选择 RoPE 位置编码的缩放策略，用于扩展模型的上下文窗口。"
                    "default: 不做额外缩放; linear: 线性缩放; yarn: YaRN 扩展方法。"
                    "Yarn 通常在扩展较大上下文时效果更好。",
            help_en="Select the RoPE position encoding scaling strategy to extend the model's "
                    "context window. default: no extra scaling; linear: linear scaling; "
                    "yarn: YaRN extension method. YaRN usually works better for larger extensions.",
            param_type=ParamType.CHOICE,
            default_value="default",
            choices=["default", "linear", "yarn"],
            tab=ParamTab.CONTEXT, order=202,
        ))
        self.register(ParamDefinition(
            key="--rope-scale",
            name_zh="RoPE 缩放因子", name_en="RoPE Scale Factor",
            desc_zh="RoPE 缩放因子，用于线性缩放上下文长度",
            desc_en="RoPE scale factor for linearly scaling context length",
            help_zh="当使用 linear 或 yarn 缩放方法时，此参数控制缩放因子。"
                    "例如，将 4K 上下文扩展到 16K，因子设为 4.0。"
                    "较大的缩放因子可能降低模型在长文本上的质量。",
            help_en="When using linear or yarn scaling methods, this parameter controls the "
                    "scaling factor. For example, to extend 4K context to 16K, set factor to 4.0. "
                    "Larger scaling factors may degrade model quality on long texts.",
            param_type=ParamType.FLOAT,
            tab=ParamTab.CONTEXT, order=203,
        ))
        self.register(ParamDefinition(
            key="--rope-freq-base",
            name_zh="RoPE 频率基数", name_en="RoPE Freq Base",
            desc_zh="RoPE 旋转频率的基数（theta 值）",
            desc_en="Base frequency (theta) for RoPE rotation",
            help_zh="RoPE 位置编码的基数参数（通常记为 theta）。"
                    "默认值为 10000.0。一些模型使用不同的基数值。"
                    "CodeLlama 等模型使用 1000000.0。需要与模型训练时使用的值匹配。",
            help_en="The base parameter (theta) for RoPE position encoding. Default is 10000.0. "
                    "Some models use different base values. CodeLlama and similar models use "
                    "1000000.0. Should match the value used during model training.",
            param_type=ParamType.FLOAT,
            default_value=10000.0,
            tab=ParamTab.CONTEXT, order=204,
        ))
        self.register(ParamDefinition(
            key="--rope-freq-scale",
            name_zh="RoPE 频率缩放", name_en="RoPE Freq Scale",
            desc_zh="RoPE 频率的缩放因子",
            desc_en="Scaling factor for RoPE frequency",
            help_zh="直接缩放 RoPE 频率，作为另一种上下文扩展方法。"
                    "与 --rope-scale 和 --rope-scaling 配合使用可以更灵活地控制位置编码行为。",
            help_en="Directly scale RoPE frequency as an alternative context extension method. "
                    "Used together with --rope-scale and --rope-scaling for more flexible "
                    "control over position encoding behavior.",
            param_type=ParamType.FLOAT,
            tab=ParamTab.CONTEXT, order=205,
        ))
        self.register(ParamDefinition(
            key="-ctk",
            name_zh="缓存类型 K", name_en="Cache Type K",
            desc_zh="Key 缓存的数据类型",
            desc_en="Data type for Key cache",
            help_zh="指定 KV 缓存中 Key 部分的数据类型。使用较低精度的类型（如 q8_0, q4_0）"
                    "可以减少内存占用，但可能略微影响质量。f16 或 f32 精度最高但内存开销大。",
            help_en="Specify the data type for the Key part of KV cache. Using lower precision "
                    "types (like q8_0, q4_0) reduces memory usage but may slightly affect quality. "
                    "f16 or f32 offer highest precision but with higher memory cost.",
            param_type=ParamType.STRING,
            tab=ParamTab.CONTEXT, order=206,
        ))
        self.register(ParamDefinition(
            key="-ctv",
            name_zh="缓存类型 V", name_en="Cache Type V",
            desc_zh="Value 缓存的数据类型",
            desc_en="Data type for Value cache",
            help_zh="指定 KV 缓存中 Value 部分的数据类型。使用较低精度的类型（如 q8_0, q4_0）"
                    "可以减少内存占用，但可能略微影响质量。f16 或 f32 精度最高但内存开销大。",
            help_en="Specify the data type for the Value part of KV cache. Using lower precision "
                    "types (like q8_0, q4_0) reduces memory usage but may slightly affect quality. "
                    "f16 or f32 offer highest precision but with higher memory cost.",
            param_type=ParamType.STRING,
            tab=ParamTab.CONTEXT, order=207,
        ))

        # ================================================================
        # 批次 (Batch) 标签页
        # ================================================================
        self.register(ParamDefinition(
            key="-b",
            name_zh="批大小", name_en="Batch Size",
            desc_zh="物理批处理大小（token 数）",
            desc_en="Physical batch size in tokens",
            help_zh="推理时每个批次的 token 数量。较大的值可以提高 GPU 利用率从而提升速度，"
                    "但会增加显存占用。对于有大量并行请求的服务器场景，适当增大此值。"
                    "推荐值: 512, 1024, 2048, 4096。",
            help_en="Number of tokens per batch during inference. Larger values can improve "
                    "GPU utilization and speed but increase VRAM usage. Increase appropriately "
                    "for server scenarios with many parallel requests. "
                    "Recommended values: 512, 1024, 2048, 4096.",
            param_type=ParamType.INT,
            default_value=2048,
            tab=ParamTab.BATCH, order=301,
        ))
        self.register(ParamDefinition(
            key="-ub",
            name_zh="用户批大小", name_en="User Batch Size",
            desc_zh="每个用户请求的最大批大小（token 数）",
            desc_en="Maximum batch size per user request in tokens",
            help_zh="限制单个用户请求在批处理中占用的最大 token 数。"
                    "有助于在多用户场景中防止单个请求独占计算资源。",
            help_en="Limit the maximum number of tokens a single user request can occupy in a "
                    "batch. Helps prevent a single request from monopolizing compute resources "
                    "in multi-user scenarios.",
            param_type=ParamType.INT,
            tab=ParamTab.BATCH, order=302,
        ))
        self.register(ParamDefinition(
            key="-np",
            name_zh="并行序列数", name_en="Parallel Sequences",
            desc_zh="同时处理的并行序列（对话）数量",
            desc_en="Number of parallel sequences to process simultaneously",
            help_zh="在服务器模式下，同时处理的并行序列/对话数量。"
                    "增加此值可以提高并发吞吐量，但会增加内存占用。"
                    "对于交互式聊天，1 通常足够；对于批处理场景可以增加。",
            help_en="In server mode, the number of parallel sequences/conversations processed "
                    "simultaneously. Increasing this value improves concurrent throughput "
                    "but increases memory usage. 1 is usually sufficient for interactive chat; "
                    "increase for batch processing scenarios.",
            param_type=ParamType.INT,
            default_value=1,
            tab=ParamTab.BATCH, order=303,
        ))
        self.register(ParamDefinition(
            key="--ubatch-size",
            name_zh="ubatch 大小", name_en="ubatch Size",
            desc_zh="虚拟批处理大小（token 数）",
            desc_en="Virtual batch size in tokens",
            help_zh="虚拟批处理大小。ubatch 是实际发送到计算单元的最小单位。"
                    "通常 ubatch-size 应小于或等于 batch size。"
                    "调整此值可以在延迟和吞吐量之间取得平衡。",
            help_en="Virtual batch size. ubatch is the minimum unit sent to the compute unit. "
                    "Typically, ubatch-size should be less than or equal to batch size. "
                    "Adjusting this value allows balancing between latency and throughput.",
            param_type=ParamType.INT,
            tab=ParamTab.BATCH, order=304,
        ))
        self.register(ParamDefinition(
            key="--cont-batching",
            name_zh="连续批处理", name_en="Continuous Batching",
            desc_zh="启用连续批处理模式",
            desc_en="Enable continuous batching mode",
            help_zh="启用连续批处理（也称为 in-flight batching），允许在处理过程中动态添加新请求。"
                    "相比静态批处理，连续批处理能显著提高服务器模式下的吞吐量和资源利用率。",
            help_en="Enable continuous batching (also known as in-flight batching), allowing new "
                    "requests to be dynamically added during processing. Compared to static "
                    "batching, continuous batching significantly improves throughput and "
                    "resource utilization in server mode.",
            param_type=ParamType.BOOL,
            default_value=True,
            tab=ParamTab.BATCH, order=305,
        ))

        # ================================================================
        # 服务器 (Server) 标签页
        # ================================================================
        self.register(ParamDefinition(
            key="-h",
            name_zh="主机地址", name_en="Host",
            desc_zh="服务器监听的主机地址",
            desc_en="Server listening host address",
            help_zh="指定 HTTP 服务器绑定的 IP 地址。127.0.0.1 仅允许本地访问，"
                    "0.0.0.0 允许所有网络接口访问。在生产环境中使用 0.0.0.0 时请确保配置了防火墙和认证。",
            help_en="Specify the IP address for the HTTP server to bind to. 127.0.0.1 allows "
                    "local access only, 0.0.0.0 allows access from all network interfaces. "
                    "Ensure firewall and authentication are configured when using 0.0.0.0 in production.",
            param_type=ParamType.STRING,
            default_value="127.0.0.1",
            tab=ParamTab.SERVER, order=401,
        ))
        self.register(ParamDefinition(
            key="-p",
            name_zh="端口", name_en="Port",
            desc_zh="服务器监听的端口号",
            desc_en="Server listening port number",
            help_zh="指定 HTTP 服务器的端口号。默认 8080。确保端口未被其他程序占用。"
                    "如果以非 root 用户运行，通常只能使用 1024 以上的端口。",
            help_en="Specify the HTTP server port number. Default is 8080. Ensure the port is "
                    "not in use by other programs. Non-root users typically can only use ports "
                    "above 1024.",
            param_type=ParamType.INT,
            default_value=8080,
            tab=ParamTab.SERVER, order=402,
        ))
        self.register(ParamDefinition(
            key="--timeout",
            name_zh="超时时间", name_en="Timeout",
            desc_zh="服务器请求超时时间（毫秒）",
            desc_en="Server request timeout in milliseconds",
            help_zh="设置服务器等待请求完成的超时时间。超过此时间后，服务器将终止该请求。"
                    "对于较长的生成任务，需要设置较大的超时值。默认为 300000 毫秒（5分钟）。",
            help_en="Set the timeout for server requests. After this time, the server will "
                    "terminate the request. Longer generation tasks require larger timeout values. "
                    "Default is 300000 milliseconds (5 minutes).",
            param_type=ParamType.INT,
            default_value=300000,
            tab=ParamTab.SERVER, order=403,
        ))
        self.register(ParamDefinition(
            key="--api-key",
            name_zh="API 密钥", name_en="API Key",
            desc_zh="用于 API 认证的密钥",
            desc_en="API key for authentication",
            help_zh="设置 API 访问密钥。启用后，客户端必须在请求中携带此密钥才能访问 API。"
                    "通过 HTTP header 中的 Authorization 字段传递。"
                    "强烈建议在生产环境中启用此选项以保护服务。",
            help_en="Set the API access key. When enabled, clients must include this key in "
                    "their requests to access the API. Passed via the Authorization HTTP header. "
                    "It is strongly recommended to enable this option in production environments.",
            param_type=ParamType.STRING,
            tab=ParamTab.SERVER, order=404,
        ))
        self.register(ParamDefinition(
            key="--cors-origins",
            name_zh="CORS 来源", name_en="CORS Origins",
            desc_zh="允许的跨域来源（逗号分隔）",
            desc_en="Allowed cross-origin sources (comma-separated)",
            help_zh="设置允许跨域请求的来源列表。例如: http://localhost:3000,https://example.com。"
                    "在 Web 前端调用 API 时通常需要配置此项。"
                    "使用 * 允许所有来源（不推荐生产环境使用）。",
            help_en="Set the list of allowed cross-origin sources. "
                    "For example: http://localhost:3000,https://example.com. "
                    "Usually required when calling the API from a web frontend. "
                    "Using * allows all origins (not recommended for production).",
            param_type=ParamType.STRING,
            tab=ParamTab.SERVER, order=405,
        ))
        self.register(ParamDefinition(
            key="--path",
            name_zh="API 路径", name_en="API Path",
            desc_zh="HTTP API 的基础路径前缀",
            desc_en="Base path prefix for the HTTP API",
            help_zh="为 API 端点设置路径前缀。例如设置 /v1 后，API 端点变为 /v1/completion 等。"
                    "主要用于版本控制和反向代理场景。",
            help_en="Set a path prefix for API endpoints. For example, with /v1 set, "
                    "endpoints become /v1/completion, etc. Mainly used for version control "
                    "and reverse proxy scenarios.",
            param_type=ParamType.STRING,
            tab=ParamTab.SERVER, order=406,
        ))
        self.register(ParamDefinition(
            key="--reuse-port",
            name_zh="重用端口", name_en="Reuse Port",
            desc_zh="启用 SO_REUSEPORT 选项",
            desc_en="Enable SO_REUSEPORT option",
            help_zh="启用 TCP SO_REUSEPORT 选项，允许快速重启服务器而不需要等待 TIME_WAIT 状态结束。"
                    "在开发和调试过程中非常有用。",
            help_en="Enable TCP SO_REUSEPORT option, allowing quick server restarts without "
                    "waiting for TIME_WAIT state to end. Very useful during development "
                    "and debugging.",
            param_type=ParamType.BOOL,
            default_value=False,
            tab=ParamTab.SERVER, order=407,
        ))
        self.register(ParamDefinition(
            key="--metrics",
            name_zh="指标", name_en="Metrics",
            desc_zh="在 /metrics 端点启用 Prometheus 格式的指标",
            desc_en="Enable Prometheus-format metrics on /metrics endpoint",
            help_zh="启用后，服务器将在 /metrics 路径暴露 Prometheus 格式的性能指标。"
                    "包括请求计数、延迟、token 生成速度等。可用于监控和告警系统集成。",
            help_en="When enabled, the server exposes Prometheus-format performance metrics "
                    "at the /metrics path. Includes request counts, latency, token generation "
                    "speed, etc. Can be used for monitoring and alerting system integration.",
            param_type=ParamType.BOOL,
            default_value=False,
            tab=ParamTab.SERVER, order=408,
        ))
        self.register(ParamDefinition(
            key="--threads-http",
            name_zh="HTTP 线程", name_en="HTTP Threads",
            desc_zh="HTTP 服务器的工作线程数",
            desc_en="Number of HTTP server worker threads",
            help_zh="HTTP 服务器的工作线程数量。增加线程数可以提高并发处理能力，"
                    "但也会增加资源消耗。对于低并发场景，默认值通常足够。",
            help_en="Number of HTTP server worker threads. Increasing thread count improves "
                    "concurrent processing capacity but also increases resource consumption. "
                    "The default value is usually sufficient for low-concurrency scenarios.",
            param_type=ParamType.INT,
            tab=ParamTab.SERVER, order=409,
        ))
        self.register(ParamDefinition(
            key="--ssl-key-file",
            name_zh="SSL 密钥文件", name_en="SSL Key File",
            desc_zh="SSL/TLS 私钥文件路径",
            desc_en="Path to the SSL/TLS private key file",
            help_zh="指定 SSL/TLS 私钥文件路径。启用 HTTPS 时需要同时提供 --ssl-key-file 和 "
                    "--ssl-cert-file。私钥文件通常为 .key 或 .pem 格式。",
            help_en="Specify the SSL/TLS private key file path. Both --ssl-key-file and "
                    "--ssl-cert-file are required for HTTPS. The key file is typically in "
                    ".key or .pem format.",
            param_type=ParamType.PATH_FILE,
            tab=ParamTab.SERVER, order=410,
        ))
        self.register(ParamDefinition(
            key="--ssl-cert-file",
            name_zh="SSL 证书文件", name_en="SSL Cert File",
            desc_zh="SSL/TLS 证书文件路径",
            desc_en="Path to the SSL/TLS certificate file",
            help_zh="指定 SSL/TLS 证书文件路径。启用 HTTPS 时需要同时提供 --ssl-key-file 和 "
                    "--ssl-cert-file。证书文件通常为 .crt、.pem 或 .cer 格式。",
            help_en="Specify the SSL/TLS certificate file path. Both --ssl-key-file and "
                    "--ssl-cert-file are required for HTTPS. The certificate file is typically "
                    "in .crt, .pem, or .cer format.",
            param_type=ParamType.PATH_FILE,
            tab=ParamTab.SERVER, order=411,
        ))

        # ================================================================
        # 日志 (Log) 标签页
        # ================================================================
        self.register(ParamDefinition(
            key="--log-disable",
            name_zh="禁用日志", name_en="Disable Log",
            desc_zh="完全禁用所有日志输出",
            desc_en="Disable all log output completely",
            help_zh="启用后，llama.cpp 将不会输出任何日志信息。适用于已经完全调试通过、"
                    "不需要运行时日志的生产环境。",
            help_en="When enabled, llama.cpp will not output any log messages. Suitable for "
                    "production environments that are fully debugged and do not need "
                    "runtime logging.",
            param_type=ParamType.BOOL,
            default_value=False,
            tab=ParamTab.LOG, order=501,
        ))
        self.register(ParamDefinition(
            key="--log-file",
            name_zh="日志文件", name_en="Log File",
            desc_zh="将日志输出写入指定文件",
            desc_en="Write log output to the specified file",
            help_zh="将所有日志信息写入指定文件而不是标准输出/错误。"
                    "便于长期保存日志和后续分析。",
            help_en="Write all log messages to the specified file instead of stdout/stderr. "
                    "Useful for long-term log preservation and subsequent analysis.",
            param_type=ParamType.PATH_FILE,
            tab=ParamTab.LOG, order=502,
        ))
        self.register(ParamDefinition(
            key="-v",
            name_zh="日志级别", name_en="Log Level",
            desc_zh="设置日志输出的详细程度",
            desc_en="Set the verbosity level of log output",
            help_zh="控制日志输出的详细程度。error: 仅输出错误; warn: 输出警告和错误; "
                    "info: 输出一般信息（默认）; debug: 输出所有调试信息。"
                    "调试问题时建议使用 debug 级别。",
            help_en="Control the verbosity of log output. error: errors only; warn: warnings "
                    "and errors; info: general information (default); debug: all debug info. "
                    "debug level is recommended when troubleshooting.",
            param_type=ParamType.CHOICE,
            default_value="info",
            choices=["error", "warn", "info", "debug"],
            tab=ParamTab.LOG, order=503,
        ))
        self.register(ParamDefinition(
            key="--log-prefix",
            name_zh="日志前缀", name_en="Log Prefix",
            desc_zh="在每条日志前添加前缀标识",
            desc_en="Add a prefix identifier before each log line",
            help_zh="启用后，每条日志消息前会添加 llama_server 前缀，方便从混合输出中过滤日志。",
            help_en="When enabled, a llama_server prefix is added before each log message, "
                    "making it easy to filter logs from mixed output.",
            param_type=ParamType.BOOL,
            default_value=False,
            tab=ParamTab.LOG, order=504,
        ))
        self.register(ParamDefinition(
            key="--log-timestamps",
            name_zh="日志时间戳", name_en="Log Timestamps",
            desc_zh="在每条日志中包含时间戳",
            desc_en="Include timestamps in each log line",
            help_zh="启用后，每条日志消息会包含精确的时间戳，便于分析日志时间序列和性能问题。",
            help_en="When enabled, each log message includes a precise timestamp, facilitating "
                    "analysis of log time series and performance issues.",
            param_type=ParamType.BOOL,
            default_value=False,
            tab=ParamTab.LOG, order=505,
        ))

        # ================================================================
        # 高级 (Advanced) 标签页
        # ================================================================
        self.register(ParamDefinition(
            key="-t",
            name_zh="线程数", name_en="Threads",
            desc_zh="CPU 推理使用的线程数",
            desc_en="Number of threads for CPU inference",
            help_zh="指定 CPU 推理使用的线程数。默认 -1 表示自动检测。"
                    "设置为 0 表示使用所有可用核心。对于纯 CPU 推理，"
                    "通常设置为物理核心数。在混合 CPU+GPU 模式下，"
                    "线程数不宜过多，因为大部分计算在 GPU 上完成。",
            help_en="Specify the number of threads for CPU inference. Default -1 means "
                    "auto-detect. 0 means use all available cores. For pure CPU inference, "
                    "usually set to the number of physical cores. In hybrid CPU+GPU mode, "
                    "threads should not be excessive as most computation is on GPU.",
            param_type=ParamType.INT,
            default_value=-1,
            tab=ParamTab.ADVANCED, order=601,
        ))
        self.register(ParamDefinition(
            key="-tb",
            name_zh="批处理线程", name_en="Batch Threads",
            desc_zh="批处理使用的线程数",
            desc_en="Number of threads for batch processing",
            help_zh="指定批处理操作使用的线程数。仅在纯 CPU 推理时有效。"
                    "默认 -1 表示与主线程数相同。",
            help_en="Specify the number of threads for batch processing operations. "
                    "Only effective for pure CPU inference. Default -1 means same as main threads.",
            param_type=ParamType.INT,
            default_value=-1,
            tab=ParamTab.ADVANCED, order=602,
        ))
        self.register(ParamDefinition(
            key="--mlock",
            name_zh="内存锁定", name_en="Memory Lock",
            desc_zh="将模型数据锁定在物理内存中，防止被交换到磁盘",
            desc_en="Lock model data in physical memory to prevent swapping to disk",
            help_zh="启用后，使用 mlock 将模型数据锁定在物理内存（RAM）中。"
                    "可以防止操作系统将模型数据交换到虚拟内存（磁盘交换分区），"
                    "从而避免因内存交换导致的严重性能下降。"
                    "需要足够的物理内存来容纳模型。",
            help_en="When enabled, uses mlock to lock model data in physical memory (RAM). "
                    "Prevents the OS from swapping model data to virtual memory (disk swap), "
                    "avoiding severe performance degradation caused by memory swapping. "
                    "Requires sufficient physical memory to hold the model.",
            param_type=ParamType.BOOL,
            default_value=False,
            tab=ParamTab.ADVANCED, order=603,
        ))
        self.register(ParamDefinition(
            key="--mmap",
            name_zh="内存映射", name_en="Memory Map",
            desc_zh="使用内存映射方式加载模型",
            desc_en="Load the model using memory mapping",
            help_zh="使用 mmap 将模型文件映射到内存。这允许操作系统按需加载模型数据，"
                    "减少初始加载时间和内存使用。但在某些系统上可能降低性能。"
                    "默认启用。如果遇到性能问题，可以尝试关闭。",
            help_en="Use mmap to map the model file into memory. This allows the OS to load "
                    "model data on demand, reducing initial load time and memory usage. "
                    "However, it may reduce performance on some systems. Enabled by default. "
                    "If you experience performance issues, try disabling it.",
            param_type=ParamType.BOOL,
            default_value=True,
            tab=ParamTab.ADVANCED, order=604,
        ))
        self.register(ParamDefinition(
            key="-fa",
            name_zh="Flash Attention", name_en="Flash Attention",
            desc_zh="启用 Flash Attention 加速注意力计算",
            desc_en="Enable Flash Attention to accelerate attention computation",
            help_zh="Flash Attention 是一种优化注意力计算的技术，可以显著降低内存使用并提高速度。"
                    "需要硬件和编译支持。在支持的硬件上推荐启用。",
            help_en="Flash Attention is an attention computation optimization technique that "
                    "significantly reduces memory usage and improves speed. Requires hardware "
                    "and compilation support. Recommended to enable on supported hardware.",
            param_type=ParamType.BOOL,
            default_value=False,
            tab=ParamTab.ADVANCED, order=605,
        ))
        self.register(ParamDefinition(
            key="--numa",
            name_zh="NUMA", name_en="NUMA",
            desc_zh="启用 NUMA 优化（多插槽服务器）",
            desc_en="Enable NUMA optimization (multi-socket servers)",
            help_zh="在 NUMA 架构的多插槽服务器上启用优化。"
                    "NUMA 优化可以改善多插槽系统的内存访问延迟。"
                    "普通台式机和笔记本通常只有一个 NUMA 节点，不需要此选项。",
            help_en="Enable optimization on NUMA architecture multi-socket servers. "
                    "NUMA optimization can improve memory access latency on multi-socket systems. "
                    "Typical desktops and laptops have only one NUMA node and do not need this option.",
            param_type=ParamType.BOOL,
            default_value=False,
            tab=ParamTab.ADVANCED, order=606,
        ))
        self.register(ParamDefinition(
            key="--temp",
            name_zh="温度", name_en="Temperature",
            desc_zh="采样温度，控制生成的随机性",
            desc_en="Sampling temperature, controls randomness of generation",
            help_zh="控制模型生成文本的随机性程度。较低的值（如 0.1-0.3）使输出更确定和集中，"
                    "较高的值（如 0.7-1.0）使输出更多样和创造性。"
                    "0 表示贪婪解码（始终选择概率最高的 token）。"
                    "推荐起始值: 0.8",
            help_en="Control the randomness of model text generation. Lower values (0.1-0.3) "
                    "make output more deterministic and focused, higher values (0.7-1.0) make "
                    "output more diverse and creative. 0 means greedy decoding (always select "
                    "the highest probability token). Recommended starting value: 0.8.",
            param_type=ParamType.FLOAT,
            default_value=0.8,
            tab=ParamTab.ADVANCED, order=607,
        ))
        self.register(ParamDefinition(
            key="--top-k",
            name_zh="Top-K", name_en="Top-K",
            desc_zh="限制采样时考虑的候选 token 数量",
            desc_en="Limit the number of candidate tokens considered during sampling",
            help_zh="仅从概率最高的 K 个 token 中进行采样。减少候选范围可以避免低概率的不合理 token，"
                    "但过小的 K 值可能导致输出重复。推荐值: 40。"
                    "设置为 0 表示不限制（使用所有 token）。",
            help_en="Only sample from the top K most probable tokens. Reducing the candidate "
                    "range avoids low-probability unreasonable tokens, but too small a K value "
                    "may cause repetitive output. Recommended value: 40. "
                    "Set to 0 to disable (use all tokens).",
            param_type=ParamType.INT,
            default_value=40,
            tab=ParamTab.ADVANCED, order=608,
        ))
        self.register(ParamDefinition(
            key="--top-p",
            name_zh="Top-P", name_en="Top-P",
            desc_zh="核采样概率阈值，限制候选 token 的累积概率",
            desc_en="Nucleus sampling probability threshold",
            help_zh="仅从累积概率不超过 P 的最小 token 集合中采样。"
                    "Top-P 采样比 Top-K 更灵活，可以动态调整候选集大小。"
                    "推荐值: 0.95。设置为 1.0 表示不限制。",
            help_en="Only sample from the smallest set of tokens whose cumulative probability "
                    "does not exceed P. Top-P sampling is more flexible than Top-K, dynamically "
                    "adjusting the candidate set size. Recommended value: 0.95. "
                    "Set to 1.0 to disable.",
            param_type=ParamType.FLOAT,
            default_value=0.95,
            tab=ParamTab.ADVANCED, order=609,
        ))
        self.register(ParamDefinition(
            key="--min-p",
            name_zh="Min-P", name_en="Min-P",
            desc_zh="最小概率阈值，过滤低于该阈值的 token",
            desc_en="Minimum probability threshold, filter tokens below this threshold",
            help_zh="过滤掉概率低于 top token 概率乘以 min-p 比例的 token。"
                    "例如 min-p=0.05 且 top token 概率为 0.9 时，过滤掉概率低于 0.045 的 token。"
                    "这是一种自适应的采样过滤方法。",
            help_en="Filter out tokens with probability below top_token_probability * min-p. "
                    "For example, with min-p=0.05 and top token probability 0.9, "
                    "tokens below 0.045 are filtered. This is an adaptive sampling filter.",
            param_type=ParamType.FLOAT,
            tab=ParamTab.ADVANCED, order=610,
        ))
        self.register(ParamDefinition(
            key="--tfs",
            name_zh="TFS", name_en="TFS",
            desc_zh="尾随自由度采样（Tail Free Sampling）",
            desc_en="Tail Free Sampling",
            help_zh="TFS 根据token概率分布的形状进行过滤，减少尾部低概率token的影响。"
                    "值越接近 1.0 表示过滤越少，越接近 0.0 表示过滤越多。"
                    "推荐范围: 0.95 - 1.0。",
            help_en="TFS filters based on the shape of the token probability distribution, "
                    "reducing the influence of low-probability tail tokens. "
                    "Values closer to 1.0 mean less filtering, closer to 0.0 mean more filtering. "
                    "Recommended range: 0.95 - 1.0.",
            param_type=ParamType.FLOAT,
            tab=ParamTab.ADVANCED, order=611,
        ))
        self.register(ParamDefinition(
            key="--typical",
            name_zh="Typical", name_en="Typical",
            desc_zh="局部典型采样（Locally Typical Sampling）",
            desc_en="Locally Typical Sampling",
            help_zh="基于信息论选择信息量典型的 token，而非简单按概率排序。"
                    "可以生成更自然、更接近人类文本的输出。"
                    "值越接近 1.0 表示过滤越少，越接近 0.0 表示过滤越多。",
            help_en="Select tokens based on information-theoretic typicality rather than simple "
                    "probability ranking. Can generate more natural, human-like text. "
                    "Values closer to 1.0 mean less filtering, closer to 0.0 mean more filtering.",
            param_type=ParamType.FLOAT,
            tab=ParamTab.ADVANCED, order=612,
        ))
        self.register(ParamDefinition(
            key="--repeat-penalty",
            name_zh="重复惩罚", name_en="Repeat Penalty",
            desc_zh="对已生成的 token 施加重复惩罚",
            desc_en="Apply repetition penalty to already generated tokens",
            help_zh="降低已经出现过的 token 被再次选择的概率。值大于 1.0 减少重复，"
                    "小于 1.0 增加重复。推荐值: 1.1 - 1.2。"
                    "这是控制输出重复性最常用的参数之一。",
            help_en="Reduce the probability of selecting tokens that have already appeared. "
                    "Values greater than 1.0 reduce repetition, less than 1.0 increase it. "
                    "Recommended values: 1.1 - 1.2. One of the most commonly used parameters "
                    "for controlling output repetition.",
            param_type=ParamType.FLOAT,
            default_value=1.1,
            tab=ParamTab.ADVANCED, order=613,
        ))
        self.register(ParamDefinition(
            key="--no-penalize-nl",
            name_zh="不惩罚换行", name_en="No Penalize NL",
            desc_zh="不对换行符施加重复惩罚",
            desc_en="Do not apply repetition penalty to newline tokens",
            help_zh="启用后，换行符不受重复惩罚的影响。"
                    "如果模型在不该换行的地方频繁换行，保持此选项关闭。"
                    "如果模型输出过于紧凑、段落不够分明，可以启用此选项。",
            help_en="When enabled, newline tokens are not affected by repetition penalty. "
                    "Keep this option disabled if the model breaks lines too frequently. "
                    "Enable if the model output is too compact and lacks paragraph separation.",
            param_type=ParamType.BOOL,
            default_value=False,
            tab=ParamTab.ADVANCED, order=614,
        ))
        self.register(ParamDefinition(
            key="--seed",
            name_zh="种子", name_en="Seed",
            desc_zh="随机数生成器种子，用于可重复生成",
            desc_en="Random number generator seed for reproducible generation",
            help_zh="设置随机数种子以确保生成的可重复性。相同种子和相同输入会产生完全相同的输出。"
                    "默认 -1 表示使用随机种子（每次生成结果不同）。"
                    "调试和测试时可以使用固定种子。",
            help_en="Set random seed to ensure reproducible generation. The same seed and input "
                    "will produce identical output. Default -1 means random seed (different "
                    "results each time). Use a fixed seed for debugging and testing.",
            param_type=ParamType.INT,
            default_value=-1,
            tab=ParamTab.ADVANCED, order=615,
        ))

    def get_all_params(self):
        return sorted(self._params.values(), key=lambda p: p.order)

    def get_params_by_tab(self, tab):
        return sorted(
            [p for p in self._params.values() if p.tab == tab],
            key=lambda p: p.order
        )

    def get_param(self, key):
        return self._params.get(key)

    def register(self, param_def):
        self._params[param_def.key] = param_def
