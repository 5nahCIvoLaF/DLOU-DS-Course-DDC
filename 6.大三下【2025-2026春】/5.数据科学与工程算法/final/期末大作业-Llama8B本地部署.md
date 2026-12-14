实验目的：

1. 掌握开源大语言模型的本地部署流程，完成Llama-3.1-8B-Instruct模型在消费级GPU上的4-bit量化加载与推理环境搭建。

2. 理解BitsAndBytes量化配置中NF4量化、双重量化及计算精度等核心参数的作用原理与选择依据。

3. 通过代码生成、概念对比与创意写作三类任务，评估本地部署模型在多语言、多场景下的推理质量与实用性。

4. 分析本地部署大语言模型在数据隐私、硬件门槛与模型能力等方面的优势与局限，形成对本地小模型适用场景的客观认识。

实验原理：

## 1 模型选择

### 1.1 大语言模型概述

大语言模型是基于Transformer架构、通过在海量文本数据上进行自监督预训练而获得的生成式语言模型。其核心机制是自注意力，通过计算序列中任意两个位置之间的关联权重，实现对长距离上下文依赖的建模。

在预训练阶段，模型以"预测下一个token"为目标，通过最大化训练语料的似然函数优化参数，从而习得语言的统计规律与知识表征。预训练完成后，通常还需经过指令微调与人类反馈强化学习等对齐阶段，使模型能够遵循用户指令并生成安全、有用的回复。

当前开源大语言模型生态中，Meta发布的Llama系列、阿里云的Qwen系列以及Mistral系列等均具有广泛影响力。这些模型在参数规模上从数十亿到数百亿不等，在语言能力、推理性能与部署成本之间存在不同的权衡。选择合适的模型需综合考虑参数量与硬件资源的匹配度、模型的语言覆盖范围、指令跟随能力以及社区生态支持等因素。

### 1.2 Llama-3.1-8B-Instruct模型

本实验选用unsloth/Llama-3.1-8B-Instruct作为部署对象。该模型是Meta发布的Llama 3.1系列中参数量为80亿的指令微调版本，由unsloth团队针对推理效率进行了优化。选择该模型的理由如下。

第一，参数量与硬件资源匹配。8B参数规模在4-bit量化后模型权重约占约4.8GB显存，加上KV缓存与计算开销，整体显存占用可控制在6GB以内，能够在8GB显存的消费级GPU（如RTX 4060 Laptop）上运行。相比之下，FP16精度加载同一模型需约16GB显存，远超消费级硬件承载能力。

第二，指令微调保障对话质量。Instruct版本经过指令微调与人类偏好对齐训练，具备较强的指令跟随能力，能够按照用户提示的结构与要求生成回复，适用于对话、代码生成、知识问答等多种任务场景。

第三，中英双语支持。Llama 3.1在训练数据中显著增加了多语种语料的比例，对中文与英文均具备良好的理解与生成能力，能够覆盖本实验所涉及的中文代码生成、英文概念对比及中文创意写作三类测试任务。

第四，unsloth优化版本的优势。unsloth对原始模型权重进行了推理优化，加载速度更快，显存占用更低，同时保持了与原始模型等价的输出质量。

### 1.3 模型量化原理

将8B参数模型部署至消费级GPU的核心技术手段是模型量化。量化是指将模型权重从高精度数值表示映射到低精度数值表示的过程，以牺牲少量精度为代价大幅降低显存占用与计算开销。

本实验采用BitsAndBytes提供的4-bit量化方案，其核心配置包括以下要素。量化类型选用NF4（NormalFloat4），该数据类型基于权重分布服从正态分布的先验假设，通过等频分箱策略将浮点数值映射至4-bit整数，相比直接截断的FP4量化能够保留更多的信息保真度。

