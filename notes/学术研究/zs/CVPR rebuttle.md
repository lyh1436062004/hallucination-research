# MBFL
## Reviewer BXXj

### Paper Summary

This paper proposes MBFL, a federated learning framework designed to handle multimodal data with incomplete modalities across IoT devices. The core contribution is the Dynamic Memory-Attentive Crossmodal Simulator (DMACS), which enables modality-complete clients to train simulators that help modality-incomplete clients generate missing modality representations. The framework bifurcates client models into modality-specific branches and selectively aggregates only simulators and classifiers while keeping feature encoders local.
本文提出MBFL，一种联邦学习框架，旨在处理物联网设备中模态不完整的多模态数据。其核心贡献为动态记忆注意力跨模态模拟器（DMACS），该组件使得模态完整的客户端能够训练模拟器，以帮助模态不完整的客户端生成缺失的模态表示。该框架将客户端模型拆分为特定模态分支，并仅选择性聚合模拟器与分类器，同时保持特征编码器本地化。
### Paper Strengths

1.The paper is clearly motivated by a meaningful and practical problem.  
2.The overall presentation is generally well-written and easy to follow.
1. 论文的出发点清晰，旨在解决一个有实际意义且重要的问题。
2. 整体行文条理清晰，易于理解。
### Major Weaknesses

1. The Introduction raises challenges such as modality heterogeneity, but it does not systematically summarize the limitations of existing approaches or clearly differentiate this work from substantial prior literature that already addresses these issues.
Q：引言部分提出了模态异构性等挑战，但并未系统性地总结现有方法的局限性，也未清晰地阐明本工作与已处理这些问题的众多前人文献之间的区别。
A：1. 以往工作在通过模态模拟的方法解决模态缺失问题时未考虑终端设备性能受限因素，因此本工作在设计模态模拟器时专注于轻量化、可解释的模态模拟器结构。2. 在实验设置方面，本文的模态缺失场景涵盖==多模态客户端训练时的缺失情况==，这一实际情况在以往研究中被忽视。
2. The proposed “multimodal branch” largely resembles a common pattern of modality-specific encoders combined with shared components. The novelty in architectural design is therefore not convincing. More importantly, the design increases the local training workload because clients must train multiple modules concurrently.
Q：所提出的“多模态分支”在很大程度上类似于一种常见模式，即特定模态编码器与共享组件相结合。因此，其在架构设计上的创新性并不令人信服。更重要的是，该设计增加了本地训练的工作负担，因为客户端必须同时训练多个模块。
A：本文在MBFL架构上解决了以往研究没能解决的问题，即在单模态客户端训练时利用==模态缺失==的多模态客户端的样本知识，让模态缺失的客户端也能够参与训练。
3. Equations (3)–(4) implement vanilla weighted averaging, a baseline known to struggle under statistical heterogeneity. The paper does not convincingly explain why this simple aggregation should be sufficient in non-IID settings, and it omits discussion of personalized FL approaches that are specifically designed to address such heterogeneity.
公式（3）–（4）采用经典的加权平均方法，而该方法在统计异构性条件下表现欠佳已是公认的基准事实。本文未能令人信服地解释为何在非独立同分布场景中这种简单聚合方式应具有足够有效性，同时亦未讨论专门针对此类异构性问题设计的个性化联邦学习方法。
4. Several relevant recent baselines are missing. E.g.  
    • Federated Multimodal Learning with Missing Modality via Prototype Mask and Contrast.  
    • Adaptive Hyper-graph Aggregation for Modality-Agnostic Federated Learning.  
    • FedMBridge: Bridgeable Multimodal Federated Learning.
若干相关的最新基准方法未被纳入比较。例如：
• 基于原型掩码与对比学习的缺失模态联邦多模态方法。
• 面向模态无关联邦学习的自适应超图聚合方法。
• FedMBridge：可桥接的多模态联邦学习方法。
5. On PTB-XL, performance improving as the missing rate increases is unusual and raises concerns about the experimental setup or the interaction between modality splitting and evaluation. The current explanation (“inherent redundancy”) is too high-level and does not convincingly account for such a trend, leaving the validity of the result unclear.
在PTB-XL数据集上，性能随缺失率增加而提升的现象并不寻常，这引发了对于实验设置或模态划分与评估方式间交互作用的疑虑。目前的解释（"固有冗余性"）过于笼统，未能令人信服地说明此趋势的原因，使得该结果的有效性存疑。
6. Although the paper positions itself for resource-constrained IoT devices, it does not report any concrete efficiency metrics. There is no measurement of training time, communication overhead, memory footprint, or compute cost.
尽管本文定位于资源受限的物联网设备场景，但并未报告任何具体的效率指标。文中未对训练时间、通信开销、内存占用或计算成本进行量化评估。
7. The paper lacks any theoretical analysis or convergence guarantees.
本文缺乏理论分析或收敛性保证。
8. There's no discussion of limitations or failure cases. How sensitive is it to hyperparameters? What if distributions between modality-complete and incomplete clients differ drastically?
论文未讨论其局限性或失效情况。该方法对超参数的敏感性如何？若模态完整客户端与模态不完整客户端间的数据分布差异极大，会产生什么影响？
### Minor Weaknesses

Writing issues include missing punctuation after Equation (2) and line 229's claim about d_B that doesn't match Equation (2). Algorithm 1's parameter list is cluttered and the transitions between subsections are abrupt.
写作问题包括：公式（2）后缺少标点符号，第229行关于d_B的陈述与公式（2）不符。算法1的参数列表排列混乱，且各小节间的过渡较为生硬。

### Preliminary Recommendation

2: Weak Reject

### Justification For Recommendation And Suggestions For Rebuttal

