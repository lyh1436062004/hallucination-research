Jiang, A. Q., Sablayrolles, A., Roux, A., Mensch, A., Savary, B., Bamford, C., Chaplot, D. S., Casas, D. de las, Hanna, E. B., Bressand, F., Lengyel, G., Bour, G., Lample, G., Lavaud, L. R., Saulnier, L., Lachaux, M.-A., Stock, P., Subramanian, S., Yang, S., … Sayed, W. E. (2024, January 8). _Mixtral of Experts_. arXiv.Org. [https://arxiv.org/abs/2401.04088v1](https://arxiv.org/abs/2401.04088v1)
## Abstract
我们介绍 Mixtral 8x7B，这是一种稀疏专家混合（SMoE）语言模型。Mixtral 采用与 Mistral 7B 相同的架构，不同之处在于每层由 8 个前馈块（即专家）组成。对于每个标记，**每一层都有一个路由器网络选择两个专家来处理当前状态，并将其输出合并**。尽管每个令牌只能看到两个专家，但在每个时间步所选择的专家可以是不同的。因此，每个标记可以访问 47B 个参数，但在推理过程中只使用 13B 个活动参数。Mixtral 在 32k 标记的上下文大小下进行了训练，在所有评估基准中，它的表现都优于或不逊色于 Llama 2 70B 和 GPT-3.5。特别是在数学、代码生成和多语言基准方面，Mixtral 的表现大大优于 Llama 2 70B。我们还提供了一个根据指令进行微调的模型--Mixtral 8x7B - Instruct，它在人类基准测试中超越了 GPT-3.5 Turbo、Claude-2.1、Gemini Pro 和 Llama 2 70B - chat 模型。基本模型和指示模型均根据 Apache 2.0 许可发布。
Code: https://github.com/mistralai/mistral-src
Webpage: https://mistral.ai/news/mixtral-of-experts/
## 1 Introduction
本文介绍了 Mixtral 8x7B，这是一种具有开放权重的稀疏专家混合模型（SMoE），已获得 Apache 2.0 授权。在大多数基准测试中，Mixtral 都优于 Llama 2 70B 和 GPT-3.5。由于 Mixtral 只对每个token使用其参数的子集，因此在批量较小的情况下，推理速度更快，而在批量较大的情况下，吞吐量更高。

Mixtral 是一个稀疏的专家混合网络。它是一个纯解码器模型（decoder-only），前馈块从一组 8 个不同的参数组中挑选。在每一层，对于每个token，路由器网络都会选择其中两组（"专家"）来处理token，并将它们的输出结合。**这种技术在增加模型参数数量的同时，还能控制成本和延迟，因为模型在每个token中只使用了全部参数集的一小部分**。

Mixtral 采用多语言数据进行预训练，上下文大小为 32k 个tokens。在多个基准测试中，它的性能达到或超过了 Llama 2 70B 和 GPT-3.5。特别地，Mixtral 在数学、代码生成和需要多语言理解的任务方面表现出卓越的能力，在这些领域的表现明显优于 Llama 2 70B。实验表明，Mixtral 能够成功地从其 32k 标记的上下文窗口中检索信息，而不管序列长度和信息在序列中的位置如何。

我们还介绍了 Mixtral 8x7B - Instruct，这是一种利用监督微调和直接偏好优化（Direct Preference Optimization）对聊天模型进行微调的聊天模型。在人类评估基准上，它的性能明显超过了 GPT-3.5 Turbo、Claude-2.1、Gemini Pro 和 Llama 2 70B - 聊天模型。在 BBQ 和 BOLD 等基准测试中，Mixtral-Instruct 还减少了偏差，显示出更均衡的情感特征。

我们在 Apache 2.0 许可证下发布了 Mixtral 8x7B 和 Mixtral 8x7B - Instruct，免费供学术界和商业界使用，确保了广泛的可访问性和多样化应用的潜力。为了让社区能够使用完全开源的堆栈运行 Mixtral，我们向 vLLM 项目提交了修改意见，该项目集成了 Megablocks CUDA 内核，以实现高效推理。Skypilot 还允许在云中的任何实例上部署 vLLM 端点。
## 2 Architectural details
Mixtral 基于transformer架构，并使用了与 _A Review of Sparse Expert Models in Deep Learning_ (No. arXiv:2209.01667). arXiv. [https://doi.org/10.48550/arXiv.2209.01667](https://doi.org/10.48550/arXiv.2209.01667)中描述的相同的修改，但明显不同的是，Mixtral 支持 32k 标记的全密集上下文长度，并且前馈块被专家混合层所取代（第 2.1 节）。表 1 汇总了模型架构参数。
**Table 1: Model architecture**

| Parameter | dim  | n_layers | head_dim | hidden_dim | n_heads | n_kv_heads | context_len | vocab_size | num_experts | top_k_experts |
| --------- | ---- | -------- | -------- | ---------- | ------- | ---------- | ----------- | ---------- | ----------- | ------------- |
| **Value** | 4096 | 32       | 128      | 14336      | 32      | 8          | 32768       | 32000      | 8           | 2             |
### 2.1 Sparse Mixture of Experts
我们将简要介绍专家混合层（图 1）。
![[Pasted image 20241021192325.png]]
**图1：专家混合层。** 每个输入向量由路由器分配给 8 位专家中的 2 位。该层的输出是两个选定专家输出的加权和。在 Mixtral 系统中，专家是一个标准的feedforward模块，就像普通变压器架构一样。

有关更深入的概述，请参阅 _Mistral 7B_ arXiv. [https://doi.org/10.48550/arXiv.2310.06825](https://doi.org/10.48550/arXiv.2310.06825)。对于给定的输入 x，MoE 模块的输出由专家网络输出的加权和决定，其中权重由门控网络的输出给出，即给定 n 个专家网络 $\{E_0,E_i,...,E_{n-1}\}$，专家层的输出由以下公式给出：
$$
\sum^{n-1}_{i=0}G(x)_i\cdot E_i(x).
$$
这里，$G(x)_i$表示第$i$个专家的$n$维门控网络输出，$E_i(x)$是第$i$个专家网络的输出。如果门控向量是稀疏的，我们就可以避免计算门控为零的专家的输出。实现 G(x) 的方法有多种，但一种简单而高效的方法是在线性层的 Top-K logits 上取softmax。我们使用：
$$
G(x):=\text{Softmax}(\text{TopK}(x\cdot W_g)),
$$
其中，$(TopK(l))_i:=l_i$，如果$l_i$是logits$l\in \mathbb{R}^n$的前K个元素，否则$(TopK(l))_i:=-\infty$。K的值——每个token使用的专家数——是一个表示处理每个token时计算的超参数。如果控制$K$不变，增加$n$的值，就可以增加模型的参数量，同时保持计算成本不变。这激发了一个直觉，关于模型总参数和处理单个token的参数量。

MoE层可以在有高性能专用内核的单GPU上高效运行。例如，Megablocks 将 MoE 层的前馈网络（FFN）操作转换为大型稀疏矩阵乘法，从而显著提高了执行速度，**并自然地处理了不同专家分配到的token数量不等的情况**。此外，MoE 层可以通过标准的模型并行技术和一种称为专家并行（EP）的特殊分区策略分布到多个 GPU 上。在 MoE 层的执行过程中，要由特定专家处理的token会被路由到相应的 GPU 进行处理，而专家的输出则会返回到原始token位置。需要注意的是，EP 带来了负载平衡方面的挑战，因为必须将工作负载平均分配给 GPU，以防止单个 GPU 负载过重或遇到计算瓶颈。

在Transformer模型中，MoE 层独立应用于每个token，并取代Transformer模块的前馈（FFN）子模块。对于 Mixtral，我们使用与专家函数 $E_i(x)$ 相同的 SwiGLU 架构，并设置 $K = 2$。这意味着每个标记都会被路由到具有不同权重集的两个 SwiGLU 子块。综上所述，输入标记 x 的输出 y 的计算公式为：
$$
y=\sum^{n-1}_{i=0}\text{Softmax}(\text{Top2}(x\cdot W_g))_i\cdot\text{SwiGLU}_i(x).
$$
这种结构类似于 GShard 结构，不同之处在于我们用 MoE 层替换了所有 FFN 子块，而 GShard 则替换了每两块中的一块，而且 GShard 对分配给每个标记的第二个专家使用了更复杂的门控策略。
## 3 Results

## 4 Instruction Fine-tuning
我们在指令数据集上使用监督微调（SFT）方法训练 Mixtral - Instruct，然后在配对反馈数据集上使用直接偏好优化（DPO）方法训练 Mixtral - Instruct。Mixtral - Instruct 在 MT-Bench 上的得分达到 8.30，成为截至 2023 年 12 月最好的开放权重模型。图 6 中报告了 LMSys 进行的独立人工评估，结果显示 Mixtral - Instruct 优于 GPT-3.5-Turbo、Gemini Pro、Claude-2.1 和 Llama 2 70B 聊天。
![[Pasted image 20241021202234.png]]
**图 6：LMSys 排行榜。**(截图自 2023 年 12 月 22 日）Mixtral 8x7B Instruct v0.1 在Arena的 Elo 评分达到 1121，超过 Claude-2.1 (1117)、所有版本的 GPT-3.5-Turbo (1117最佳)、Gemini Pro (1111) 和 Llama-2-70b-chat (1077)。Mixtral 以较大优势成为目前最好的开放重量级模型。
## 5 Routing analysis
在本节中，我们将对路由器选择专家的情况进行少量分析。特别是，我们有兴趣了解在训练过程中，一些专家是否专攻某些特定领域（如数学、生物学、哲学等）。

为了研究这一点，我们测量了所选专家在 The Pile 验证数据集不同子集上的分布情况。图 7 展示了第 0、15 和 31 层（第 0 和 31 层分别是模型的第一层和最后一层）的结果。令人惊讶的是，我们并没有观察到根据主题分配专家的明显模式。例如，在所有层中，ArXiv 论文（用 Latex 撰写）、生物学（PubMed 摘要）和哲学（PhilPapers）文档的专家分配分布非常相似。

**图 7：Pile 数据集第 0、15 和 31 层不同领域中分配给每位专家的标记比例。** 灰色垂直虚线表示 1/8，即均匀采样的预期比例。在这里，我们考虑的是被路由器选为第一或第二选择的专家。附录中的图 9 列出了每种情况下的任务分配比例。

只有 DM 数学的专家分布略有不同。这种差异可能是由于数据集的合成性质及其对自然语言频谱的有限覆盖而造成的，在第一层和最后一层尤为明显，在这两层中，隐藏状态分别与输入和输出嵌入非常相关。

这表明路由器确实表现出了一些结构化的句法行为。图 8 显示了来自不同领域（Python 代码、数学和英语）的文本示例，每个标记都用与其所选专家相对应的背景色突出显示。从图中可以看出，像 Python 中的 "self "和英语中的 "Question "这样的词，即使涉及多个标记，也往往会通过同一个专家进行处理。同样，在代码中，缩进标记总是被分配给相同的专家，尤其是在第一层和最后一层，那里的隐藏状态与模型的输入和输出更为相关。

我们还从图 8 中注意到，连续的标记往往被分配给相同的专家。事实上，我们在 The Pile 数据集中观察到了一定程度的位置定位。表 5 显示了每个领域和层中获得相同专家分配的连续标记的比例。
![[Pasted image 20241021203335.png]]
**图 8：文本样本中每个标记都用第一个专家选择的颜色标出。** 专家的选择似乎更符合语法而非领域，尤其是在初始层和最终层。

对于较高层而言，重复连续分配的比例明显高于随机分配。这对如何优化模型以实现快速训练和推理产生了影响。例如，在进行专家并行时，具有高局部性的案例更有可能导致某些专家被过度订阅。相反，这种局部性也可用于缓存，如 Fast Inference of Mixture-of-Experts Language Models with Offloading 所做的那样。附录中的图 10 提供了所有图层和不同数据集的相同专家频率的更完整视图。
## 6 Conclusion
本文介绍了 Mixtral 8x7B，它是首个在开源模型中达到一流性能的专家混合网络。Mixtral 8x7B 在人类评估基准上的表现优于 Claude-2.1、Gemini Pro 和 GPT-3.5 Turbo。由于每个时间步只使用两个专家，Mixtral 每个标记只使用 13B 的活动参数，而优于之前每个标记使用 70B 参数的最佳模型（Llama 2 70B）。通过共享我们的模型，我们旨在促进新技术和新应用的开发，从而惠及广泛的行业和领域。