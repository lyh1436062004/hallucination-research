Chen, F., Zhang, D., Han, M., Chen, X., Shi, J., Xu, S., & Xu, B. (2023). VLP: A Survey on Vision-Language Pre-training. _Machine Intelligence Research_, _20_(1), 38–56. [https://doi.org/10.1007/s11633-022-1369-5](https://doi.org/10.1007/s11633-022-1369-5)
## Abstract
预训练模型将单模态领域（例如CV、NLP）带入了新时代。后续工作展示他们对于下游单模态任务和避免从零开始训练新模型有益。所以这种预训练的模型能否用于多模态的任务呢？研究人员探索了这个问题，并取得了显著的成果。这篇文章综述了在Vision-Language pre-training（VLP）最近取得的进展和新前沿，包括image-text和video-text pretraining。为了给读者更好的VLP全面理解，我们首先回顾了它最近在五个方面取得的突破：feature extraction， model architecture， pre-training objectives， pre-training datasets， and downstream tasks。而后，我们细致概括了特定的VLP模型。最终，我们讨论了VLP的新前沿。就我们所知，这是第一篇关注VLP的综述。我们希望这篇综述可以指引未来VLP领域的研究。

#### Keywords
Vision and language, Pre-training, Transformers

## 1. Introduction
让机器像人一样做出反应已经成为AI研究者的永恒的目标。为了让机器能够理解和思考，研究人员提出了一系列相关的任务，例如人脸识别、阅读理解、人机对话，为了从特定的方面训练和评估机器的智力。特别地，领域专家们手动构建标准数据集然后训练和评估相关模型。然而，由于相关技术的限制，往往须要在大规模的标注数据上进行训练，为了获得一个更好的且更适合的模型。最近兴起的基于Transformer结构的预训练模型消解了这个问题。他们首先通过自监督学习预训练典型地exploits auxiliary tasks（预训练目标）来**从大规模未标注的数据中挖掘监督信号来训练模型**，因此学习统一的表示。他们可以达到惊人的有效性仅通过在下游任务上利用少量人工标注的数据进行微调。自从NLP领域的BERT提出，多种预训练模型在单模态领域遍地开花，例如Vision Transformer（ViT）在CV领域和Wave2Vec在语音领域。后续的工作展示他们对于下游单模态任务有益并且避免了从零开始训练新模型。

**与单模态领域类似，在多模态领域也存在缺少高质量的标注数据的问题**。我们自然会问，上面提到的预训练方法能否应用于多模态任务中呢？研究人员探索了这个问题，并取得了显著的成果。**VLP主要通过大规模数据上的预训练，学习不同模态间的对应关系**。例如，在图像-文本预训练中，我们期望模型将文本的“狗”和图像中“狗”的模样联系起来。在视频-文本预训练中，我们期望模型将文本的物品/动作映射到视频中的物品/动作。为了实现这个目标，VLP的目标和模型结构需要机智地设计来允许模型挖掘不同模态之间的关联关系。

为了给读者更好的对VLP全面理解，我们首先系统回顾了它最近在五个方面取得的突破：
 - **Feature extraction.** 这一节包含VLP模型中的图片、视频和文本预处理和表征方法。
 - **Model architecture.** 我们介绍VLP模型的架构从两个不同的角度：从多模态融合的角度看Single-stream v.s. Dual-stream，从全局架构设计的角度看Encoder-only v.s. Encoder-decoder。
 - **Pre-training objectives.** 预训练目标是VLP的核心，主要用于指导模型学习vision-language关联信息。我们总结了典型并且有特点的预训练目标主要分为completion、matching、temporal和特定类型。
 - **Pre-training datasets.** Data is critical for VLP. 我们简单地介绍主流用于VLP的corpora和他们具体的大小。
 - **Downstream tasks.** 不同的任务同时需要视觉和语言合作的知识（Various tasks requires a cooperative knowledge of both vision and language.）我们讨论这些任务的基本细节和目标。
然后，我们总结了具体的SOTA VLP模型细节。最终，我们总结这篇文章并在VLP的新前沿上进行广泛的讨论。
## 2 Feature Extraction
这一节描述VLP模型如何预处理并表征图片、视频和文本，为了获得对方的特征。
### 2.1 Feature Extraction
#### 2.1.1 Image Feature Extraction
##### *(1)OD-based Region Features (OD-RFs)*
过去大量的VLP工作利用预训练的目标检测来提取视觉特征。最常用的目标检测模型是Faster R-CNN带有自下而上的注意力。它设计出来是为了识别目标属于特定的类别，并用bounding box把他们定位出来。通过使用Faster R-CNN，VLP模型将图片的$k$个选择的区域嵌入$V=[o_1,o_2,\cdots,o_k]$中，获得OD-based Region feature。每一个区域特征$o_i$是一个2048-d Region-of-Interest（RoI）特征和它的容纳箱。容纳箱由区域左下角和右上角的坐标定义。VLP模型使用容纳箱来构建5-d向量，之后这个向量被嵌入到高维的表征（2048-d）中称为**视觉几何嵌入**。OD-RFs通过添加OD-based Region特征，嵌入它的视觉几何嵌入。尽管，ODFs已经取得了好的效果，但是**提取区域特征是耗时的**。为了缓解这个问题，预训练的目标检测模型通常在预训练中冻结，这一做法可能限制VLP模型的能力。
##### *(2)CNN-based Grid Features (CNN-GFs)*
VLP模型通过**利用CNN网络获得网格特征**来提取视觉特征。一方面，VLP模型可以直接利用网格特征E2E地训练CNNs；另一方面，VLP模型也可以先使用**学习好的视觉词典离散化网格特征**，然后将它们喂给跨模态单元。
##### *(3)ViT-based Patch Features (ViT-PFs)*
受ViT启发，VLP模型把图片$I_i\in\mathbb{R}^{H\times W\times C}$重塑为一个扁平的2D碎片$I_p\in \mathbb{R}^{N\times(P^2\cdot C)}$，其中$(H,W)$是原始图片的分辨率，$C$是通道数，$(P,P)$是每个图片碎片的分辨率，$N=HW/P^2$是获得碎片的个数，也作为Transformer输入的有效序列长度。一个输入的图片$I_i$被编码为嵌入的序列：$\{v_{cls},v_1,\cdots,v_N\}$，其中$v_{cls}$是[CLS]token的嵌入。
#### 2.1.2 Video Feature Extraction
一个视频短片记作$M$帧（images）。VLP模型通过使用上述方法提取帧的特征。两个最常用的特征是CNN-GFs和ViT-PFs。对于CNN-GFs，VLP模型首先使用在ImageNet或SlowFast上预训练的ResNet和在Kinetics上预训练的I3D来提取2D和3D视觉特征对于每个视频帧。这些特征连接成视觉特征，并且通过一个全连接层投影到和词元嵌入同样低维的空间中再输入。对于ViT-PFs，一个视频短片$V_i\in\mathbb{R}^{M\times H\times W\times C}$由$M$帧$H\times W$分辨率组成，其中$M=1$代表图片。采用ViT和TimesFormer中的协议，输入的视频短片分割为$M\times N$个大小为$P\times P$的非重叠时空片段，其中$N=HW/P^2$.
#### 2.1.3 Text Feature Extraction
对于文本特征，采用预训练的语言模型例如BERT，RoBERTa，ALBERT和XLNet，VLP模型首先把输入序列分割为子词的序列。然后分别在序列的开头和结尾插入一个序列开始token和序列结束token，产生输入的文本序列。**文本输入表征通过将相应的词嵌入、文本位置嵌入和文本类型嵌入相加求得**。
### 2.2 Feature Representation
为了充分利用单模态预训练模型，VLP模型可以将视觉或文本特征发送给transformer的编码器。特别地，VLP模型利用随机初始化的标准transformer编码器生成视觉或文本表征。此外，VLP模型可以利用一个预训练的视觉transformer来编码ViT-PFs，例如ViT和DeiT。VLP模型可以使用预训练的文本转化器编码文本特征，例如BERT。为了简化，我们将这些转换器命名为Xformer。
## 3 Model Architecture
在本节中，我们从两个不同的视角介绍VLP模型的架构：（1）Single-stream v.s. Dual-stream从多模态融合的角度，（2）Encoder-only v.s. Encoder-decoder从整体架构设计的视角。
### 3.1 Single-stream versus Dual-stream
![[1729215663496.png]]
##### *Single-stream Architecture.*
单流架构表示文本和视觉特征连接在一起然后喂给一个transformer block，像图 1(a)所展示的那样。单流结构利用合并后的注意力来融合多模态的输入。单流架构更加参数高效，因为同样的一组参数同时用于多个模态。
##### *Dual-stream Architecture.*
双流架构表示文本和视觉特征没有连接在一起，而是独立发送给两个不同的transformer blocks，像图 1(b)所展示的那样。这两个transformer blocks不共享参数。为了实现更好的效果，cross-attention（虚线）用于实现跨模态交互。为了实现更高的效率，也可以在视觉转换器和文本转换器之间没有跨注意力。
### 3.2 Encoder-only versus Encoder-decoder
许多VLP模型采用encoder-only架构，其中跨模态表征被直接输入output layer产生最终输出。相反地，其他VLP模型提倡使用transformer encoder-decoder架构，其中跨模态的表征首先输入decoder，再输入到output layer。【无参考文献】
## 4 Pre-training Objectives
本节介绍我们如何预训练VLP模型通过使用不同的预训练目标，这对于学习到vision-language统一的表征是很重要的。我们概括了预训练目标分为四类：completion、matching、temporal、particular types。
 - **Completion** 是通过利用未掩蔽的剩余部分来重建掩蔽元素以理解模态。（4.1,4.2,4.3）
 - **Matching** 是将视觉和语言统一到共享的隐空间中产生统一的vision-language表征。（4.4,4.5,4.6）
 - **Temporal** 是通过重新排列被打乱的输入序列，学习良好的表示方法。（4.7）
 - **Particular types** 由其他预训练对象组成，例如视觉问答和视觉字幕。（4.8）
### 4.1 Masked Language Modeling
MLM，最早由Talylor在文献中提出，因为BERT模型使用它作为一个新的预训练任务而广为人知。为了以视觉为条件建模语言，MLM在VLP模型中类似于在预训练语言模型（PLMs）中的MLM但是预测掩蔽的文本tokens不止利用剩余的文本tokens还通过视觉tokens。实验证明，采用 BERT 的 VLP 模型会以 15% 的概率随机屏蔽每个文本输入标记，并在 80% 的时间内使用特殊标记 [MASK]、10% 的时间内使用随机文本标记和 10% 的时间内使用原始标记来替换被屏蔽的标记。这可以形式定义如下：
$$
\mathcal{L}_{\text{MLM}}=-E_{(\mathbf{v},\mathbf{w})\sim D}\log P(\mathbf{w}_m|\mathbf{w}_{\backslash m},\mathbf{v}),
$$
其中，$\mathbf{v}$表示视觉，$\mathbf{w}$表示文本tokens，$\mathbf{w}_{m}$表示掩蔽的文本tokens，$\mathbf{w}_{\backslash m}$表示保留的文本tokens，$D$表示训练集。
### 4.2 Prefix Language Modeling
PrefixLM 是MLM和语言建模LM的统一。为了使模型同时拥有好的理解和生成能力，PrefixLM提出以促进具有生成能力的模型能够无需微调、文本诱导、无样本的生成。PrefixLM和标准LM区别于它在预修复序列允许双向attention并在保留的tokens上只进行一次自回归的因式分解。PrefixLM在seq2seq框架下不仅享有在MLM上的双向上下文表征，还可以实现类似于LM的文本生成。规范化定义如下：
$$
\mathcal{L}_{\text{PrefixLM}}=-E_{(\mathbf{v},\mathbf{w})\sim D}\log P(\mathbf{w}_{\geq T_p}|\mathbf{w}_{\leq T_p},\mathbf{v}),
$$
其中$T_p$表示预修复序列的长度。
### 4.3 Masked Vision Modeling
为了对视觉有好的理解，或根据给出的文本生成图片、视频，像MLM，MVM采样视觉（图片或视频）区域或碎片，并通常以15%的概率掩蔽他们视觉特征。VLP 模型需要根据剩余的视觉特征和所有文本特征来重建被遮蔽的视觉特征。被屏蔽的视觉特征被设为零。由于视觉特征是高维和连续的，VLP 模型为 MVM 提出了两种变体。
##### *(1)Masked Features Regression*
学习将屏蔽特征的模型输出回归到其原始视觉特征。VLP 模型首先将屏蔽特征的模型输出转换为与原始视觉特征相同维度的向量，然后在原始视觉特征和向量之间应用 L2 回归。规范化定义如下：
$$
\mathcal{L}_{\text{MVM}}=E_{(\mathbf{v},\mathbf{w})\sim D}f(\mathbf{v}_{m}|\mathbf{v}_{\backslash m},\mathbf{w}),
$$
$$
f(\mathbf{v}_{m}|\mathbf{v}_{\backslash m},\mathbf{w})=\sum^K_{i=1}||h(\mathbf{v}_m^i)-O(\mathbf{v}_m^i)||_2^2,
$$
其中$h(\mathbf{v}_m^i)$表示预测的视觉表征，$O(\mathbf{v}_m^i)$表示原始视觉表征。
##### *(2)Masked Feature Classification*
学习预测掩蔽特征的目标语义类别。VLP模型首先将掩蔽的特征输出输入FC层预测目标类别得分，进一步经过Softmax函数转变为一个正则化预测。注意到这里没有ground-truth label。这有两种类别的方法训练VLP模型。一种是VLP模型取最类似的目标类别从目标检测模型中作为硬标签，假设检测到的目标类别是ground-truth label对于掩蔽的特征，然后应用交叉熵损失最小化预测和伪类别的差距。另一种是VLP模型利用软标签作为监督信号，是检测模型的原始输出，最小化两个分布之间的KL散度，形式化定义如下：
$$
\mathcal{L}_{\text{MVM}}=E_{(\mathbf{v},\mathbf{w})\sim D}f(\mathbf{v}_{m}|\mathbf{v}_{\backslash m},\mathbf{w}),
$$
我们使用Faster R-CNN的目标检测输出，然后将检测目标类别作为掩蔽区域的标签
$$
f_1(\mathbf{v}_{m}|\mathbf{v}_{\backslash m},\mathbf{w})=\sum_{i=1}^K \text{CE}(c(\mathbf{v}_m^i)-g_1(\mathbf{v}_m^i)),
$$
其中$g_1(\mathbf{v}_m^i)$表示检测目标类别，$K$表示视觉区域数量。

我们避免这一假设，通过使用软标签作为监督信号：
$$
f_2(\mathbf{v}_{m}|\mathbf{v}_{\backslash m},\mathbf{w})=\sum_{i=1}^K \text{D}_{KL}(\hat{c}(\mathbf{v}_m^i)-g_2(\mathbf{v}_m^i)).
$$
其中$g_2(\mathbf{v}_m^i)$表示检测目标类别分布。
### 4.4 Vision-Language Matching
VLM是对齐视觉和语言最常使用的预训练目标，目标是将视觉和语言投影到一个相同的空间。在单流VLP模型中，他们使用特殊token [CLS]作为模态融合表示。在双流VLP模型中，他们连接有着特殊的视觉token [CLS_V]的视觉表征和有着特殊文本token [CLS_T]的文本表征作为两个模态的融合表示。VLP模型将两个模态的融合表征喂给一个FC层然后通过sigmoid函数预测一个0到1的分数，其中0表示视觉和语言对应不匹配，1代表视觉和语言是对应的。在训练过程中，VLP模型在每一步从数据集中采样正或负的组合对。负向组合对通过随机交换一个组合对内的视觉或文本。
### 4.5 Vision-Language Contrastive Learning
Vision-Language Contrastive Learning（VLC）
$$
p^{v2t}_m(I)=\frac{\exp(s(I,T_m))/\tau}{\sum_{m=1}^M\exp(s(I,T_m))/\tau},
$$
$$
p^{t2v}_m(T)=\frac{\exp(s(T,I_m))/\tau}{\sum_{m=1}^M\exp(s(T,I_m))/\tau},
$$
$$
\mathcal{L}_{\text{VLC}}=\frac{1}{2}\text{E}_{(I,T)\sim D}[\text{CE}(y^{v2t},p^{v2t}(I))+\text{CE}(y^{t2v},p^{t2v}(T))],
$$
其中，$I,T$表示图片和文本，$s(\text{cot})$表示相似函数，$\tau$表示温度系数。$y^{v2t}$和$y^{t2v}$表示vision2text的标签检索和text2vision的标签检索。
### 4.6 Word-Region Alignment
Word-Region Alignment（WRA）是一个无监督的预训练目标对齐视觉区域（视觉碎片）和单词。VLP模型利用Optimal Transport来学习视觉和语言对齐。实验上，VLP模型使用IPOT算法估计OT距离，因为精确的最小化计算难以实现。求解最小化后，OT 距离将作为训练 VLP 模型的 WRA 损失。正式定义如下：
$$
\mathcal{L}_{\text{WRA}}=\min_{T\in II(a,b)}\sum^T_{i=1}\sum^K_{j=1}T_{ij}\cdot c(\mathbf{w}_i,\mathbf{v}_j),
$$
其中$c(\mathbf{w}_i,\mathbf{v}_j)$是评价$\mathbf{w}_i$和$\mathbf{v}_j$间距离的成本函数，$T\in II(a,b)=\{T\in\mathbb{R}^{T\times K}|T\mathbf{1}_m=\mathbf{a},T^T\mathbf{1}_n=\mathbf{b}\}$，$\mathbf{a}$和$\mathbf{b}$狄拉克函数系数中心在$\mathbf{w}_i$和$\mathbf{v}_j$。
### 4.7 Frame Order Modeling
为了更好地模拟视频的时序，VLP 模型会随机打乱一些输入帧的顺序，然后预测每个帧的实际位置。帧顺序建模（FOM）在实践中被作为分类任务建模。
### 4.8 Particular Pre-training Objects
## 5 Pre-training Datasets
## 6 Downstream Tasks
![[1729472326777.png]]
要完成各种各样的任务，需要视觉和语言知识的配合。在本节中，我们将介绍这些任务的基本细节和目标。
#### Visual Question Answering (VQA)
通过视觉输入（图像或视频），VQA 代表了正确提供问题答案的任务。它通常被视为一种分类任务，由模型从众多选择中预测出最合适的答案。要获得准确的性能，必须根据所提问题从图像（或视频）中推断出逻辑蕴涵。
#### Visual Reasoning and Compositional Question Answering (GQA)
GQA 是 VQA 的升级版，旨在推进自然场景视觉推理的研究。其数据集中的图像、问题和答案都有匹配的语义表示。这种结构化表示的优势在于答案的分布可以更加均匀，我们可以从更多维度分析模型的性能。与传统 VQA 的单一评价指标（如准确率）相比，GQA 包括多维评价指标：一致性、有效性、可信度、分布和grounding。
#### Video-Language Inference (VLI)
给定一个以对齐字幕的视频片段为前提，配以基于视频内容的自然语言假设，模型需要推断出该假设与给定的视频片段是相符合还是相矛盾。
#### Visual Entailment (VE)
在 VE 任务中，图像是前提，文本是假设。其目标是预测文本是否为 "Entailment Image"。有三个标签，即 "错误"（Entailment）、"中立"（Neutral）和 "矛盾"（Contradiction）。
#### Visual Commonsense Reasoning (VCR)
VCR 是机器在看到图像时推断常识信息和认知理解的任务。它以多项选择题的形式存在。就图像提出的一个问题而言，有几个备选答案。模型必须从几个答案中选择一个答案，然后从几个备选理由中选择选择这个答案的理由。因此，VCR 可分为两项任务，包括问题解答（从问题的预期答案库中选择最佳答案）和答案理由（提供给定答案背后的理由）。您可以关注VCR的排行榜跟踪VLP的最新想法。
#### Natural Language for Visual Reasoning (NLVR)
NLVR 是广义 VCR 类别中的一个子任务，仅限于分类范式。NLVR 任务的输入是两幅图像和一段文字描述，输出是图像和文字描述之间的对应关系是否一致（两个标签：真或假）。由于涉及各种语言现象的文本序列较长，因此它与 VQA 通常不同。
#### Grounding Referring Expressions (GRE)
GRE 任务的目的是在给定参考表达式的情况下定位图像中的某些区域（如物体和人物），其中主要的挑战是理解和调整来自视觉和文本领域的各类信息，如视觉属性、位置以及与周围区域的交互。具体来说，该模型可以为每个区域输出一个分数，分数最高的区域将作为预测区域。
#### Category Recognition (CR)
CR 指的是识别产品的类别和子类别，如 {HOODIES、SWEATERS}、{TROUSERS、PANTS}，这些都是描述产品的重要属性，在实际应用中非常有用。
#### Multi-modal Sentiment Analysis (MSA)
MSA 旨在利用多模态信号（如视觉、语言等）检测视频中的情感。它以连续强度变量的形式预测语句的有效取向。
#### Vision-Language Retrieval (VLR)
VLR 包括对视觉（图像或视频）和语言领域的理解，并采用适当的匹配策略。它包括两个子任务：视觉到文本和文本到视觉检索，其中视觉到文本检索是根据视觉从更大的描述库中获取最相关的文本描述，反之亦然。VLR 广泛应用于特定领域搜索、多种搜索引擎和基于上下文的视觉检索设计系统。
#### Visual Captioning (VC)
VC 的目的是为给定的视觉（图像或视频）输入生成语义和语法适当的文本描述。为视觉输入生成相关的解释性说明不仅需要丰富的语言知识，还需要对视觉输入中的场景、实体及其互动有一致的理解。
#### Novel Object Captioning at Scale (NoCaps)
NoCaps 扩展了 VC 任务，以测试模型描述来自开放图像数据集的新物体的能力，这些新物体在训练语料中未见过。
#### Visual Dialogue (VD)
VD 的具体任务如下：给定一幅图像、由一系列问答组成的对话历史记录和一个自然语言后续问题，任务的目标是用自由形式的自然语言回答问题（例如，生成一个答案）。VD 是图灵测试的视觉模拟。
#### Multi-modal Machine Translation (MMT)
多模态机器翻译是一项翻译和文本生成的双重任务，将文本从一种语言翻译成另一种语言，并从其他模式（如图像）中获取附加信息。附加视觉特征旨在消除直接文本机器翻译中可能出现的歧义，并有助于保留文本描述的上下文。多模态表征空间有助于建立稳健的潜在表征，以补充视觉嵌入和语言嵌入分别保留的固有语义信息。
#### Vision-Language Navigation (VLN)
VLN 是一种基于语言的任务，即一个代理根据语言指令观察和探索真实世界的动态运动。与生成任务一样，它通常被视为序列到序列的转码任务。不过，VLN 有其独特之处。它通常有较长的序列，而且问题的动态变化也很不一样，因为它是一项实时演变的任务。其主要挑战在于了解环境并在探索过程中做出正确的决策。
#### Optical Character Recognition (OCR)
OCR 通常指从图像（如路标和产品照片）以及文档（文章、账单、发票、财务报告等）中提取手写或印刷文本，包括文本检测（类似回归）和文本识别（类似分类）两部分。

此外，还有一些与图像相关的下游任务用于评估图像-文本预训练模型，包括语义分割和物体检测。也有一些与视频相关的下游任务用于评估视频-文本预训练模型，包括动作分类（AC）、动作分割（AS）和动作步骤定位（ASL）。

最近，Changpinyo 等人扩展了 VLP 任务的预训练数据，并在多个下游任务上以概念字幕 3M 为基准测试其有效性，重点是长尾视觉识别。Rethmeier 等人研究了预训练模型在具有挑战性的长尾任务上的表现，并分析了在zero-shot、few-shot和全监督条件下产生的长尾学习能力，以探索模型大小和自监督信号量对性能的影响。
![[Pasted image 20241021094115.png]]
![[Pasted image 20241021094134.png]]
