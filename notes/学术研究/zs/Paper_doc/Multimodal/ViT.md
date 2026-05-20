![[Pasted image 20241028154446.png]]
## Method
在模型设计中，我们尽可能地遵循原始的 Transformer（Vaswani 等人，2017 年）。这种有意简单设置的优势在于，可扩展的 NLP Transformer 架构及其高效实现几乎可以开箱即用。
### 3.1 Vision Transformer(ViT)
图 1 是该模型的概览。标准 Transformer 的输入是一维 token 嵌入序列。为了处理 2D 图像，我们将图像 $\mathbf{x}\in \mathbb{R}^{H\times W\times C}$ 重塑为扁平化 2D 图像块 $\mathbf{x}_p \in \mathbb{R}^{N\times(P^2\cdot C)}$ ，其中 $(H,W)$ 是原始图像的分辨率，$C$ 是通道数，$(P,P)$ 是每个图像补丁的分辨率，$N = HW/P^2$ 是生成的补丁数，也是Transformer的有效输入序列长度。Transformer的所有层都使用恒定的隐向量大小 $D$，因此我们使用可训练的线性投影（式 1）将补丁平铺并映射到 $D$ 维。我们将该投影的输出称为图像块嵌入。
$$
\mathbf{z}_0=[\mathbf{x}_{class};\mathbf{x}_p^1\mathbf{E};\mathbf{x}_p^2\mathbf{E};\cdots;\mathbf{x}_p^N\mathbf{E}]+\mathbf{E}_{pos},~~~~~~~\mathbf{E}\in\mathbb{R}^{(P^2\cdot C)\times D},\mathbf{E}_{pos}\in\mathbb{R}^{(N+1)\times D}\tag{1}
$$
与 BERT 的[class]标记类似，我们在嵌入图像块序列$(\mathbf{z}_0^0 = \mathbf{x}_{class})$前添加了一个可学习的嵌入，其在 Transformer 编码器输出端的状态 $(\mathbf{z}_L^0)$ 作为图像表示 $\mathbf{y}$（式 4）。在预训练和微调过程中，$z^0_L$ 都会附带一个分类头。在预训练时，分类头由一个带有一个隐藏层的 MLP 实现；在微调时，分类头由一个单线性层实现。
$$
\mathbf{z}'_l=\text{MSA}(\text{LN}(\mathbf{z}_{l-1}))+\mathbf{z}_{l-1},l=1\dots L\tag{2}
$$
$$
\mathbf{z}_l=\text{MLP}(\text{LN}(\mathbf{z}'_l))+\mathbf{z}'_l,l=1\dots L\tag{3}
$$
$$
\mathbf{y}=\text{LN}(\mathbf{z}_L^0)\tag{4}
$$
位置嵌入被添加到图像块嵌入中，以保留位置信息。我们使用标准的可学习一维位置嵌入，因为我们没有观察到使用更先进的二维感知位置嵌入能显著提高性能（附录 D.3）。由此产生的嵌入向量序列将作为编码器的输入。

Transformer 编码器（Vaswani 等人，2017 年）由多头自注意（MSA，见附录 A）和 MLP 块（等式 2、3）交替层组成。在每个区块之前应用 Layernorm（LN），在每个区块之后应用残差连接（Wang 等人，2019 年；Baevski & Auli，2019 年）。MLP 包含两个具有 GELU 非线性的层。

**归纳偏置。** 我们注意到，与 CNN 相比，Vision Transformer 的图像特定归纳偏差要小得多。在 CNN 中，局部性、二维邻域结构和平移等差性被植入到整个模型的每一层中。在 ViT 中，只有 MLP 层具有局部性和平移等价性，而自我注意层则具有全局性。二维邻域结构的使用非常少：在模型开始时，将图像切割成斑块；在微调时，针对不同分辨率的图像调整位置嵌入（如下所述）。除此以外，初始化时的位置内嵌不包含任何关于补丁二维位置的信息，补丁之间的所有空间关系都需要从头开始学习。

**混合架构。** 作为原始图像块的替代方法，输入序列可以由 CNN 的特征图形成（LeCun 等人，1989 年）。在这种混合模型中，补丁嵌入投影 E（式 1）应用于从 CNN 特征图中提取的补丁。作为一种特例，补丁的空间尺寸可以是 1x1，这意味着输入序列可以通过简单地平铺特征图的空间维度并投影到变换器维度来获得。分类输入嵌入和位置嵌入如上所述。
### 3.2 Fine-Tuning and Higher Resolution
通常，我们在大型数据集上对 ViT 进行预训练，然后根据（较小的）下游任务进行微调。为此，我们会移除预训练的预测头，并附加一个零初始化的$D\times K$ 前馈层，其中 $K$ 是下游类的数量。与预训练相比，在更高分辨率下进行微调通常是有益的（Touvron 等人，2019；Kolesnikov 等人，2020）。当输入更高分辨率的图像时，我们会保持补丁大小不变，这将导致更长的有效序列长度。视觉转换器可以处理任意长度的序列（受内存限制），但是，预训练的位置嵌入可能不再有意义。因此，我们根据预训练位置嵌入在原始图像中的位置，对其进行二维插值。需要注意的是，只有在调整分辨率和提取补丁时，才会手动向ViT注入有关图像二维结构的归纳偏差。