It seems to me that this paper presents a clear motivation and is generally well-written. However, there are some major weaknesses mentioned above, particularly related to the clarity of certain explanations and concerns regarding the novelty of the proposed method. I recommend that the authors provide further clarification and a more detailed justification of the contributions of their method.
在我看来，这篇论文研究动机明确，整体行文也较为流畅。然而，上文提及的一些主要弱点依然存在，特别是部分解释的清晰度不足，以及所提方法的新颖性存疑。我建议作者进一步澄清相关细节，并对方法的贡献提供更详细的论证。

### Confidence Level

4: High Confidence - The reviewer has strong expertise in the area. They are highly familiar with the relevant literature and can critically evaluate the paper.

---

## Reviewer iWPM

### Paper Summary

1.This paper proposes a novel MFL framework that resolves systemic model heterogeneity by bifurcating models.  
2.This paper designs a lightweight and efficient modal simulator whose components are explicitly engineered to tackle the core challenges of data noise, semantic complexity, and architectural constraints in cross-modal generation.
1. 本文提出了一种新颖的多模态联邦学习框架，通过模型二分法有效解决了系统性模型异构性问题。
2. 本文设计了一种轻量高效的模态模拟器，其组件经过明确工程化设计，旨在应对跨模态生成中数据噪声、语义复杂性及架构约束等核心挑战。
### Paper Strengths

1.This paper alleviates the model heterogeneity challenge by decomposing client models into distinct modality-specific branches.  
2.The selective aggregation simultaneously mitigates heterogeneity, improves collaborative utility across participants, and preserves personalization.  
3.The proposed lightweight simulator can mitigate significant noise and weak correspondence, while effectively modeling complex and dynamic semantic relationships.
1. 本文通过将客户端模型解耦为独立的模态专用分支，缓解了模型异构性挑战。
2. 选择性聚合策略在缓解异构性的同时，提升了参与者间的协同效用并保持了个性化特征。
3. 所提出的轻量级模拟器能够显著抑制噪声与弱对应性问题，同时有效建模复杂动态的语义关系。
### Major Weaknesses

1. The paper assumes that each client has at most two modalities(A/B), and that modality incompleteness corresponds to the complete absence of one modality at the client level. In fact, many real-world multimodal tasks involve three or more modalities and exhibit more complex missing patterns, such as the simultaneous absence of multiple modalities, partial modality degradation, or temporally intermittent missing data, which are not considered in this work.  
本文假设每个客户端至多拥有两种模态（A/B），且模态不完整性表现为客户端层面完全缺失某一模态。实际上，许多现实世界的多模态任务涉及三种或更多模态，并呈现更复杂的缺失模式，例如同时缺失多个模态、部分模态退化或时间性间歇缺失数据等，这些情况均未在本研究中予以考虑。
2. As the number of modalities increases, the current pairwise simulator design may lead to a substantial growth in training and aggregation complexity.  
随着模态数量的增加，当前基于成对模态的模拟器设计可能导致训练与聚合复杂度显著上升。
3. The paper emphasizes aggregating and uploading only the DMACS module and the classifier. However, it lacks quantitative comparisons in terms of communication cost, model parameter size, and computational overhead.  
本文强调仅聚合并上传DMACS模块与分类器，但缺乏在通信成本、模型参数量及计算开销方面的量化对比。
4. It remains unclear whether DMACS learns truly generalizable cross-modal relationships, or merely reconstructs missing modalities in a way that benefits the specific downstream task without yielding transferable cross-modal representations.  
目前尚不清楚DMACS学习到的是真正可泛化的跨模态关系，还是仅以有利于特定下游任务的方式重构缺失模态，而未能产生可迁移的跨模态表征。
5. The adversarial objective (Eq.5) is described as a “Wasserstein GAN,” yet the log-based formulation appears inconsistent with standard WGAN objectives.  
对抗性目标（公式5）被描述为一种“Wasserstein GAN”，然而其基于对数的公式似乎与标准的WGAN目标不一致。
6. The paper evaluates statistical heterogeneity using only two Dirichlet concentration parameters (α = 0.1 and α = 5.0). This limited choice may not sufficiently capture the full spectrum of data distribution scenarios. In particular, more extreme cases (e.g., α = 0.01) are not explored, making the evaluation of the method under diverse data distributions less comprehensive.
该论文仅使用两个狄利克雷浓度参数（α = 0.1 和 α = 5.0）来评估统计异质性。这种有限的选择可能不足以涵盖数据分布场景的全部范围。特别是，更极端的情况（例如 α = 0.01）未被探索，使得对该方法在不同数据分布下的评估不够全面。
### Minor Weaknesses

1. Under strong non-IID settings, freezing the simulator may hinder local adaptation, while allowing it to be updated may lead to degraded or unstable generation quality. A comparison or discussion of different strategies would help clarify this trade-off.  
在强非独立同分布（non-IID）环境下，冻结模拟器可能会限制本地适应性，而允许其更新则可能导致生成质量下降或出现不稳定性。对不同策略进行比较或讨论，将有助于阐明这一权衡关系。
2. The overall English writing quality of this paper could be further improved, as certain expressions and grammatical issues somewhat hinder reading fluency and clarity.
本论文的整体英文写作质量仍有提升空间，部分表述与语法问题在一定程度上影响了阅读的流畅性与清晰度。
### Preliminary Recommendation

2: Weak Reject

### Justification For Recommendation And Suggestions For Rebuttal

Please refer to the Major and Minor Weaknesses section for detailed justification and suggestions.

### Confidence Level

4: High Confidence - The reviewer has strong expertise in the area. They are highly familiar with the relevant literature and can critically evaluate the paper.

