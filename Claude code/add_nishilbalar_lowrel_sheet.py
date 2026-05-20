import sys
import subprocess

try:
    import openpyxl
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "openpyxl", "-q"])
    import openpyxl

from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

EXCEL_PATH = r"D:\幻觉\notes\学术研究\幻觉\showlab论文总结.xlsx"
SHEET_NAME = "NishilBalar仓库_低相关_2025+"

HEADERS = ["序号", "论文全称", "arxiv", "年份会议", "代码开源", "来源仓库", "威胁度", "A2借鉴点", "一句话价值"]
COL_WIDTHS = [6, 55, 14, 22, 20, 10, 8, 55, 45]

# 威胁度映射：高A2相关→3/10，中→2/10，低→1/10，正交→0/10
# 格式：(序号, 论文全称, arxiv, 年份会议, 代码开源, 来源仓库, 威胁度, A2借鉴点, 一句话价值)
DATA = [
    (1, "Benchmark Evaluations, Applications, and Challenges of Large Vision Language Models: A Survey",
     "2501.02189", "2025 arXiv", "—", "NishilBalar", "1/10",
     "综述VLM评估体系，可查阅RAG/memory相关baseline",
     "survey，VLM评估与挑战综述"),

    (2, "Mirage in the Eyes: Hallucination Attack on Multi-modal LLMs with Only Attention Sink",
     "2501.15269", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：attention sink攻击幻觉，与A2无直接关联",
     "evaluation，attention sink幻觉攻击分析"),

    (3, "CHiP: Cross-modal Hierarchical Direct Preference Optimization for Multimodal LLMs",
     "2501.16629", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：DPO训练方法，推理期不介入",
     "mitigation，跨模态层级DPO训练"),

    (4, "LanP: Rethinking the Impact of Language Priors in Large Vision-Language Models",
     "2502.12359", "2025 arXiv", "—", "NishilBalar", "1/10",
     "language prior分析可作为A2 downweight的理论动机",
     "evaluation，语言先验对幻觉影响分析"),

    (5, "S-VCO: Symmetrical Visual Contrastive Optimization with Minimal Contrastive Images",
     "2502.13928", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：对比训练方法",
     "mitigation，对称视觉对比优化训练"),

    (6, "HLPU: Mitigating Low-Level Visual Hallucinations Requires Self-Awareness",
     "2503.20673", "2025 arXiv", "—", "NishilBalar", "1/10",
     "self-awareness机制与abstain动作思路相近，但聚焦视觉底层",
     "mitigation，低层视觉幻觉+自我感知"),

    (7, "DASH: Detection and Assessment of Systematic Hallucinations of VLMs",
     "2503.23573", "2025 arXiv", "—", "NishilBalar", "2/10",
     "系统性检测框架关注可识别模式，可为A2 quarantine逻辑提供参考",
     "detection，VLM系统性幻觉检测评估框架"),

    (8, "Decoupling Contrastive Decoding: Robust Hallucination Mitigation in Multimodal LLMs",
     "2504.08809", "2025 arXiv", "—", "NishilBalar", "1/10",
     "推理时干预但无retrieval成分，解耦思路可参考",
     "mitigation，解耦对比解码训练无关"),

    (9, "The Mirage of Performance Gains: Why Contrastive Decoding Fails to Address Multimodal Hallucination",
     "2504.10020", "2025 arXiv", "—", "NishilBalar", "3/10",
     "质疑对比解码有效性，指出幻觉根因在retrieval/知识层，与A2「admissibility≠reliability」论点高度共鸣，可作related work背书",
     "survey/analysis，对比解码无效性系统分析，P6精读候选"),

    (10, "ECD: Efficient Contrastive Decoding with Probabilistic Hallucination Detection",
     "2504.12137", "2025 arXiv", "—", "NishilBalar", "2/10",
     "轻量概率幻觉检测器+解码干预，meta-classification思路与A2可靠性估计相近",
     "detection/mitigation，概率幻觉检测+对比解码"),

    (11, "RePOPE: Impact of Annotation Errors on the POPE Benchmark",
     "2504.15707", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：benchmark标注质量分析",
     "evaluation，POPE标注误差影响分析"),

    (12, "Antidote: A Unified Framework for Mitigating LVLM Hallucinations in Counterfactual Presupposition and Object Perception",
     "2504.20468", "CVPR 2025", "—", "NishilBalar", "1/10",
     "反事实预设幻觉，与A2间接相关",
     "mitigation，反事实预设+对象感知统一框架，CVPR 2025"),

    (13, "BBVPE: Black-Box Visual Prompt Engineering for Mitigating Object Hallucination",
     "2504.21559", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：视觉prompt工程，训练/推理期视觉侧干预",
     "mitigation，黑盒视觉prompt工程"),

    (14, "Localizing Before Answering: A Hallucination Evaluation Benchmark for Grounded Medical Multimodal LLMs",
     "2505.00744", "2025 arXiv", "—", "NishilBalar", "1/10",
     "医疗grounding benchmark，abstain/escalate动作在医疗领域的应用参考",
     "evaluation，医疗多模态grounding幻觉benchmark"),

    (15, "A Comprehensive Analysis for Visual Object Hallucination in Large Vision-Language Models",
     "2505.01958", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：视觉对象幻觉数据驱动分析",
     "evaluation，视觉对象幻觉全面分析"),

    (16, "TTA Framework: Mitigating Image Captioning Hallucinations in Vision-Language Models",
     "2505.03420", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：TTA图像captioning幻觉缓解",
     "mitigation，测试时增强captioning幻觉抑制"),

    (17, "Critique Before Thinking: Mitigating Hallucination through Rationale-Augmented Instruction Tuning",
     "2505.07172", "2025 arXiv", "—", "NishilBalar", "1/10",
     "推理前先批判，rationale增强，与A2 escalate/quarantine推理链有共鸣",
     "mitigation，rationale增强指令微调"),

    (18, "CICD: Cross-Image Contrastive Decoding",
     "2505.10634", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：跨图像对比解码",
     "mitigation，跨图像对比解码策略"),

    (19, "EmotionHallucer: Evaluating Emotion Hallucinations in Multimodal LLMs",
     "2505.11405", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：情感幻觉benchmark",
     "evaluation，多模态情感幻觉评测"),

    (20, "MTRE: Diverging Towards Hallucination: Detection via Multi-token Aggregation",
     "2505.11741", "2025 arXiv", "—", "NishilBalar", "2/10",
     "多token聚合检测幻觉，推理时轻量检测器，与A2检测器设计相关",
     "detection，多token聚合推理时幻觉检测"),

    (21, "DCLA: Mitigating Hallucinations via Inter-Layer Consistency Aggregation",
     "2505.12343", "2025 arXiv", "—", "NishilBalar", "1/10",
     "跨层一致性聚合，推理时干预，无retrieval",
     "mitigation，层间一致性聚合"),

    (22, "SEVI: Aligning Attention Distribution to Information Flow for Hallucination Mitigation",
     "2505.14257", "2025 arXiv", "—", "NishilBalar", "1/10",
     "attention重分配与信息流对齐，推理时无retrieval",
     "mitigation，attention分布与信息流对齐"),

    (23, "OViP: Online Vision-Language Preference Learning",
     "2505.15963", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：在线preference learning训练",
     "mitigation，在线视觉语言偏好学习"),

    (24, "SSL: Steering LVLMs via Sparse Autoencoder for Hallucination Mitigation",
     "2505.16146", "2025 arXiv", "—", "NishilBalar", "1/10",
     "SAE特征干预，推理时方法，可类比A2推理期插件思路",
     "mitigation，稀疏自编码器特征干预"),

    (25, "SPIN: Mitigating Hallucinations via Image-Guided Head Suppression",
     "2505.16411", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：attention head抑制，偏视觉",
     "mitigation，图像引导attention head抑制"),

    (26, "Seeing Far and Clearly: Mitigating Hallucinations via Attention Causal Decoding",
     "2505.16652", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：attention因果解码",
     "mitigation，attention因果解码策略"),

    (27, "MoD: Mixture of Decoding: Attention-Inspired Adaptive Decoding",
     "2505.17061", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：自适应混合解码策略",
     "mitigation，attention启发混合解码"),

    (28, "ED: Mitigating Multimodal Hallucination via Attention-Guided Ensemble Decoding",
     "2505.17529", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：attention引导ensemble解码",
     "mitigation，attention引导集成解码"),

    (29, "VaLSe: Interpretable Vision-aware Latent Steering to Mitigate Object Hallucinations",
     "2505.17812", "2025 arXiv", "—", "NishilBalar", "1/10",
     "latent space steering，推理时干预，有可解释性成分",
     "mitigation，可解释视觉感知潜空间引导"),

    (30, "EVRB: Enhancing Visual Reliance via Bayesian Perspective on Hallucination Mitigation",
     "2505.19498", "2025 arXiv", "—", "NishilBalar", "2/10",
     "Bayesian视角估计视觉信息可靠性，与A2 reliability估计框架思路接近",
     "mitigation，Bayesian视角视觉可靠性估计"),

    (31, "C-PMI: Grounding Language with Vision via Conditional Mutual Information Calibrated Decoding",
     "2505.19678", "2025 arXiv", "—", "NishilBalar", "2/10",
     "条件互信息校准，信息论量化幻觉，与A2 reliability评分设计相关",
     "mitigation，条件互信息校准解码"),

    (32, "CAAC: Mitigating Hallucination via Adaptive Attention Calibration",
     "2505.21472", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：自适应attention校准",
     "mitigation，自适应attention校准"),

    (33, "CGC: Image Tokens Matter: Mitigating Hallucination via Latent Editing in Discrete Tokenizer-based LVLMs",
     "2505.21547", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：latent token编辑，训练/推理混合",
     "mitigation，离散tokenizer潜空间编辑"),

    (34, "MIRAGE: Assessing Hallucination in Multimodal Reasoning Chains of MLLM",
     "2505.24238", "2025 arXiv", "—", "NishilBalar", "2/10",
     "评估推理链中的幻觉，与A2在agent推理链上的escalate/quarantine逻辑直接相关",
     "evaluation，多模态推理链幻觉评估benchmark"),

    (35, "BIMA: Bijective Maximum Likelihood Learning Approach to Hallucination Prediction and Mitigation",
     "2505.24649", "2025 arXiv", "—", "NishilBalar", "1/10",
     "最大似然幻觉预测，有可靠性预测成分",
     "mitigation，双射最大似然幻觉预测"),

    (36, "EMPO: Entity-Centric Multimodal Preference Optimization",
     "2506.04039", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：实体中心preference优化训练",
     "mitigation，实体中心多模态偏好优化"),

    (37, "When Semantics Mislead Vision: Mitigating MLLMs Hallucinations in Scene Text Spotting",
     "2506.05551", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：场景文字识别幻觉",
     "mitigation，场景文字识别语义误导幻觉"),

    (38, "LPS: Mitigating Object Hallucination via Robust Local Perception Search",
     "2506.06729", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：局部感知搜索",
     "mitigation，鲁棒局部感知搜索"),

    (39, "SHE: Mitigating Behavioral Hallucination in Multimodal LLMs for Sequential Images",
     "2506.07184", "2025 arXiv", "—", "NishilBalar", "1/10",
     "序列图像行为幻觉，与agent顺序决策幻觉有共鸣",
     "mitigation，序列图像行为幻觉抑制"),

    (40, "ReVisiT: Revisit What You See: Disclose Language Prior via Vision Tokens for Efficient Guided Decoding",
     "2506.09522", "2025 arXiv", "—", "NishilBalar", "1/10",
     "推理时revisit轻量插件思路参考",
     "mitigation，视觉token语言先验揭示引导解码"),

    (41, "CLAIM: Mitigating Multilingual Object Hallucination via Cross-Lingual Attention Intervention",
     "2506.11073", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：多语言attention干预",
     "mitigation，跨语言attention干预多语言幻觉"),

    (42, "TL-DPO: Stop learning it all to mitigate visual hallucination, Focus on the hallucination target",
     "2506.11417", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：DPO训练方法",
     "mitigation，目标聚焦DPO训练"),

    (43, "TAI & HAI: Not All Tokens and Heads Are Equally Important: Dual-Level Attention Intervention",
     "2506.12609", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：双层attention干预",
     "mitigation，token和head级双层attention干预"),

    (44, "HKD4VLM: A Progressive Hybrid Knowledge Distillation Framework for Robust Multimodal Hallucination and Factuality Detection",
     "2506.13038", "2025 arXiv", "—", "NishilBalar", "2/10",
     "知识蒸馏factuality检测，关注事实性，与A2 admissibility vs reliability区分有关联",
     "detection，渐进式混合知识蒸馏factuality检测"),

    (45, "ASCD: Attention-Steerable Contrastive Decoding for Reducing Hallucination",
     "2506.14766", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：attention可控对比解码",
     "mitigation，attention可控对比解码"),

    (46, "HalluRNN: Mitigating Hallucinations via Recurrent Cross-Layer Reasoning",
     "2506.17587", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：RNN跨层推理",
     "mitigation，循环跨层推理幻觉缓解"),

    (47, "PRE-HAL: Visual hallucination detection via evidential conflict",
     "2506.19513", "2025 arXiv", "—", "NishilBalar", "3/10",
     "evidential conflict检测，多来源证据冲突判断幻觉，与A2的quarantine(冲突证据隔离)/downweight逻辑高度吻合，P3精读候选",
     "detection，证据冲突视觉幻觉检测，高度A2相关"),

    (48, "GRPO: Seeing is Believing? Mitigating OCR Hallucinations in Multimodal LLMs",
     "2506.20168", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：OCR幻觉缓解",
     "mitigation，OCR幻觉GRPO训练"),

    (49, "DLC: Mitigating Hallucination via Dynamic Logits Calibration",
     "2506.21509", "2025 arXiv", "—", "NishilBalar", "1/10",
     "动态logit校准，推理期可靠性调整",
     "mitigation，动态logit校准推理干预"),

    (50, "CAI: Caption-Sensitive Attention Intervention for Object Hallucination",
     "2506.23590", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：caption感知attention干预",
     "mitigation，caption感知attention干预"),

    (51, "ONLY: One-Layer Intervention Sufficiently Mitigates Hallucinations",
     "2507.00898", "2025 arXiv", "—", "NishilBalar", "1/10",
     "单层干预极简推理期方法，插件化思路参考",
     "mitigation，单层干预已足够缓解幻觉"),

    (52, "SEED: Identify, Isolate, and Purge: Mitigating Hallucinations via Self-Evolving Distillation",
     "2507.04680", "2025 arXiv", "—", "NishilBalar", "1/10",
     "Identify-Isolate-Purge三步与A2的quarantine策略有形式上的相似性",
     "mitigation，自进化蒸馏识别-隔离-清除幻觉"),

    (53, "ReLoop: Seeing Twice and Thinking Backwards via Closed-loop Training",
     "2507.04943", "2025 arXiv", "—", "NishilBalar", "1/10",
     "闭环训练有回溯验证思路，与A2多步校验相关",
     "mitigation，闭环训练二次视觉+逆向推理"),

    (54, "INTER: Mitigating Hallucination via Interaction Guidance Sampling",
     "2507.05056", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：交互采样",
     "mitigation，交互引导采样幻觉缓解"),

    (55, "MMMC: Robust Multimodal LLMs Against Modality Conflict",
     "2507.07151", "2025 arXiv", "—", "NishilBalar", "3/10",
     "modality conflict鲁棒性研究，modality conflict直接对应A2中检索内容与模型知识冲突，quarantine/downweight逻辑的直接动机，P4精读候选",
     "evaluation，多模态模态冲突鲁棒性，高度A2相关"),

    (56, "Energy-Guided Decoding for Object Hallucination Mitigation",
     "2507.07731", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：能量引导解码",
     "mitigation，能量引导解码对象幻觉"),

    (57, "MCA-LLaVA: Manhattan Causal Attention for Reducing Hallucination",
     "2507.09184", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：因果attention架构",
     "mitigation，Manhattan因果attention幻觉减少"),

    (58, "EVA: Extracting Visual Facts from Intermediate Layers for Mitigating Hallucinations",
     "2507.15652", "2025 arXiv", "—", "NishilBalar", "1/10",
     "从中间层提取视觉事实，有factual grounding成分",
     "mitigation，中间层视觉事实提取"),

    (59, "LISA: A Layer-wise Integration and Suppression Approach for Hallucination Mitigation",
     "2507.19110", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：层级整合抑制",
     "mitigation，层级整合抑制方法"),

    (60, "LOTUS: A Leaderboard for Detailed Image Captioning from Quality to Societal Bias",
     "2507.19362", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：captioning评测leaderboard",
     "evaluation，详细图像captioning质量与偏见评测"),

    (61, "TARS: MinMax Token-Adaptive Preference Strategy for MLLM Hallucination Reduction",
     "2507.21584", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：token自适应preference优化",
     "mitigation，MinMax token自适应偏好策略"),

    (62, "ViHallu: See Different, Think Better: Visual Variations Mitigating Hallucinations",
     "2507.22003", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：视觉变换增强",
     "mitigation，视觉变体增强幻觉缓解"),

    (63, "MIHBench: Benchmarking and Mitigating Multi-Image Hallucinations",
     "2508.00726", "2025 arXiv", "—", "NishilBalar", "1/10",
     "多图像幻觉benchmark，多源信息整合场景与A2类似",
     "evaluation，多图像幻觉benchmark与缓解"),

    (64, "MAP: Mitigating Hallucinations via Map-Level Attention Processing",
     "2508.01653", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：map级attention处理",
     "mitigation，map级attention处理幻觉"),

    (65, "Prompt-in-Image: Cure or Poison? Embedding Instructions Visually Alters Hallucination",
     "2508.01678", "2025 arXiv", "—", "NishilBalar", "1/10",
     "视觉prompt嵌入对幻觉的双向影响，有admissibility判断参考",
     "mitigation/evaluation，视觉嵌入prompt双向影响"),

    (66, "Modality Bias in LVLMs: Analyzing and Mitigating Object Hallucination via Attention Lens",
     "2508.02419", "2025 arXiv", "—", "NishilBalar", "1/10",
     "模态偏差分析，与A2 downweight模态权重相关",
     "mitigation，attention lens模态偏差分析"),

    (67, "SAVER: Mitigating Hallucinations via Style-Aware Visual Early Revision",
     "2508.03177", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：视觉早期修正",
     "mitigation，风格感知视觉早期修正"),

    (68, "IKOD: Mitigating Visual Attention Degradation in Large Vision-Language Models",
     "2508.03469", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：attention退化问题",
     "mitigation，视觉attention退化缓解"),

    (69, "Hacking Hallucinations of MLLMs with Causal Sufficiency and Necessity",
     "2508.04182", "2025 arXiv", "—", "NishilBalar", "2/10",
     "因果充分性和必要性分析幻觉，严格因果框架，与A2的admissibility判定有方法论关联",
     "mitigation，因果充分性必要性幻觉分析"),

    (70, "Obliviate: Analyzing and Mitigating Object Hallucination: A Training Bias Perspective",
     "2508.04567", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：训练偏差分析",
     "mitigation，训练偏差视角对象幻觉分析"),

    (71, "HOPE: What Makes 'Good' Distractors for Object Hallucination Evaluation",
     "2508.06530", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：扰动样本构建分析",
     "evaluation，对象幻觉评测扰动构建"),

    (72, "SHALE: A Scalable Benchmark for Fine-grained Hallucination Evaluation",
     "2508.09584", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：细粒度幻觉评测benchmark",
     "evaluation，细粒度幻觉评测可扩展benchmark"),

    (73, "MRFD: Multi-Region Fusion Decoding with Self-Consistency for Mitigating Hallucinations",
     "2508.10264", "2025 arXiv", "—", "NishilBalar", "1/10",
     "self-consistency多区域融合，与A2的accept条件(多来源一致)相关",
     "mitigation，多区域融合+自洽性解码"),

    (74, "GLSIM: Detecting Object Hallucinations in LVLMs via Global-Local Similarity",
     "2508.19972", "2025 arXiv", "—", "NishilBalar", "2/10",
     "全局-局部相似性轻量推理时检测器，与A2检测器轻量化要求匹配",
     "detection，全局-局部相似性对象幻觉检测"),

    (75, "CHAIR-DPO: Mitigating Hallucinations via Object-aware Preference Optimization",
     "2508.20181", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：DPO训练方法",
     "mitigation，对象感知偏好优化训练"),

    (76, "VPFC: Two Causes, Not One: Rethinking Omission and Fabrication Hallucinations",
     "2509.00371", "2025 arXiv", "—", "NishilBalar", "3/10",
     "区分omission(遗漏)vs fabrication(捏造)两类幻觉，直接对应A2不同动作(quarantine vs downweight)触发条件，P5精读候选",
     "mitigation，omission vs fabrication幻觉二因素分析，高度A2相关"),

    (77, "GACD: Mitigating Multimodal Hallucinations via Gradient-based Self-Reflection",
     "2509.03113", "2025 arXiv", "—", "NishilBalar", "1/10",
     "梯度self-reflection推理期内省",
     "mitigation，梯度引导自我反思幻觉缓解"),

    (78, "D-LEAF: Localizing and Correcting Hallucinations via Layer-to-head Attention Diagnostics",
     "2509.07864", "2025 arXiv", "—", "NishilBalar", "1/10",
     "层-头诊断轻量推理期幻觉定位",
     "mitigation，层-头attention诊断幻觉定位修正"),

    (79, "APASI: Mitigating Hallucinations by Self-Injecting Hallucinations",
     "2509.11287", "2025 arXiv", "—", "NishilBalar", "1/10",
     "通过注射幻觉来抑制幻觉，adversarial训练思路",
     "mitigation，自注入幻觉对抗训练"),

    (80, "VHBench-10: Diving into Mitigating Hallucinations from a Vision Perspective",
     "2509.13836", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：视觉维度benchmark",
     "evaluation，视觉视角幻觉benchmark"),

    (81, "ChartHal: A Fine-grained Framework Evaluating Hallucination in Chart Understanding",
     "2509.17481", "2025 arXiv", "—", "NishilBalar", "1/10",
     "图表幻觉评测，结构化数据幻觉与agent工具调用相关",
     "evaluation，图表理解细粒度幻觉框架"),

    (82, "ColorBlindnessEval: Can Vision-Language Models Pass Color Blindness Tests?",
     "2509.19070", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：颜色感知benchmark",
     "evaluation，色觉测试VLM能力评估"),

    (83, "NTP: Leveraging NTPs for Efficient Hallucination Detection in VLMs",
     "2509.20379", "2025 arXiv", "—", "NishilBalar", "2/10",
     "Next Token Prediction概率零额外成本幻觉检测，与A2轻量检测器设计高度相关",
     "detection，NTP概率高效幻觉检测"),

    (84, "Exposing Hallucinations To Suppress Them: VLMs Representation Editing with Generative Anchors",
     "2509.21997", "2025 arXiv", "—", "NishilBalar", "1/10",
     "表示编辑+generative anchor概念",
     "mitigation，生成anchor表示编辑幻觉抑制"),

    (85, "SCPO: Mitigating Visual Hallucinations via Semantic Curriculum Preference Optimization",
     "2509.24491", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：课程preference优化训练",
     "mitigation，语义课程偏好优化训练"),

    (86, "LayerCD: Mitigating Hallucination in Multimodal LLMs with Layer Contrastive Decoding",
     "2509.25177", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：层级对比解码",
     "mitigation，层级对比解码幻觉缓解"),

    (87, "MaskCD: Mitigating LVLM Hallucinations by Image Head Masked Contrastive Decoding",
     "2510.02790", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：mask对比解码",
     "mitigation，图像head mask对比解码"),

    (88, "Functional Attention Control: Mitigating Hallucination in Multimodal Reasoning via Functional Attention Control",
     "2510.10285", "2025 arXiv", "—", "NishilBalar", "1/10",
     "推理阶段attention控制，与A2 inference-time插件有形式相似性",
     "mitigation，功能性attention控制推理干预"),

    (89, "CMG: When Images Speak Louder: Mitigating Language Bias via Cross-Modal Guidance",
     "2510.10466", "2025 arXiv", "—", "NishilBalar", "1/10",
     "跨模态引导偏模态校准",
     "mitigation，跨模态引导语言偏差缓解"),

    (90, "OCR Guided Decoding: Vision Language Models Map Logos to Text via Semantic Entanglement",
     "2510.12287", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：OCR/logo语义纠缠",
     "mitigation，OCR引导解码logo语义纠缠"),

    (91, "SAVCD: Self-Augmented Visual Contrastive Decoding",
     "2510.13315", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：自增强视觉对比解码",
     "mitigation，自增强视觉对比解码"),

    (92, "TCD: Watermarking for Factuality: Tri-layer Contrastive Decoding",
     "2510.14304", "2025 arXiv", "—", "NishilBalar", "1/10",
     "Factuality水印，factuality引导生成有参考",
     "mitigation，三层对比解码factuality水印"),

    (93, "SHIELD: Suppressing Hallucinations In LVLM Encoders via Bias and Vulnerability Defense",
     "2510.16596", "2025 arXiv", "—", "NishilBalar", "1/10",
     "encoder防御偏安全，与A2的防护动机相近",
     "mitigation，encoder偏差漏洞防御"),

    (94, "ATED: Beyond Single Models: Adaptive Token Ensemble Decoding",
     "2510.18321", "2025 arXiv", "—", "NishilBalar", "1/10",
     "多模型ensemble token解码，aggregation策略参考",
     "mitigation，自适应token集成解码多模型"),

    (95, "PruneHal: Reducing Hallucinations via Adaptive KV Cache Pruning",
     "2510.19183", "2025 arXiv", "—", "NishilBalar", "2/10",
     "KV cache自适应剪枝推理时内存管理，与A2 memory store管理(quarantine旧/冲突条目)有概念关联",
     "mitigation，自适应KV cache剪枝幻觉减少"),

    (96, "GIFT: Capturing Gaze Shifts for Guidance: Cross-Modal Fusion Enhancement for Hallucination Mitigation",
     "2510.22067", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：gaze+跨模态融合",
     "mitigation，视线转移捕获跨模态融合增强"),

    (97, "Generating Accurate and Detailed Captions for High-Resolution Images",
     "2510.27164", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：高分辨率captioning",
     "mitigation，高分辨率图像准确详细captioning"),

    (98, "Common-O Bench: What's in Common? Multimodal Models Hallucinate When Reasoning Across Scenes",
     "2511.03768", "2025 arXiv", "—", "NishilBalar", "2/10",
     "跨场景推理幻觉，multi-scene类比agent跨步骤记忆推理，与A2多步escalate逻辑相关",
     "evaluation，跨场景推理多模态幻觉benchmark"),

    (99, "VisAlign: Towards Mitigating Hallucinations by Refining Textual Embeddings",
     "2511.05017", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：文本embedding精炼",
     "mitigation，文本embedding精炼幻觉缓解"),

    (100, "IRI: Causal Tracing of Object Representations in Large VLMs: Mechanistic Interpretability and Hallucination Mitigation",
     "2511.05923", "2025 arXiv", "—", "NishilBalar", "2/10",
     "因果追踪+可解释性，识别幻觉在模型内部来源，与A2 quarantine判断(哪个检索条目引发幻觉)有方法论关联",
     "mitigation，因果追踪对象表示可解释性"),

    (101, "VTACR: Causally-Grounded Dual-Path Attention Intervention for Object Hallucination Mitigation",
     "2511.09018", "2025 arXiv", "—", "NishilBalar", "1/10",
     "双路径因果attention，有因果成分",
     "mitigation，因果接地双路径attention干预"),

    (102, "Causal-HalBench: Uncovering LVLMs Object Hallucinations Through Causal Intervention",
     "2511.10268", "2025 arXiv", "—", "NishilBalar", "2/10",
     "因果干预benchmark，验证幻觉的因果机制，可为A2的admissibility判断提供因果支撑",
     "evaluation，因果干预对象幻觉机制benchmark"),

    (103, "TACO: Taming Object Hallucinations with Verified Atomic Confidence Estimation",
     "2511.10292", "2025 arXiv", "—", "NishilBalar", "3/10",
     "per-claim原子级置信度验证，「verified atomic confidence」与A2五动作决策直接对应，P1精读候选(注意与已读2511.09228区分)",
     "mitigation，原子级置信度验证对象幻觉，高度A2相关"),

    (104, "PAS: Prelim Attention Score for Detecting Object Hallucinations",
     "2511.11502", "2025 arXiv", "—", "NishilBalar", "2/10",
     "预先attention score检测，零额外参数推理时检测，与A2检测器轻量化要求匹配",
     "detection，预先attention score零参数幻觉检测"),

    (105, "SRF: Suppressing VLM Hallucinations with Spectral Representation Filtering",
     "2511.12220", "2025 arXiv", "—", "NishilBalar", "1/10",
     "频域表示过滤，新颖但A2相关性有限",
     "mitigation，频谱表示过滤幻觉抑制"),

    (106, "HEDGE: Hallucination Estimation via Dense Geometric Entropy for VQA",
     "2511.12693", "2025 arXiv", "—", "NishilBalar", "1/10",
     "几何熵不确定性量化，有参考价值",
     "detection，密集几何熵幻觉估计VQA"),

    (107, "What Color Is It? A Text-Interference Multimodal Hallucination Benchmark",
     "2511.13400", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：颜色干扰benchmark",
     "evaluation，文本干扰颜色幻觉benchmark"),

    (108, "MVI-Bench: Benchmarking Robustness to Misleading Visual Inputs",
     "2511.14159", "2025 arXiv", "—", "NishilBalar", "1/10",
     "误导视觉输入鲁棒性，与A2 quarantine错误检索内容相关",
     "evaluation，误导视觉输入鲁棒性benchmark"),

    (109, "Intervene-All-Paths: Unified Mitigation of LVLM Hallucinations across Alignment Formats",
     "2511.17254", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：多路径干预训练",
     "mitigation，统一多路径对齐格式干预"),

    (110, "AGE-VLM: Attention Guided Alignment in Efficient Vision-Language Models",
     "2511.17793", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：attention alignment训练",
     "mitigation，attention引导对齐高效VLM"),

    (111, "VGA: Tell Model Where to Look: Mitigating Hallucinations via Vision-Guided Attention",
     "2511.20032", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：视觉引导attention",
     "mitigation，视觉引导attention幻觉缓解"),

    (112, "Optimizing LVLMs with On-Policy Data for Effective Hallucination Mitigation",
     "2512.00706", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：on-policy训练",
     "mitigation，on-policy数据优化幻觉缓解"),

    (113, "InEx: Hallucination Mitigation via Introspection and Cross-Modal Multi-Agent Collaboration",
     "2512.03542", "2025 arXiv", "—", "NishilBalar", "3/10",
     "multi-agent协作+内省幻觉缓解，escalate动作(交给另一agent验证)的具体实现参考，P2精读候选",
     "mitigation，多agent内省协作幻觉缓解，高度A2相关"),

    (114, "SANTA: Mitigating Object and Action Hallucinations via Self-Augmented Contrastive Alignment",
     "2512.04356", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：对比alignment训练",
     "mitigation，自增强对比对齐对象动作幻觉"),

    (115, "CG-VLM: Conscious Gaze: Adaptive Attention Mechanisms for Hallucination Mitigation",
     "2512.05546", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：gaze attention自适应机制",
     "mitigation，意识视线自适应attention机制"),

    (116, "Toward More Reliable Artificial Intelligence: Reducing Hallucinations in Vision-Language Models",
     "2512.07564", "2025 arXiv", "—", "NishilBalar", "1/10",
     "reliability综论，标题关键词与A2目标一致，值得翻",
     "mitigation，可靠AI视觉语言幻觉减少综述"),

    (117, "HalluShift++: Bridging Language and Vision via Internal Representation Shifts for Hierarchical Hallucinations",
     "2512.07687", "2025 arXiv", "—", "NishilBalar", "1/10",
     "表示偏移检测层级幻觉，representation-level检测参考",
     "detection，内部表示偏移层级幻觉检测"),

    (118, "SAVE: Sparse Autoencoder-Driven Visual Information Enhancement for Object Hallucination",
     "2512.07730", "2025 arXiv", "—", "NishilBalar", "1/10",
     "SAE视觉信息增强",
     "mitigation，稀疏自编码器视觉信息增强"),

    (119, "VEGAS: Mitigating Hallucinations via Vision-Encoder Attention Guided Adaptive Steering",
     "2512.12089", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：encoder attention steering",
     "mitigation，视觉编码器attention引导自适应"),

    (120, "VDC: Revealing Perception and Generation Dynamics in LVLMs via Validated Dominance Correction",
     "2512.18813", "2025 arXiv", "—", "NishilBalar", "1/10",
     "「Validated Dominance」与A2的reliability验证框架有形式相近性",
     "mitigation，验证主导性修正感知生成动态"),

    (121, "HDD: Watch Closely: Mitigating Object Hallucination via Disentangled Decoding",
     "2512.19070", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：解耦解码",
     "mitigation，解耦解码对象幻觉缓解"),

    (122, "ALEAHallu: Look Closer! An Adversarial Parametric Editing Framework for Hallucination Mitigation",
     "2512.21999", "2025 arXiv", "—", "NishilBalar", "0/10",
     "正交：对抗参数编辑",
     "mitigation，对抗参数编辑幻觉缓解"),

    (123, "CoFi-Dec: Hallucination-Resistant Decoding via Coarse-to-Fine Generative Feedback",
     "2512.23453", "2025 arXiv", "—", "NishilBalar", "1/10",
     "粗到细生成反馈推理期迭代修正参考",
     "mitigation，粗到细生成反馈抗幻觉解码"),

    (124, "DA-DPO: Cost-efficient Difficulty-aware Preference Optimization",
     "2601.00623", "2026 arXiv", "—", "NishilBalar", "0/10",
     "正交：difficulty-aware DPO训练",
     "mitigation，难度感知cost高效偏好优化"),

    (125, "CRoPS: A Training-Free Hallucination Mitigation Framework for Vision-Language Models",
     "2601.00659", "2026 arXiv", "—", "NishilBalar", "2/10",
     "无需训练的幻觉缓解框架，training-free+inference-time，与A2的plug-in设计思路完全对齐，P8精读候选",
     "mitigation，training-free幻觉缓解框架，A2 plug-in对标"),

    (126, "AFTER: Mitigating the Object Hallucination via Adaptive Factual-Guided Activation Editing",
     "2601.01957", "2026 arXiv", "—", "NishilBalar", "1/10",
     "事实引导激活编辑，factual guidance成分",
     "mitigation，自适应事实引导激活编辑"),

    (127, "TGIF: Text-Guided Layer Fusion Mitigates Hallucination in Multimodal LLMs",
     "2601.03100", "2026 arXiv", "—", "NishilBalar", "0/10",
     "正交：层融合",
     "mitigation，文本引导层融合幻觉缓解"),

    (128, "SDCD: Structure-Disrupted Contrastive Decoding for Mitigating Hallucinations",
     "2601.03500", "2026 arXiv", "—", "NishilBalar", "0/10",
     "正交：结构扰动对比解码",
     "mitigation，结构扰动对比解码幻觉缓解"),

    (129, "VLI: Vision-Language Introspection: Mitigating Overconfident Hallucinations via Interpretable Bi-Causal Steering",
     "2601.05159", "2026 arXiv", "—", "NishilBalar", "2/10",
     "内省+过度自信幻觉bi-causal分析，与A2的abstain动作(模型过度自信但实际有误时强制弃答)高度相关，P9精读候选",
     "mitigation，视觉语言内省双因果过度自信幻觉"),

    (130, "PIH: Mechanisms of Prompt-Induced Hallucination in Vision-Language Models",
     "2601.05201", "2026 arXiv", "—", "NishilBalar", "1/10",
     "prompt诱导幻觉机制分析，可用于A2的escalate触发条件设计",
     "evaluation，prompt诱导幻觉机制分析"),

    (131, "VIB-Probe: Detecting and Mitigating Hallucinations via Variational Information Bottleneck",
     "2601.05547", "2026 arXiv", "—", "NishilBalar", "2/10",
     "变分信息瓶颈信息压缩可靠性检测，与A2 admissibility过滤设计有方法论关联",
     "mitigation，变分信息瓶颈幻觉检测缓解"),

    (132, "NTK: Hallucination-Resistant MLLMs via Caption Feedback, Diversity-Aware Sampling, and Conflict Regularization",
     "2601.06224", "2026 arXiv", "—", "NishilBalar", "3/10",
     "conflict regularization与A2 quarantine/downweight直接对应；diversity-aware采样可参考A2多来源融合策略，P7精读候选",
     "mitigation，冲突正则化+diversity采样抗幻觉，高度A2相关"),

    (133, "ACG: Attention-space Contrastive Guidance for Efficient Hallucination Mitigation",
     "2601.13707", "2026 arXiv", "—", "NishilBalar", "1/10",
     "attention对比引导，高效推理期方法",
     "mitigation，attention空间对比引导高效幻觉缓解"),

    (134, "SARE: Beyond Superficial Unlearning: Sharpness-Aware Robust Erasure of Hallucinations",
     "2601.16527", "2026 arXiv", "—", "NishilBalar", "0/10",
     "正交：unlearning方法",
     "mitigation，锐度感知鲁棒幻觉擦除"),

    (135, "LVLMs-Saliency: Hallucination Begins Where Saliency Drops",
     "2601.20279", "2026 arXiv", "—", "NishilBalar", "1/10",
     "saliency分析幻觉起源，interpretability参考",
     "mitigation，saliency下降幻觉起点分析"),

    (136, "OSGA: One-shot Optimized Steering Vector for Hallucination Mitigation",
     "2601.23041", "2026 arXiv", "—", "NishilBalar", "1/10",
     "one-shot steering vector推理期干预",
     "mitigation，单样本优化steering vector幻觉缓解"),

    (137, "CNS: Towards Interpretable Hallucination Analysis and Mitigation via Contrastive Neuron Steering",
     "2602.00621", "2026 arXiv", "—", "NishilBalar", "1/10",
     "神经元级别对比干预，可解释性分析",
     "mitigation，对比神经元引导可解释幻觉分析"),

    (138, "ResDec: Residual Decoding: Mitigating Hallucinations via History-Aware Residual Guidance",
     "2602.01740", "2026 arXiv", "—", "NishilBalar", "2/10",
     "history-aware残差引导，与A2 memory store历史记忆用于当前判断概念吻合，P10精读候选",
     "mitigation，历史感知残差引导解码，中度A2相关"),

    (139, "MACD: Model-Aware Contrastive Decoding via Counterfactual Data",
     "2602.04268", "2026 arXiv", "—", "NishilBalar", "1/10",
     "反事实对比解码，模型感知",
     "mitigation，模型感知反事实对比解码"),

    (140, "CFHR: Once Correct, Still Wrong: Counterfactual Hallucination in Multilingual VLMs",
     "2602.05437", "2026 arXiv", "—", "NishilBalar", "1/10",
     "多语言反事实幻觉，域外场景参考",
     "evaluation，多语言反事实幻觉分析"),
]