计算精度设为float16，即在推理时将4-bit权重反量化回16-bit浮点数进行矩阵运算，兼顾显存节省与计算精度。此外，启用双重量化对量化常数本身进行二次压缩，可额外节省约0.4GB显存。经量化处理后，模型权重从原始FP16的约16GB压缩至约4.8GB，压缩比约为3.3倍，使8B模型在8GB显存设备上的部署成为可能。

## 2 所使用的框架

### 2.1 PyTorch深度学习框架

PyTorch是由Meta AI研究院开发的开源深度学习框架，以其动态计算图机制与Python原生编程风格成为学术界与工业界的主流选择。本实验使用PyTorch 2.12.0，配合CUDA 12.6实现GPU加速推理。PyTorch在本实验中承担以下职责：提供张量计算与自动微分的基础运算能力；通过CUDA后端将模型推理运算调度至GPU执行；通过torch.no_grad()上下文管理器在推理阶段禁用梯度计算，从而减少显存占用并加速前向传播；通过torch.cuda模块提供GPU显存监控接口，用于量化模型加载后的显存占用分析。

### 2.2 HuggingFace Transformers模型库

HuggingFace Transformers是当前最为广泛使用的大语言模型加载与推理框架，提供了统一的API接口访问数千种预训练模型。本实验使用Transformers 5.9.0版本，核心功能包括以下方面。

AutoModelForCausalLM.from_pretrained方法实现了模型的自动化加载流程，包括权重文件下载、模型架构识别、权重映射与设备分配。通过device_map="auto"参数，框架根据可用GPU显存自动规划模型各层的设备分配策略，无需手动指定。

AutoTokenizer负责文本的分词与编码，将原始字符串转换为模型可接受的token ID序列，并在生成后将输出token解码为可读文本。apply_chat_template方法按照模型特定的对话格式（如Llama 3的<|begin_of_text|><|start_header_id|>...标记体系）将用户消息与系统提示组装为结构化输入，确保模型能够正确识别对话角色与轮次边界。

### 2.3 BitsAndBytes量化引擎

BitsAndBytes是为大语言模型量化而设计的轻量级加速库，深度集成于HuggingFace Transformers生态中。本实验通过BitsAndBytesConfig配置类定义量化参数，在模型加载时由Transformers自动调用BitsAndBytes后端执行权重的在线量化与存储。该引擎支持NF4与FP4两种4-bit量化类型、双重量化以及多种计算精度设置，能够在不修改模型源代码的前提下实现透明的量化加载，是当前开源社区中消费级GPU部署大语言模型的事实标准方案。

### 2.4 框架间的协作关系

上述三个框架在本实验中形成分层协作的体系结构：PyTorch作为底层计算引擎提供GPU加速的张量运算能力；BitsAndBytes作为量化中间件在模型加载阶段将FP16权重压缩为4-bit表示，并在推理时按需反量化；HuggingFace Transformers作为上层应用框架统一调度模型下载、分词编码、对话模板构建、生成解码与显存监控等完整推理流程。

实验设备：

电脑

实验内容及步骤：

## 第一章  模型的部署与加载

### 1.1 环境准备

本实验在本地Windows系统上搭建Python虚拟环境，硬件平台为NVIDIA RTX 4060 Laptop GPU（8GB显存）。

首先创建Python 3.12虚拟环境并激活，随后安装核心依赖包。关键依赖及其版本如下：PyTorch 2.12.0+cu126、Transformers 5.9.0、BitsAndBytes、huggingface_hub。安装完成后，通过pip list命令确认各依赖版本与CUDA工具链的兼容性。

### 1.2 GPU环境检测

在加载模型之前，首先检测GPU的可用性与显存容量，以确认硬件条件满足量化部署的最低要求，如代码1.1所示。

```text
import torch
if torch.cuda.is_available():
    gpu_name = torch.cuda.get_device_name(0)
    gpu_mem = torch.cuda.get_device_properties(0).total_memory / (1024**3)
    print(f"GPU: {gpu_name}")
    print(f"显存: {gpu_mem:.2f} GB")
else:
print("CUDA不可用，请检查GPU驱动与CUDA安装")
```