---

## Reviewer 2D63

### Paper Summary

This paper tackles multimodal federated learning (MFL) under systematic modality missingness, where a subset of clients permanently lacks one modality due to hardware constraints or sensor failures. This setting introduces structural heterogeneity across clients, making standard parameter aggregation difficult, and it also degrades performance when single-modality clients train using only partial information.
本文探讨了在系统性模态缺失情况下的多模态联邦学习问题，即部分客户端因硬件限制或传感器故障而永久性缺失某一模态。这一设定引入了客户端间的结构异构性，使得标准参数聚合变得困难，同时也导致单模态客户端仅能利用部分信息进行训练，进而影响模型性能。
To address these issues, the authors propose Multimodal Branch Federated Learning (MBFL). MBFL decomposes the client model into a modality-specific encoder, a cross-modality simulator, and a task classifier. The server selectively aggregates only the simulator and classifier modules that share the same architecture across clients, while keeping the modality encoders local to preserve personalized representations and avoid aggregating heterogeneous backbones. Moreover, single-modality clients download the aggregated simulator to impute the missing modality as a pseudo modality, fuse it with the observed modality, and train the classifier locally. The simulator is typically frozen on single-modality clients, reducing their training cost and enabling them to benefit from cross-modal information.
为解决这些问题，作者提出了多模态分支联邦学习框架。该框架将客户端模型分解为特定模态编码器、跨模态模拟器与任务分类器。服务器仅选择性聚合跨客户端结构相同的模拟器和分类器模块，而将模态编码器保留在本地，以维持个性化表征并避免聚合异构的骨干网络。此外，单模态客户端可下载聚合后的模拟器，用以生成缺失模态的伪模态表示，将其与已有模态融合，并在本地训练分类器。模拟器通常在单模态客户端上保持冻结状态，从而降低其训练成本，并使其能够从跨模态信息中受益。
For practical and robust modality imputation under resource constraints, the paper further introduces DMACS (Dynamic Memory-Attentive Crossmodal Simulator). DMACS combines (i) a dynamic sparse encoder with a gating mechanism to emphasize informative features, (ii) adversarial feature projection to align source representations with the target modality latent space, (iii) a memory-augmented cross-modal transition module with a dynamic memory bank and cross-attention to capture semantic correspondences under distribution shift, and (iv) a multi-scale residual generator with FiLM-based conditioning.
为在资源受限条件下实现实用且鲁棒的模态填补，本文进一步提出了动态记忆注意力跨模态模拟器。该模拟器融合了以下组件：（1）带有门控机制的动态稀疏编码器，用于增强信息性特征；（2）对抗性特征投影，用于将源表征对齐至目标模态的潜在空间；（3）配备动态记忆库和交叉注意力的记忆增强跨模态转换模块，以捕捉分布偏移下的语义对应关系；（4）基于FiLM条件调制的多尺度残差生成器。
The paper’s contributions are threefold: it highlights systematic modality missingness as a practical challenge in MFL and formalizes the resulting aggregation difficulty; it proposes MBFL as a modular and selective aggregation framework that supports both multimodal and single-modality clients while improving personalization and efficiency; and it designs DMACS as a lightweight simulator to improve the stability and semantic consistency of modality imputation. Experiments across multiple benchmarks and missingness ratios demonstrate consistent performance gains over baselines.
本文的贡献主要体现在三个方面：首先，它强调了系统性模态缺失是多模态联邦学习中的一个实际挑战，并形式化了由此产生的聚合难题；其次，提出了MBFL作为一种模块化、选择性聚合框架，该框架同时支持多模态与单模态客户端，并能提升个性化与效率；最后，设计了DMACS作为轻量级模拟器，以提升模态填补的稳定性与语义一致性。在多个基准数据集及不同缺失率下的实验表明，该方法相较于基线模型取得了持续的性能提升。
### Paper Strengths

The motivation is close to the real scenario, focusing on the systematic modality missing problem, which has reality meaningfulness. The paper focuses on the scenario that some of the clients are missing some modalities in the long term, which matches the real-world problem. The design also benefits the single modality client side by less communication costs and uploading only the classifier. The training strategy considers the connection between both sides, enabling the single modality to train while utilizing the aggregation simulator to impute the missing modality, which also participate in the global aggregation through the parameter updates of the classifier. This could further enhance the average performance, but also matches the requirement of participation of the client side in the federated system.
研究动机贴近现实场景，聚焦于系统性模态缺失问题，具有现实意义。本文重点研究部分客户端长期缺失某些模态的情况，这与实际问题相符。其设计还通过降低通信成本和仅上传分类器的方式，使单模态客户端受益。训练策略考虑到了双端（完整与不完整模态客户端）的关联性，使得单模态客户端能够利用聚合后的模拟器来填补缺失模态，并同时通过分类器的参数更新参与到全局聚合中。这不仅能进一步提升平均性能，也契合了联邦系统中客户端参与的需求。
DMACS, aiming to construct a lighter generative model, is different from the large generative model. DMACS utilizes the dynamic sparse selection and memory-augmented attention, which targets stable cross-modality imputation, under the large, noisy, weak alignment and dynamic semantic relation scenario, which is suitable for source-limited circumstances.
DMACS旨在构建一种更轻量的生成模型，与大型生成模型有所不同。该模型采用动态稀疏选择与记忆增强注意力机制，针对大规模、高噪声、弱对齐及动态语义关系场景，致力于实现稳定的跨模态填补，适用于源数据受限的环境。
Ablation studies include the comprehensive results of contributions of different combinations of the modules to the performance. The experiments include multiple datasets with different missing and distribution settings, showing the stability under a high missing ratio.
消融实验涵盖了不同模块组合对性能贡献的综合结果。实验使用了多个数据集，并设置了不同的缺失比例与分布条件，证明了该方法在高缺失率下的稳定性。
### Major Weaknesses