def make_sheet(wb):
    if SHEET_NAME in wb.sheetnames:
        del wb[SHEET_NAME]

    ws = wb.create_sheet(SHEET_NAME)

    for i, w in enumerate(COL_WIDTHS, 1):
        ws.column_dimensions[get_column_letter(i)].width = w

    header_fill = PatternFill("solid", fgColor="4472C4")
    header_font = Font(bold=True, color="FFFFFF", size=11)
    header_align = Alignment(horizontal="center", vertical="center", wrap_text=True)

    ws.row_dimensions[1].height = 30
    for col, h in enumerate(HEADERS, 1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = header_align

    # 威胁度颜色标注：3→橙，2→黄，1/0→默认
    orange_fill = PatternFill("solid", fgColor="F4B942")
    yellow_fill = PatternFill("solid", fgColor="FFF2CC")
    alt_fill    = PatternFill("solid", fgColor="EBF3FB")

    data_center = Alignment(horizontal="center", vertical="center", wrap_text=True)
    data_left   = Alignment(horizontal="left",   vertical="center", wrap_text=True)

    for row_idx, row_data in enumerate(DATA, 2):
        ws.row_dimensions[row_idx].height = 65
        threat = str(row_data[6])
        if threat.startswith("3"):
            row_fill = orange_fill
        elif threat.startswith("2"):
            row_fill = yellow_fill
        elif row_idx % 2 == 0:
            row_fill = alt_fill
        else:
            row_fill = None

        for col_idx, val in enumerate(row_data, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=str(val))
            if col_idx in (1, 3, 4, 6, 7):
                cell.alignment = data_center
            else:
                cell.alignment = data_left
            if row_fill:
                cell.fill = row_fill

    print(f"Sheet '{SHEET_NAME}' 写入完成，共 {len(DATA)} 行。")
    print(f"威胁度3/10（精读候选）: {sum(1 for r in DATA if str(r[6]).startswith('3'))} 篇")
    print(f"威胁度2/10（中度相关）: {sum(1 for r in DATA if str(r[6]).startswith('2'))} 篇")


def main():
    wb = load_workbook(EXCEL_PATH)
    make_sheet(wb)
    wb.save(EXCEL_PATH)
    print(f"已保存：{EXCEL_PATH}")
    print(f"现有 sheets：{wb.sheetnames}")


if __name__ == "__main__":
    main()