*代码1.1*

![](media/ll-fig01.jpeg)

图1.1展示了代码1.1的运行结果。由图1.1可以看到，python正确识别了系统的显卡型号和相关参数等。

![](media/ll-fig02.png)

*图1.1*

运行后终端输出GPU名称为"NVIDIA GeForce RTX 4060 Laptop GPU"，显存容量为8.0GB，确认CUDA可用且显存满足4-bit量化部署的基本要求。

### 1.3 4-bit量化配置

8B参数模型在FP16精度下需约16GB显存，远超本实验8GB显存的硬件条件。因此，采用BitsAndBytes提供的4-bit量化方案，将模型权重压缩至可加载的范围。量化配置的实现如代码1.2所示。

```text
from transformers import BitsAndBytesConfig
quantization_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_use_double_quant=True,
    bnb_4bit_compute_dtype=torch.float16
)
```

*代码1.2*

各参数的选择依据如下：load_in_4bit=True启用4-bit量化加载，将权重从FP16压缩至4-bit，显存占用从约16GB降至约4.8GB；bnb_4bit_quant_type="nf4"选用NormalFloat4量化类型，该类型基于权重服从正态分布的先验，通过等频分箱策略实现信息保真度优于FP4的量化效果；bnb_4bit_use_double_quant=True启用双重量化，对量化常数本身进行二次压缩，额外节省约0.4GB显存；bnb_4bit_compute_dtype=torch.float16指定推理时将4-bit权重反量化为float16进行计算，在保持计算精度的同时避免float32带来的额外显存开销。

### 1.4 模型下载

使用huggingface_hub的snapshot_download函数从HuggingFace模型仓库拉取模型文件，支持断点续传，如代码1.3所示。

```text
from huggingface_hub import snapshot_download
model_id = "unsloth/Llama-3.1-8B-Instruct"
local_dir = "models/Meta-Llama-3.1-8B-Instruct"
snapshot_download(
    repo_id=model_id,
    local_dir=local_dir,
    resume_download=True
)
```

*代码1.3*

下载过程共拉取13个文件，包括模型权重（safetensors格式）、分词器配置、模型配置文件等，总计约15GB。首次下载耗时约15分48秒，模型文件缓存至本地models/Meta-Llama-3.1-8B-Instruct目录，后续加载时无需重复下载。

由于在进行实验时已经下载好了模型，故这里直接跳过了模型下载的步骤，只对下载好的模型进行了验证，如图1.2所示。

![](media/ll-fig03.png)

*图1.2*

### 1.5 模型加载与显存初测

模型下载完成后，分别加载分词器与量化模型。分词器负责将输入文本转换为token ID序列，模型负责根据输入序列生成后续token，具体加载如代码1.4所示。

```text
from transformers import AutoTokenizer, AutoModelForCausalLM
tokenizer = AutoTokenizer.from_pretrained(local_dir)
model = AutoModelForCausalLM.from_pretrained(
    local_dir,
    quantization_config=quantization_config,
    device_map="auto"
)
```

*代码1.4*

device_map="auto"参数使框架根据可用GPU显存自动规划模型各层的设备分配，无需手动指定。加载完成后，通过torch.cuda.memory_allocated()与torch.cuda.max_memory_allocated()检测显存占用情况。加载后显存占用为5.32GB，峰值占用为5.41GB，在8GB显存范围内留有约2.5GB余量，满足后续推理的显存需求。

![](media/ll-fig04.png)

图1.3展示了代码1.4的运行结果。

![](media/ll-fig05.png)

*图1.3*

### 1.6 对话函数设计

为统一测试流程，封装一个通用的对话推理函数，负责消息格式化、模型推理与输出解码。