While this setup is reasonable, the paper does not clarify how the framework (e.g., simulator design and selective aggregation) would scale to scenarios with more than two modalities, where the number of modality mappings and coordination choices could grow quickly. This limits the evidence for general applicability and may reduce the potential impact.
尽管这一设定是合理的，但论文并未阐明该框架（例如模拟器设计与选择性聚合）将如何扩展到两种以上模态的场景——在这种情况下，模态映射的数量与协调选择可能会快速增长。这限制了其通用适用性的证据支撑，并可能降低其潜在影响力。
### Minor Weaknesses

The experimental setup would be easier to reproduce if the paper specified the random seed(s) and the client participation/sampling protocol per communication round (e.g., full participation vs. partial sampling and the sampling rate). In addition, the memory bank update in Eq.(8) does not state the clustering method or key hyperparameters, which makes the implementation ambiguous.
若论文能明确随机种子设置及每轮通信中的客户端参与/采样策略（例如完全参与或部分采样及其采样率），其实验设置将更易于复现。此外，公式（8）中的记忆库更新未说明具体的聚类方法或关键超参数，导致实现细节存在模糊性。
### Preliminary Recommendation

4: Borderline Accept

### Justification For Recommendation And Suggestions For Rebuttal

The paper claims the approach is lightweight and is suitable for the client side, but it does not have direct evidence for it, as it did not compare the parameter scales and computational efficiency with the baseline models. It will be more evident if the author can share the comparison based on the parameters of each model. The method heavily relies on the training simulator on the client side with complete modality; it would be helpful to include a sensitivity analysis.
论文声称该方法具有轻量级特性且适用于客户端部署，但并未提供直接证据，因其未与基线模型在参数量及计算效率方面进行比较。若作者能基于各模型的参数规模提供对比数据，将使论证更具说服力。该方法高度依赖在模态完整的客户端上训练模拟器；若能包含敏感性分析将会更有助益。
### Confidence Level

3: Moderate Confidence - The reviewer is reasonably knowledgeable about the topic. They understand the paper's methodology and results but may not be a leading expert in the specific subfield.

# FedMMDP

## Reviewer cBZz

### Paper Summary

The paper proposes FedMMDP, a framework designed for Multimodal Federated Learning (MFL) scenarios characterized by statistical heterogeneity (non-IID data) and modality heterogeneity. The authors identify three main challenges: the modality gap in representations, privacy risks during embedding upload, and the difficulty of domain adaptation. To address these, the method introduces: (1) Modality Alignment using a projection layer trained with a Relative Modality Gap (RMG) loss; (2) Privacy-Preserving Domain Recognition using orthogonal matrix transformation (referred to as Homomorphic Encryption in the paper) to enable server-side clustering; and (3) Knowledge Transfer via domain-aware distillation. Experiments on a constructed dataset demonstrate significant performance gains (over 22% improvement in retrieval accuracy) compared to state-of-the-art baselines.
该论文提出了FedMMDP，一个专为具有统计异构性（非独立同分布数据）与模态异构性特征的多模态联邦学习场景所设计的框架。作者识别出三大主要挑战：表征中的模态差距、嵌入上传时的隐私风险以及领域适应的困难。针对这些问题，该方法引入了：（1）使用通过相对模态差距损失训练的投影层进行模态对齐；（2）利用正交矩阵变换（文中称之为同态加密）实现隐私保护的领域识别，以支持服务器端聚类；以及（3）通过领域感知蒸馏进行知识迁移。在构建的数据集上进行的实验表明，相较于现有先进基线方法，该框架取得了显著的性能提升（在检索准确率上超过22%的改进）。
### Paper Strengths

1. Significant Performance Improvement: The reported experimental results are compelling. Outperforming SOTA methods by such a large margin (e.g., +115% improvement over CreamFL in non-IID settings shown in Table 2) suggests that the proposed combination of alignment and personalization is highly effective for this specific task.
显著的性能提升：报告的实验结果令人信服。在非独立同分布环境下以如此大优势超越现有最优方法（例如表2所示相比CreamFL提升+115%），表明所提出的对齐与个性化组合方案对此特定任务高度有效。
2. Practical Privacy-Clustering Mechanism: The utilization of orthogonal matrix transformation to enable clustering on "encrypted" data is a clever engineering choice. It successfully balances the trade-off between privacy protection (preventing direct inversion attacks) and utility (allowing server-side domain discovery via cosine similarity) without the heavy computational overhead of traditional cryptographic schemes.
实用的隐私聚类机制：利用正交矩阵变换在"加密"数据上实现聚类是一项巧妙的工程选择。该方法成功平衡了隐私保护（防止直接反演攻击）与实用性（允许通过余弦相似度进行服务器端领域发现）之间的权衡，同时避免了传统密码学方案的高计算开销。
3. Comprehensive Framework: The paper addresses the MFL problem holistically. Instead of focusing solely on optimization, it integrates representation alignment, privacy, and personalization into a cohesive pipeline. The ablation studies clearly demonstrate the contribution of each module.
综合全面的框架：本文对多模态联邦学习问题进行了整体性处理。它并未仅聚焦于优化，而是将表征对齐、隐私保护与个性化整合成一个连贯的流程。消融实验清晰地证明了每个模块的贡献。
### Major Weaknesses

