实验目的：

1. 理解Transformer架构的组成与基本原理。

2. 掌握Transformer架构各模块的具体编程实现。

3. 掌握英文-中文翻译任务的数据处理流程。

4. 理解序列到序列（Seq2Seq）任务的训练策略。

实验原理：

## 1 Transformer架构概述

Transformer是一种基于注意力机制的深度学习架构，摒弃了传统循环神经网络的递归结构，通过多头自注意力等模块实现高效并行计算。其核心架构包含两个组件：编码器（Encoder）和解码器（Decoder）。根据任务需求，Transformer架构可演化为三种变体：

编码器-解码器架构：编码器将源序列映射为特征向量，解码器基于该向量生成目标序列，适用于机器翻译、文本摘要等任务，是最原始的Transformer架构。

仅编码器架构（Encoder-only）：利用多层编码器直接输出序列特征，常用于特征提取或表征学习，典型代表为BERT模型。

仅解码器架构（Decoder-only）：仅保留解码器组件，通过自回归方式生成序列，适用于文本生成、对话系统等任务，典型代表为GPT模型。

本实验实现的是编码器-解码器架构，用于英文-中文翻译任务。

## 2 位置编码

由于Transformer摒弃了递归结构，序列数据本身不包含位置信息，因此需要引入位置编码机制，将位置信息注入词向量。本实验采用原始论文中的正弦-余弦位置编码方案，即

## 3 缩放点积注意力

缩放点积注意力是多头注意力的基础计算单元，其公式为

其中，Q、K、V分别为查询、键、值矩阵，dk为键的维度。

## 4 多头注意力

多头注意力机制通过并行化多个注意力计算单元，增强模型对复杂语义的捕捉能力。其计算流程分为两步，

1.多头并行计算，对输入的查询Q、键K、值V分别通过h组可学习投影矩阵映射到低维空间，在每个头内独立执行缩放点积注意力计算，得到hi。

2.输出拼接与变换：将ℎ个头的输出按列拼接，通过输出投影矩阵Wo映射回原始维度，计算为

## 5 残差连接与层规范化

为缓解深层网络训练中的梯度消失问题并加速收敛，Transformer采用残差连接与层规范化设计，

1.残差连接：将子层输入x与输出s直接相加，即y=x+s，确保梯度能无损反向传播。

2.层规范化：对残差连接后的向量y计算均值μ和方差2σ2，通过公式进行归一化，计算为

## 6 逐位前馈网络

逐位前馈网络（FFN）本质上是一个两层多层感知机，在Transformer中负责对注意力层输出进行非线性变换：

## 7 掩码机制

Transformer中使用两种掩码，

1.Padding掩码：用于编码器和解码器的交叉注意力中，将源序列中padding位置对应的注意力分数屏蔽，防止模型关注无意义的填充词元。

2.因果掩码（Causal Mask）：用于解码器自注意力中，通过上三角矩阵屏蔽未来位置的信息，确保在训练时解码器只能关注当前及之前的位置，维持自回归特性。

实验设备：

操作系统：Linux

Python版本：3.10.8

深度学习框架：PyTorch（适配CUDA版本）

第三方库：jieba 0.42.1（中文分词）

运行设备：CPU（本实验无需GPU）

开发环境：Jupyter Notebook

实验内容及步骤：

## 第一章  数据处理

### 1.1 数据集介绍

本实验使用ManyThings.org提供的英文-中文翻译数据集，存放于/data/bigfiles/en-cn.txt文件中，共29, 909条句对。数据格式为英文原文与中文译文通过制表符\t分隔。

### 1.2 数据预处理

对原始文本进行以下预处理操作：

统一空格与大小写：将特殊空格字符替换为标准空格，将所有字符转为小写；

在单词和标点符号之间插入空格，使标点符号成为独立词元，便于后续按空格分词，如代码1.1所示。

```text
def preprocess(text):
    def no_space(char, prev_char):
        return char in set(',.!?') and prev_char != ' '
    text = text.replace('\u202f', ' ').replace('\xa0', ' ').lower()
    out = [' ' + char if i > 0 and no_space(char, text[i - 1]) else char
           for i, char in enumerate(text)]
return ''.join(out)
```

*代码1.1*

![](media/tf-fig01.jpeg)

图1.1展示了代码1.1的运行结果。

![](media/tf-fig02.wmf)

图1.1

### 1.3 分词

采用以下分词策略：

英文：按空格分词（预处理后标点已与单词分离）；