该函数的设计要点如下：apply_chat_template按照Llama 3 Instruct的对话格式将用户消息封装为结构化输入，return_dict=False确保返回token ID张量而非字典对象；torch.no_grad()在推理阶段禁用梯度计算，减少显存占用；temperature与top_p参数控制生成的随机性与多样性；解码时仅提取新生成的token部分，跳过输入prompt与特殊标记。

![](media/ll-fig06.png)

图1.4的输出内容表示模型运行成功。

![](media/ll-fig07.png)

*图1.4*

## 第二章 实验过程中遇到的问题和解决方法

### 2.1 问题一：BatchEncoding无shape属性

在首次运行model.generate()时，程序崩溃并抛出AttributeError，提示BatchEncoding对象没有shape属性。经逐行调试定位，发现tokenizer.apply_chat_template()的返回值类型与预期不符：在Transformers 5.9.0版本中，该函数默认return_dict=True，返回的是BatchEncoding字典对象，而model.generate()要求输入为torch.Tensor类型的token ID张量。二者类型不匹配导致模型在尝试访问张量的shape属性时失败。

解决方法是在调用apply_chat_template时显式设置return_dict=False，使函数直接返回token ID列表而非字典对象，随后手动通过torch.tensor()将其转换为张量并移至模型所在设备。修改前后代码对比如代码2.1所示。

```text
# 修改前（报错）
input_ids = tokenizer.apply_chat_template(messages, add_generation_prompt=True)
# input_ids 类型为 BatchEncoding，无法传入 model.generate()

# 修改后（正常）
input_ids = tokenizer.apply_chat_template(
    messages, return_dict=False, add_generation_prompt=True
)
input_tensor = torch.tensor([input_ids]).to(model.device)
```

*代码2.1*

此问题源于Transformers库v5.x版本的API变更，apply_chat_template的默认返回行为与早期版本不同，在查阅官方文档与更新日志后确认了return_dict参数的用法。

### 2.2 问题二：total_mem属性名拼写错误

在GPU显存检测代码中，程序抛出AttributeError，提示_CudaDeviceProperties对象没有total_mem属性。经查阅PyTorch官方文档，确认正确的属性名为total_memory而非total_mem，属于编码时的拼写疏忽。修正属性名后，显存检测功能恢复正常。修改前后代码对比如代码2.2所示。

```text
# 修改前（报错）
gpu_mem = torch.cuda.get_device_properties(0).total_mem / (1024**3)
# 修改后（正常）
gpu_mem = torch.cuda.get_device_properties(0).total_memory / (1024**3)
```

*代码2.2*

实验数据及结果分析：（可以附件形式附后）

## 1 对话测试实验

本实验在Llama-3.1-8B-Instruct模型4-bit量化加载完成后，通过封装的对话函数依次执行三项测试任务，以验证模型在不同场景下的推理能力。实验硬件环境为NVIDIA GeForce RTX 4060 Laptop GPU（8.0GB显存），模型加载后显存占用5.32GB，峰值5.41GB，剩余可用显存约2.67GB，满足推理运行条件。

测试一：概念解释——深度学习中的DNN网络。输入提示为

"请详细解释深度学习中的DNN（深度神经网络）是什么，包括它的基本结构（输入层、隐藏层、输出层）、激活函数的作用、以及它与传统浅层神经网络的主要区别。"

如下两幅图所示，模型输出涵盖了基本结构（输入层、隐藏层、输出层）的逐层说明、激活函数的作用（非线性映射与特征提取）及常见激活函数列举（sigmoid、tanh、relu、softmax），以及DNN与传统浅层网络在层次结构与非线性映射能力上的区别。但输出末尾在"这使得神经网络能够"处截断，未能完整收束，系max_new_tokens=512的长度限制所致。

测试二：文本翻译——英译中。输入一段约100词的英文段落，内容涉及人工智能对世界的变革性影响及其引发的隐私、就业与伦理问题，并设置系统提示词为专业翻译角色。具体内容为