1. Misleading Terminology regarding "Homomorphic Encryption":  
    The authors refer to the orthogonal matrix multiplication (x_bar = Qx) as "Homomorphic Encryption" (HE). In the cryptography and security community, HE specifically refers to schemes (like Paillier, BFV, CKKS) that allow arithmetic operations on ciphertext. The method used here is essentially a "distance-preserving linear transformation" or a "random orthogonal rotation". Calling this "Homomorphic Encryption" is technically inaccurate and overclaims the security properties. While it preserves the dot product, it is a symmetric-key transformation and is vulnerable to Known-Plaintext Attacks if an adversary obtains a set of input-output pairs to solve for the matrix Q. This distinction is crucial and currently missing from the paper.
关于“同态加密”的误导性术语：
	作者将正交矩阵乘法（x_bar = Qx）称为“同态加密”。在密码学和安全研究领域，同态加密特指允许对密文进行算术运算的方案（如Paillier、BFV、CKKS）。本文所采用的方法本质上是一种“保距线性变换”或“随机正交旋转”。将其称为“同态加密”在技术层面不够准确，且夸大了其安全属性。虽然该方法能保持点积运算，但它属于对称密钥变换，若攻击者获取一组输入-输出对以求解矩阵Q，则该方案易受**已知明文攻击**。这一关键区别目前在论文中尚未得到阐明。
A：我们的确在术语使用上存在不规范的缺陷，将在后面修改中将同态加密的名词更改为随机正交旋转加密。本文考虑的攻击模型为XXXX，攻击者通过截获客户端上传到服务器的数据表征进行逆向工程，从而获得本地客户端样本原始信息，而对服务器采取相对信任的策略。由于，在联邦学习的隐私保护与安全防御领域有专门地工作去探讨，因此，针对不诚实服务器的加密策略目前不在本文的具体工作之中。本文专注于保护客户端表征在上传到服务器的通信过程中避免被直接获得并用于逆向工程。==且目前的研究XXXX表明，在获得了原始图像表征之后，要进行逆向工程获取原始图像仍有很多困难和条件限制，例如（只能针对人脸数据进行恢复，等等），因此，我们认为仅讨论对数据表征传输过程进行加密已经满足隐私保护的需求。==（加密方法可更换，非常感谢，后面会添加）
2. Concerns regarding Baseline Fairness:  
    The performance gap between FedMMDP and baselines is surprisingly large. Table 3 shows that the "Norm" projector and RMG loss are critical for performance. It is unclear whether the baseline methods (CreamFL, Harmony) were equipped with the same optimized projector structure and pre-training strategy. If the baselines utilized a standard linear projector without RMG alignment while FedMMDP used a superior backbone configuration, the comparison would be unfair, attributing gains to the backbone rather than the federated framework.
关于基线对比公平性的担忧：
	FedMMDP与基线方法之间的性能差距大得惊人。表3显示，"Norm"投影器和相对模态差距损失对性能至关重要。目前尚不清楚基线方法（CreamFL、Harmony）是否采用了相同的优化投影器结构及预训练策略。如果基线方法使用的是标准线性投影器且未进行相对模态差距对齐，而FedMMDP采用了更优的骨干网络配置，那么这种对比将是不公平的——性能提升应归因于骨干网络，而非联邦学习框架本身。
A：基线方法采用了相同的优化投影器结构，基线方法提出时均针对未预训练的模型结构，因此，在基线方法训练收敛时就应当达到原方法提出时得到的预期目标，无需先对投影器先进行预训练。*但是投影器初始化为随机参数*，因此FedMMDP与基线方法采用的是相同的骨干网络配置，而投影器的预训练目标是解决模态差异问题，该问题为本文与基线方法所不同的挑战，也是本文的工作之一，而故本文在基线方法对比时保持与原始设置一致，且投影器预训练（MSCOCO）与后续联邦学习过程使用的数据集（ImageNet）并无关联，因此，本文在实验设置上是公平的。（预训练也是本文的核心方法）==补充实验结果对比==
在消融实验中证明，仅移除模态对齐模块，性能依然好于其他基线方法。
3. Limited Security Analysis:  
    The paper claims to mitigate "privacy leakage risks" and "reverse engineering". However, there is no formal analysis or empirical experiment demonstrating the resilience of the proposed orthogonal transformation against specific reconstruction attacks (e.g., training a decoder on leaked public data to invert the matrix Q). The security relies entirely on the secrecy of the matrix Q, but the paper treats it as a "cryptographic key" without discussing key management in a semi-honest server setting.
有限的安全性分析：
	论文声称要缓解"隐私泄露风险"和"逆向工程"问题。然而，文中既没有对提出的正交变换方案进行形式化分析，也未通过实验验证其抵抗特定重构攻击（例如利用泄露的公开数据训练解码器以逆向推导矩阵Q）的能力。其安全性完全依赖于矩阵Q的保密性，但文中将其视为一种"密码学密钥"，却未在半诚实服务器环境下讨论密钥管理问题。
==A：本文解决的重点问题是多模态联邦学习中的表征中的模态差距、嵌入上传时的隐私风险以及领域适应的困难，针对隐私安全部分仅考虑数据传输过程中的安全性，针对隐私保护后续将进行更加深刻的探讨。本文工作主要针对诚实服务器环境，本文的方法成立且有效，和主要联邦学习机制一致，半诚实服务器的问题会在后续工作中考虑==
### Minor Weaknesses