中文：使用jieba分词库进行分词。

### 1.4 词表构建

定义4个保留词元：<unk>（未见词元）、<pad>（填充词元）、<bos>（序列开始词元）、<eos>（序列结束词元）。对源语言和目标语言分别构建词元与索引的一对一映射：

源语言（英文）词表大小：7,459

目标语言（中文）词表大小：12,554

如代码1.2所示。

```text
reserved_tokens = {'unk_token': '<unk>', 'pad_token': '<pad>',
                   'bos_token': '<bos>', 'eos_token': '<eos>'}
src_idx_to_token, src_token_to_idx = build_vocab(source, reserved_tokens)
tgt_idx_to_token, tgt_token_to_idx = build_vocab(target, reserved_tokens)
```

*代码1.2*

### 1.5 数据集加载

自定义Seq2SeqDataset类，将词元序列转换为数字索引序列，统一序列长度为max_seq_len=32：不足则用<pad>填充，超出则截断。每条样本在序列末尾添加<eos>词元，如代码1.3所示。

```text
train_dataset = Seq2SeqDataset(source, target, max_seq_len,
                                src_token_to_idx, tgt_token_to_idx, reserved_tokens)
# 数据集大小：29909
```

*代码1.3*

![](media/tf-fig03.wmf)

图1.2展示了代码1.3的运行结果。

![](media/tf-fig04.wmf)

图1.2

## 第二章  Transformer模型实现

### 2.1 位置编码模块

预计算位置编码矩阵pe，forward时截取与输入序列等长的部分并相加，最后施加Dropout，如代码2.1所示。

```java
class PositionalEncoding(nn.Module):
    def __init__(self, d_model, dropout, max_seq_len):
        super().__init__()
        self.dropout = nn.Dropout(p=dropout)
        self.pe = torch.zeros(max_seq_len, d_model)
        position = torch.arange(0, max_seq_len).unsqueeze(1)
        div_term = torch.exp(
            torch.arange(0, d_model, 2) * -(math.log(10000.0) / d_model)
        )
        self.pe[:, 0::2] = torch.sin(position * div_term)
        self.pe[:, 1::2] = torch.cos(position * div_term)
        self.pe = self.pe.unsqueeze(0)

    def forward(self, X):
        X = X + self.pe[:, : X.size(1)].to(X.device)
        return self.dropout(X)
```

*代码2.1*

### 2.2 缩放点积注意力

计算QKT/dk后，通过masked_fill_将掩码位置替换为-1e9，经softmax后接近0，从而屏蔽对应位置，如代码2.2所示。

```text
def scaled_dot_product_attention(query, key, value, mask=None, dropout=None):
    d_k = query.size(-1)
    scores = torch.matmul(query, key.transpose(-2, -1)) / math.sqrt(d_k)
    if mask is not None:
        scores.masked_fill_(mask.to(scores.device), -1e9)
    attn_weights = scores.softmax(dim=-1)
    if dropout is not None:
        attn_weights = dropout(attn_weights)
return torch.matmul(attn_weights, value), attn_weights
```

*代码2.2*

### 2.3 多头注意力模块

Q/K/V经线性投影后reshape为多头形式，并行计算注意力后拼接并投影回原始维度。mask通过unsqueeze(1)扩展维度以适配多头结构，代码从略。

### 2.4 残差连接与层规范化模块

先对子层输出Y施加Dropout，再与输入X相加（残差连接），最后进行LayerNorm归一化，如代码2.3所示。

```java
class AddNorm(nn.Module):
    def __init__(self, d_in, dropout=None):
        super().__init__()
        self.dropout = nn.Dropout(p=dropout)
        self.ln = nn.LayerNorm(d_in)

    def forward(self, X, Y):
        return self.ln(self.dropout(Y) + X)
```

*代码2.3*

### 2.5 逐位前馈网络模块

两层线性变换，中间使用ReLU激活函数和Dropout，隐藏层维度为d_ff，代码从略。

### 2.6 编码器模块

编码器块（EncoderBlock）串联多头自注意力与前馈神经网络，每个子层后接残差连接与层规范化。

完整编码器（TransformerEncoder）由词嵌入层、位置编码层和N个编码器块堆叠而成。

这里给出编码器块的实现，如代码2.4所示。