"Artificial intelligence is transforming the world at an unprecedented pace. … all of humanity rather than a privileged few."

模型输出的中文译文为：

"人工智能正在以前所未有的速度改变世界。从那些…必须开发这些技术的责任感，以确保它们对所有人类都有益，而不是仅仅对少数特权者有益。"

译文完整覆盖了原文全部语义内容，未出现遗漏，运行效果如下图所示。

测试三：创意写作——赞美太阳的短文。输入提示要求以诗意语言从太阳对生命的意义、光明与温暖、文化象征等角度撰写200字左右短文，并设置系统提示词为文学作家角色。模型输出了一篇三段式短文，分别从生命源泉、文化象征（神话、宗教、艺术）与情感意义三个层面展开，末句"它是太阳，生命的神圣之光"形成呼应式收束，输出效果如下图所示。

三项测试完成后，显存使用报告显示当前占用5.32GB，历史峰值5.47GB，GPU总显存8.0GB，剩余可用2.67GB。推理过程中单次推理增量约0.15GB，未出现显存溢出，量化模型在消费级GPU上运行稳定。

## 2 回答质量分析

针对上述三项测试的输出结果，从准确性、完整性、语言质量与局限性四个维度进行逐一分析。

### 测试一（概念解释）的质量分析

准确性方面，模型对DNN基本结构的描述正确，输入层、隐藏层、输出层的功能说明无误；激活函数的作用概括为非线性映射与特征提取，表述准确；所列举的sigmoid、tanh、relu、softmax均为常见激活函数，分类基本合理，但将relu描述为"常用于多分类问题"不够严谨，relu作为通用激活函数广泛应用于各类网络，并非专属于多分类场景。

完整性方面，模型按照提示要求覆盖了基本结构、激活函数作用及与传统浅层网络的区别三个维度，但输出末尾截断，"与传统浅层神经网络的主要区别"部分仅阐述了层次结构与非线性映射两点，未能完整展开，且缺少对梯度消失、特征层次化提取等深层差异的讨论。

语言质量方面，表述清晰、结构分明，采用了分点列举与加粗标题的格式，可读性较好。

### 测试二（文本翻译）的质量分析

准确性方面，译文忠实于原文语义，未出现事实性错误或语义偏移。"unprecedented pace"译为"前所未有的速度"、"job displacement"译为"就业流失"、"ethical decision-making"译为"伦理决策"均属准确对应。

完整性方面，原文所有句子均在译文中得到体现，无遗漏。语言质量方面，译文整体通顺，但部分表达略显直译痕迹，如"我们必须开发这些技术的责任感"一句，原文"it is crucial that we develop these technologies responsibly"的语义更接近"我们必须以负责任的方式发展这些技术"，当前译文的语序与搭配稍显生硬；"privileged few"译为"少数特权者"尚可，但"少数既得利益者"可能更贴合语境。总体而言，翻译质量在可接受范围内，但与专业人工翻译相比在流畅度与地道性上仍有差距。

### 测试三（创意写作）的质量分析

切题程度方面，模型从生命意义、光明温暖、文化象征三个角度展开，与提示要求一致。语言质量方面，使用了"璀璨的宝石""母亲的怀抱""神圣之光"等比喻与意象，具备一定的诗意表达，但整体语言模式较为程式化，三段均采用"它是……"的排比结构，变化不足；"让我们感受到"这一句式在第二、三段中重复出现三次，用词多样性欠缺。

创意性方面，所选取的文化象征角度（神话、宗教、艺术）较为常规，缺乏独特的视角或出人意料的意象组合。

篇幅方面，输出约200字，符合提示要求。

综合三项测试，Llama-3.1-8B-Instruct在4-bit量化条件下展现了对中文与英文的理解与生成能力，在概念解释、文本翻译与创意写作三类任务上均能产出基本可用的输出。但模型在回答的深度与严谨性上存在不足，概念解释中有个别表述不够精确；翻译在流畅度与地道性上有提升空间；创意写作的语言多样性与独特性较为有限。这些局限与8B参数量的模型容量以及4-bit量化带来的精度损失均有关系。