1. Dataset Construction: The experiments rely heavily on a custom-built "ImageCaption domain" dataset derived from ImageNet21k. While the construction logic is described, the lack of evaluation on standard, pre-existing MFL benchmarks makes it harder to benchmark against broader literature.
数据集构建：实验主要依赖于基于ImageNet21k构建的自定义"图像-文本领域"数据集。虽然文中描述了构建逻辑，但由于未在标准、既有的多模态联邦学习基准数据集上进行评估，使其难以在更广泛的文献范围内进行对标比较。
A：（domain个性化不等于传统的个性化，传统个性化主要是标签分布的差异，domain主要这针对数据标签领域归类的差异）不得不指出的是，本文的工作针对的是domain个性化，目前已知没有针对领域个性化问题的数据集。至于你提到的数据集，我们也进行了额外的实验，结果表明，是一致的。
因为针对本文提出的领域个性化问题，目前尚未有可以直接使用的数据集，因此本文采用数据集切分的方式。且在fashion-gen、UMPC-food-101数据集上进行了实验，具体结果如下：
2. Missing Cost Analysis: Although the proposed encryption is efficient, the paper lacks a detailed analysis of the communication and computational overhead introduced by the additional projection layers and the domain recognition step compared to standard FedAvg.
缺失的成本分析：尽管所提出的加密方案具有高效性，但论文缺乏对额外投影层及领域识别步骤相较于标准联邦平均方法所引入的通信与计算开销的详细分析。
A：计算开销有所增加。根据CRF表格，我们进行了更加详细的计算，在运行时间上XXX，不涉及数据蒸馏和公共数据集。
3. Typo: "Prove of the Invariance" (Line 262) should be "Proof of the Invariance".
笔误："Prove of the Invariance"（第262行）应为"Proof of the Invariance"。
A：我们已经在最新的论文中修改这一错误，十分感谢XXX。

### Preliminary Recommendation

5: Weak Accept

### Justification For Recommendation And Suggestions For Rebuttal

Justification:  
I lean towards accepting this paper primarily due to its strong empirical results and the practicality of its approach to privacy-preserving clustering. The idea of using orthogonal transformations to enable server-side clustering without exposing raw embeddings is a valuable contribution to the FL community, even if the cryptographic labeling is flawed. The problem setting is highly relevant to CVPR. However, I cannot give a higher score due to the inaccurate terminology regarding encryption and the potential fairness issues in the experimental setup.
理由说明：
我倾向于接收这篇论文，主要基于其强劲的实验结果以及在隐私保护聚类方法上的实用性。利用正交变换实现服务器端聚类而不暴露原始嵌入的思路，对联邦学习领域是一项有价值的贡献，即便其密码学命名存在瑕疵。该问题设定与CVPR高度相关。然而，由于加密相关术语的不准确性以及实验设置中可能存在的公平性问题，我无法给出更高的评分。

Suggestions for Rebuttal:

1. Correct the Terminology: I strongly suggest the authors acknowledge the terminology issue. Please consider renaming "Homomorphic Encryption" to something more accurate like "Distance-Preserving Orthogonal Transformation". Please discuss why this level of security is sufficient for the target threat model compared to full HE.
修正术语：我强烈建议作者承认术语问题。请考虑将“同态加密”更名为更准确的表述，例如“保持距离的正交变换”。请探讨为何相较于完全同态加密，本文所采用的安全方案对目标威胁模型而言已具备足够安全性。
2. Clarify Baseline Settings: Please explicitly confirm whether the baseline methods (CreamFL, Harmony) used the same "Norm" projector and RMG loss initialization as FedMMDP. If not, please provide a justification or a "control variate" experiment where baselines use the improved projector to isolate the gains from the federated framework itself.
澄清基线方法设置：请明确确认基线方法（CreamFL、Harmony）是否与FedMMDP采用了相同的"Norm"投影器及相对模态差距损失初始化。若未采用，请提供理由说明，或补充一组"控制变量"实验，使基线方法使用改进后的投影器以隔离联邦学习框架本身带来的性能提升。
3. Security Defense: Please briefly discuss the resilience of the orthogonal transformation against a "Known-Plaintext Attack" if the server has access to a subset of public data.
==安全防御能力：请简要讨论正交变换在服务器能获取部分公开数据的情况下，抵抗"已知明文攻击"的鲁棒性。==

### Confidence Level

4: High Confidence - The reviewer has strong expertise in the area. They are highly familiar with the relevant literature and can critically evaluate the paper.

---

## Reviewer wHMf

### Paper Summary

The paper proposes FedMMDP, a Federated Multimodal Domain Personalization framework that addresses key challenges in MFL, such as modality gaps, privacy risks, and statistical heterogeneity. It introduces novel methods like modality alignment via contrastive and relative modality gap losses, privacy-preserving domain recognition through homomorphic encryption, and domain-aware knowledge transfer. Experimental results show that FedMMDP outperforms state-of-the-art methods by over 22% in retrieval accuracy under both IID and non-IID conditions, demonstrating strong domain personalization with rapid convergence
本文提出了一种联邦多模态领域个性化框架FedMMDP，旨在解决多模态联邦学习中的核心挑战，如模态鸿沟、隐私风险与统计异构性。该框架引入了多项创新方法：通过对比学习与相对模态差异损失实现模态对齐、采用同态加密技术进行隐私保护的领域识别，以及实施领域感知知识迁移。实验结果表明，在独立同分布与非独立同分布条件下，FedMMDP在检索准确率上均超越最先进方法超过22%，展现出强大的领域个性化能力与快速收敛性。
### Paper Strengths

1. the proposed method is novel with contrastive and RMG. Though RMG is introduced by other works
2. The proposed method achieves good performance
3. Writing is good.
所提方法在对比学习与相对模态差距损失方面具有新颖性，尽管相对模态差距损失已由其他研究提出
所提方法取得了良好的性能表现
论文写作质量良好
### Major Weaknesses