```java
class EncoderBlock(nn.Module):
    def __init__(self, d_model, d_k, d_v, d_ff, num_head, dropout):
        super().__init__()
        self.attention = MultiHeadAttention(d_model, d_k, d_v, num_head, dropout)
        self.addnorm1 = AddNorm(d_model, dropout)
        self.ffn = PositionWiseFFN(d_model, d_ff, dropout)
        self.addnorm2 = AddNorm(d_model, dropout)

    def forward(self, X, mask):
        Y = self.addnorm1(X, self.attention(X, X, X, mask))
        return self.addnorm2(Y, self.ffn(Y))
```

*代码2.4*

### 2.7 解码器

解码器块（DecoderBlock）包含三个子层——掩码自注意力、编码器-解码器交叉注意力、逐位前馈网络，每个子层后接残差连接与层规范化。

完整解码器（TransformerDecoder）由词嵌入层、位置编码层、N个解码器块和线性输出层组成，代码从略。

其中，init_state方法构造解码器初始状态，包含编码器输出、编码器掩码和各层的键值缓存（初始为None）；

解码器块中的attention1为掩码自注意力（query/key/value均来自解码器），attention2为交叉注意力（query来自解码器，key/value来自编码器输出）；

键值缓存机制在推理时避免重复计算已生成token的键值表示，提升推理效率。

## 第三章  模型训练

### 3.1 超参数设置

首先设置超参数，如表3.1所示。

*表3.1*

| 超参数 | 值 | 含义 |
| --- | --- | --- |
| learning_rate | 0.001 | 学习率 |
| d_model | 64 | 模型嵌入维度 |
| d_k | 32 | 查询/键的维度 |
| d_v | 32 | 值的维度 |
| d_ff | 256 | 前馈网络隐藏层维度 |
| num_layer | 2 | 编码器/解码器堆叠层数 |
| num_head | 4 | 注意力头数 |
| max_seq_len | 32 | 最大序列长度 |
| batch_size | 64 | 批量大小 |
| dropout | 0.1 | Dropout率 |
| num_epoch | 200 | 训练轮数 |

### 3.2 训练配置

损失函数：CrossEntropyLoss(ignore_index=pad_idx)，忽略padding位置的损失计算；

优化器：Adam，学习率为0.001；

训练策略：教师强制（Teacher Forcing），解码器输入为目标序列左移一位并在开头添加<bos>词元；

编码器掩码：padding mask，形状为(batch_size, 1, 1, seq_len)，屏蔽源序列中padding位置的注意力；

解码器掩码：因果掩码（上三角矩阵），防止解码器在训练时看到未来信息。

### 3.3 训练流程

经测试，现场训练模型的时间较长，故使用实验中提供的预训练权重transformer.pt。

### 3.4 模型推理

推理过程采用自回归生成策略：

1.对输入英文句子进行分词和编码，构造编码器输入；

2.编码器前向传播，获取编码器输出；

3.初始化解码器状态，输入<bos>作为起始词元；

4.循环生成：每步将解码器输出取argmax作为下一个输入词元，直到生成<eos>或达到最大序列长度；

5.将输出索引序列转换回中文词元并拼接为翻译结果。

实验数据及结果分析：（可以附件形式附后）

加载预训练权重后，对测试输入进行翻译推理，如下图所示。

模型成功将英文"hi"翻译为中文"嗨"，翻译结果正确。

本实验实现的Transformer模型采用编码器-解码器架构，编码器负责理解英文源语言文本，解码器基于编码器输出自回归地生成中文目标语言文本。模型规模较小（d_model=64, 2层, 4头），参数量有限，适合在CPU上进行训练和推理，但翻译能力也相应受限，主要适用于短句翻译。

本实验采用教师强制策略进行训练：每步将目标序列的真实前缀（添加<bos>并左移一位）作为解码器输入，而非使用模型自身的预测结果。这种策略的优势在于训练初期模型预测质量较差时，仍能提供正确的输入信号，加速收敛；但可能导致训练与推理时的输入分布不一致（exposure bias问题）。

**实验结论：**  
本实验基于PyTorch框架，从零实现了完整的Transformer编码器-解码器架构，并在英文-中文翻译任务上进行了训练和测试。

**实验心得：**（心得体会及改进意见）  
该模型规模较小，在使用预训练的权重后，对于其他英文单词会产生翻译错误的问题，如果需要实际使用，需要换用规模更大的模型，或扩充所使用的数据集。

## 其他插图

![](media/tf-fig05.wmf)

![](media/tf-fig06.wmf)

![](media/tf-fig07.wmf)

![](media/tf-fig08.png)

![](media/tf-fig09.png)

![](media/tf-fig10.png)

![](media/tf-fig11.wmf)