## 3 总结与反思

### 3.1 本地部署的优缺点

本地部署大语言模型具有以下优点。

第一，数据隐私有保障。所有推理计算均在本地GPU上完成，用户输入的提示词与模型输出均不经过网络传输，不存在数据泄露风险，适用于涉及内部文档、个人笔记等敏感信息的对话场景。

第二，无网络延迟。模型加载至显存后，推理过程无需网络通信，响应速度仅受本地计算能力制约，在离线环境下亦可正常使用。

第三，零使用成本。模型一旦下载至本地，后续推理不产生任何API调用费用，硬件为一次性投入，长期使用成本低于按量计费的云端API服务。

第四，高度可定制。用户可自由调整量化参数、生成参数（temperature、top_p等）、系统提示词，甚至对模型进行本地微调以适配特定领域任务。

本地部署亦存在明显缺点。

第一，硬件门槛较高。运行4-bit量化的8B模型至少需要6GB以上显存的NVIDIA GPU，未量化的FP16版本则需约16GB显存，对普通用户的硬件条件构成限制。

第二，模型能力受限。8B参数规模远小于GPT-4等云端大模型，在复杂推理、长文本理解与高质量创意生成等任务上存在显著差距。

第三，部署复杂度不容忽视。CUDA工具链与PyTorch版本的匹配、Transformers库的API变更、量化引擎的兼容性等问题均可能造成部署障碍，对使用者的技术背景有一定要求。

第四，存储占用较大。模型文件约15GB，需占用本地磁盘空间，且若需部署多个模型则存储需求进一步增加。

### 3.2 适合本地小模型的场景

基于上述优缺点分析，本地小模型适合以下应用场景。

一是编程辅助，包括代码生成、调试与解释，此类任务对模型推理深度的要求相对有限，8B模型已能提供有价值的辅助。

二是文档摘要与翻译，对已有文本的压缩与语言转换属于模型擅长的范畴，且涉及文档隐私，本地部署具有天然优势。

三是学习与教学用途，本地部署使学习者能够直观理解大语言模型的工作原理、量化机制与推理流程，具有不可替代的教育价值。

### 3.3 展望

若硬件条件允许，可从以下方向拓展本地部署的能力边界。

第一，部署更大参数量的模型，如Llama-3.1-70B或Qwen2.5-72B，对比更大模型在推理深度、知识广度与生成质量上的提升幅度，量化评估参数规模与输出质量之间的边际效益。

第二，运行未量化的FP16/BF16精度模型，通过对比量化与未量化模型在相同提示下的输出差异，系统测量4-bit量化带来的精度损失程度。

第三，尝试多模型协作架构，部署多个不同规模或不同专长的模型，通过路由机制或投票策略实现协同推理，以提升整体输出质量。

**实验结论：**  
本实验成功在消费级GPU（RTX 4060 Laptop，8GB显存）上完成了Llama-3.1-8B-Instruct模型的4-bit量化本地部署，显存占用5.32GB，推理峰值5.47GB。三项测试表明模型具备基本的概念解释、文本翻译与创意写作能力，但存在表述不够严谨、翻译略显生硬、创意写作程式化等局限，与8B参数容量及量化精度损失有关。本地部署在数据隐私与零成本方面优势显著，但硬件门槛与模型能力受限是其主要短板。

**实验心得：**（心得体会及改进意见）  
通过本次实验完整经历了从环境搭建、量化配置、模型加载到推理测试的大模型本地部署全流程，对NF4量化与双重量化的显存压缩机制有了直观认识。今后应关注框架版本变更对代码的影响，并尝试通过微调与RAG等手段提升本地小模型在特定场景下的实用性。

## 其他插图

![](media/ll-fig08.png)

![](media/ll-fig09.png)