1. The framework's performance is heavily dependent on modality alignment Removing any of modality alignment causes significant performance degradation, suggesting that the framework may lack robustness if parts of it need to be adapted or removed in different scenarios.
该框架的性能高度依赖于模态对齐。移除任何模态对齐组件都会导致显著的性能下降，这表明该框架在不同场景中若需调整或移除部分模块，可能缺乏足够的鲁棒性。
A：本文针对的挑战是领域个性化联邦，而模态差距是导致跨模态领域识别失败的原因，如果如果移除模态对齐组件，意味着文本数据将与语义相近文本数据识别为领域，而不会识别出语义相近的图片模态，组件的必要性……
模态差异是我们要解决的重要挑战，因此我们设计了对齐模块，当模块移除时，模态差距无法对齐，的确会导致性能下降。这恰恰说明了我们设计的对齐模块是有效的，模态差异对于跨模态的领域识别影响巨大。对于鲁棒性，我们更倾向于保留该模块的情况下去验证。该模块是充分且必要的。
2. FedMMP relies on the pretraining procedure. What is the model is randomly initialized or intilalized from some public pretrained checkpoints.
FedMMP依赖于预训练过程。若模型采用随机初始化或基于某些公开预训练检查点进行初始化，其表现将如何？
==消融实验结果==
3. How does the pretrain data affect performance?
预训练数据如何影响性能？
换数据集（消融实验结果）
==（补充实验证明）==
4. The introduction of domain recgonition and knowledg etransfer is too marginal as shown in tab. 5.
如表5所示，领域识别与知识迁移的引入带来的性能提升较为有限。
A：（从性能提升-计算量方面去分析考虑）

### Minor Weaknesses

1. Lack of comparison on communication rounds.
2. Since FedMMP employs CLIP, it remains unknow how different base model affect performance.
缺乏关于通信轮次的对比分析。
A：（通信轮次分析，看训练曲线。）
由于FedMMP采用了CLIP模型，目前尚不清楚不同基础模型会对性能产生何种影响。
A：CLIP是有代表性的模型，目前类似工作在CLIP和其他模型上性能类似。在未来工作上会考虑在不同模型上进行测试。
### Preliminary Recommendation

3: Borderline Reject

### Justification For Recommendation And Suggestions For Rebuttal

See weakness

### Confidence Level

3: Moderate Confidence - The reviewer is reasonably knowledgeable about the topic. They understand the paper's methodology and results but may not be a leading expert in the specific subfield.

---

## Reviewer b7Lr

### Paper Summary

The paper presents FedMMDP (Federated MultiModal Domain Personalization), which applies a modality alignment method, an encryption scheme, and modality knowledge transfer to combat issues pertaining to certain modalities having way more data, and privacy in federated learning.
该论文提出了FedMMDP（联邦多模态领域个性化框架），通过应用模态对齐方法、加密方案以及模态知识迁移技术，旨在解决联邦学习中某些模态数据量显著偏多以及隐私保护的问题。
### Paper Strengths

Experimental results compared to popular federated learning methods (FedAvg, FedProx) and multimodal methods (CreamFL, Harmony) show strong results.  
-Ablation study highlights the critical elements of the framework.  
-The application of the relative modality gap as a loss function is (based on my search) novel, which eliminates the modality gap and, based on the ablation study, contributes to the largest performance improvement of the framework.
与主流联邦学习方法（如FedAvg、FedProx）及多模态方法（如CreamFL、Harmony）的实验对比结果表明，该方法取得了显著成效。
- 消融实验凸显了框架中关键模块的作用。
- 基于文献调研，相对模态差异作为损失函数的应用具有新颖性，该设计有效消除了模态差异，且消融实验证明其对框架的性能提升贡献最大。
### Major Weaknesses

-In lines 167 and 170, given that C = A, it’s unclear why C was used at all compared to defining L_{RMG} as A/(B+A).  
在第167和170行中，鉴于C等于A，与将L_{RMG}定义为A/(B+A)相比，此处使用C的理由尚不明确。
A：已经在论文的最新版本中将C修改成了A。
-It is not clear why modality alignment loss was only used in pre-training. The question remains whether modality alignment degrades performance beyond pretraining.
目前尚不清楚为何模态对齐损失仅用于预训练阶段。模态对齐在预训练后是否会损害性能，这一问题仍有待探讨。
A：模态对齐在数据集较为有限的情况下进行训练会对原始CLIP模型的编码性能产生一定损害，因此需要在后续针对客户端数据进行联邦微调。在后续训练过程中模态差距已经被消除，客户端能够根据表征识别领域信息，因此在联邦微调过程中没有一直使用相对模态距离损失（RMG）
方法设计的原因，因为要做领域识别，但是由于模态差距大于领域差距见figure 1，因此先需要做模态对齐，消融实验结果==XXX==也证实当存在模态差距时，性能为XXX，差距消除后，性能为XXX。模态对齐的意义
-From Table 5, it is clear that domain recognition and knowledge transfer provide a limited performance gain achieved by the proposed FedMMDP. A performance-computation analysis with and without these components would justify why they should be used.  
根据表5可知，领域识别与知识迁移为所提出的FedMMDP带来的性能增益较为有限。若对包含与不包含这些组件的方案进行性能-计算量对比分析，将有助于论证其必要性。
A：增加的计算量主要在于领域识别和距离计算，与使用公共数据集进行蒸馏的方法相比减轻了大量的计算量，而性能相对基线方法也有明显提升，而领域识别与知识迁移是在模态对齐的基础之上的额外提升，相对原始未对齐的方法具有明显提升。
表5表现的是整体性能，而XXXX和XXX是为了提升domain个性化的性能，由图5所示，有了后面两个方法，客户端在各自领域上==性能得到提升==。
-The Domain Recognition used in Section 3.3 is supported by ablation in Table 4. However, the used K-Means Clustering requires manual intervention in the process. It is also not explained how the number of clusters is chosen.
3.3节中使用的领域识别方法通过表4的消融实验得到验证。然而，其所采用的K均值聚类在过程中需要人工干预，且未说明聚类数量的选取依据。
A：在聚类方法中使用了Finch这种不指定聚类数量的方法，发现在聚类数量小于10的情况下算法均具有良好的实验效果，而数据集切分时就分为了5个领域，因此，在K聚类时自然使用5作为K的最优超参数，具体超参数的敏感性分析实验结果为……

**Questions.**

-In lines 223 to 229, Q is obtained from the QR decomposition of a random matrix A of size n x n. Does this mean both image and text embeddings must be the same size?  
-In lines 235 to 238, the method of embedding unimodal and multimodal clients is described. How is cross-modal fusion done in this case? I’m assuming it’s averaging the two currently, meaning the embeddings must be the same size. Can you clarify?  
-I don’t follow how the encryption is safe in this setup. If the server generates an A, and then performs a QR decomposition and gives Q to the clients, who then take their data-elements {x_1,...,x_N} and encrypt them with Q to get {Qx_1,...,Qx_N}, the server could recover x_1,...,x_N using Q^T? Does this setup rely on a trusted server for training and not extend to decentralized settings?  
-Maybe if a random client generates the matrix and performs QR decomposition, or every client generates an A and does a QR decomposition, then one client shares their Q for the first communication round, another client shares their Q for the second, but not to the server? Is this intuition correct?
- 在第223至229行中，Q是通过对尺寸为n×n的随机矩阵A进行QR分解得到的。这是否意味着图像和文本嵌入必须具有相同的维度？
A：不需要嵌入具有相同的维度，图像和文本嵌入在输入投影器之后会统一为相同的维度，这一设计在实际情况下是可行的。
- 在第235至238行中，描述了单模态与多模态客户端的嵌入处理方法。在这种情况下，跨模态融合是如何实现的？我推测目前采用的是对两种模态嵌入取平均的方法，这意味着嵌入必须具有相同维度。能否予以澄清？
A：在本文的实验中，多模态客户端的图像和文本模态嵌入融合时采用的是平均方法，与目前普遍研究采用的方式相同，嵌入在输入投影器之后就已经统一为了相同的维度。
- 我不理解这种设置下加密如何保证安全性。如果服务器生成矩阵A，进行QR分解后将Q分发给客户端，客户端随后用Q对其数据单元{x_1,...,x_N}进行加密得到{Qx_1,...,Qx_N}，那么服务器是否可以使用Q^T恢复出x_1,...,x_N？该方案是否依赖于可信服务器进行训练，而无法扩展至去中心化设置？
A：这种方案的确依赖于可信服务器，针对服务器不可信的情况目前未考虑。这一方向可以作为未来工作考虑。
- 或许可以考虑由随机客户端生成矩阵并进行QR分解，或者每个客户端生成各自的A并执行QR分解，然后由不同客户端在各通信轮次中共享其Q（但不对服务器共享）？这种思路是否正确？
A：这种方法新颖且有价值，在我们的架构中没有考虑，在当前主流的架构中，在联邦学习中考虑客户端之间的通信是通过服务器进行的，因此无法避免服务器对密钥的获取。这一思路可行，考虑这种半诚实的客户端的加入，需要在隐私保护方面考虑更加安全的机制。
### Minor Weaknesses

-Line 262, should be “Proof of the invariance” instead of “Prove of the invariance.”  
-Line 486, “validates that domain-specific training client-side domain personalization,” is confusing.  
-Sections 4.2.1 and 4.2.2 justify the hyperparameter choices for FedMMDP (Norm projector and cosine similarity for domain identification). On first reading, it wasn’t obvious why these tests were present. The key lines indicating why are lines 428 to 430 for section 4.2.1 and lines 456 to 458 for section 4.2.2  
-In lines 458 to 460, claiming “it is proved that the proposed method has good robustness to different clustering algorithms” is too strong since only empirical evidence is provided.
- 第262行，“Prove of the invariance”应为“Proof of the invariance”。
A：已在论文最新版本中进行修改。
- 第486行，“validates that domain-specific training client-side domain personalization”表述存在歧义。
A：已经将这句话的表述修改为：移除领域识别模块会导致性能下降，因为该算法在知识迁移过程中不再对领域进行区分。这证实了在我们的框架中进行领域感知学习的必要性，**并验证了特定领域的训练以及客户端的领域个性化的有效性**。
- 章节4.2.1与4.2.2为FedMMDP的超参数选择（Norm投影器及余弦相似度域识别）提供了依据。首次阅读时难以理解为何包含这些实验，其关键说明位于4.2.1节的第428至430行及4.2.2节的第456至458行。
A：4.2.1验证了RMG损失对于模态差距消除的有效性，而存在性能折损的问题需要后续微调解决。领域识别实验体现了本论文的加密过程对于各类聚类方法具有好的适应性，而由于norm投影器和K-means聚类算法表现出了最佳的效果，因此后续实验采用了这种配置方式。
4.2.1和4.2.2的目的是为本文方法选择合适的投影器结构和聚类算法。这是因为……
- 第458至460行声称“所提方法对不同聚类算法具有良好的鲁棒性”，该结论过于绝对，因仅提供了实证依据。
A：所提方法对实验中使用的一系列聚类方法具有普适性，适用于多样化的聚类方法。 
### Preliminary Recommendation

2: Weak Reject

### Justification For Recommendation And Suggestions For Rebuttal

See above

### Confidence Level

5: Expert - The reviewer is an authority in the specific subfield addressed by the paper. They are extremely confident in their evaluation and understanding of the work.