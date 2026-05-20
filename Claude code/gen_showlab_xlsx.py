"""Generate showlab L1+L2 paper summary xlsx using xlsxwriter."""
import xlsxwriter

OUT = r"D:\幻觉\notes\学术研究\幻觉\showlab论文L1L2总结.xlsx"

rows = [
    # L1 25 篇
    (1, "Alleviating Hallucination in Large Vision-Language Models with Active Retrieval Augmentation", "2408.00555", "2024 arXiv", "否", "Reference", 3,
     "触发时机重要 > 检索量;query-aware 触发优于置信度阈值", "retrieval timing matters more than retrieval volume,A2 motivation 间接背书"),
    (2, "Reminding Multimodal Large Language Models of Object-aware Knowledge with Retrieved Tags", "2406.10839", "EMNLP 2024", "否", "Reference", 3,
     "adaptive weight tuner(余弦相似度软降权)→ A2 downweight 动作的对照", "TUNA 只做 soft downweight,A2 五动作完整"),
    (3, "Memory-Space Visual Retracing for Mitigating Hallucinations in Large Vision-Language Models", "2410.03577", "ICML 2025", "是", "Reference", 0,
     "无", "名字 Memory-Space 是障眼法,实际 FFN 参数化记忆,与 A2 外部 store 完全无交集"),
    (4, "Filtering Retrieval-Augmented Generation Mitigates Hallucinations in Visual Question Answering", "2502.18536", "ICCV 2025 Workshop", "否", "命名撞车", 2,
     "答案层 grounding score 思路弱借鉴", "Filter 实际是答案层事后检测,A2 用 usage control 避开 filtering"),
    (5, "Pensieve: Retrospect-then-Compare Mitigates Visual Hallucination", "2403.14401", "2024 arXiv", "是", "Reference", 4,
     "token-level logit 干预,跟 A2 粒度不同", "A2 在 memory-chunk 层,Pensieve 在 token-logit 层,可对比"),
    (6, "Woodpecker: Hallucination Correction for Multimodal Large Language Models", "2310.16045", "ECCV 2024", "是", "Reference + 方法学祖先", 5,
     "5 步 pipeline 同构 → A2 是 Woodpecker 加 admissibility 门控", "经典 post-hoc correction,A2 在结构上是它的下一代"),
    (7, "Analyzing and Mitigating Object Hallucinations in Large Vision-Language Models", "2310.00754", "ICLR 2024", "是", "Reference", 3,
     "三因素(共现/不确定性/位置)+ [IDK] 遮蔽思路", "经典 post-hoc revision,不确定性信号可借鉴"),
    (8, "Detecting and Preventing Hallucinations in Large Vision Language Models", "2308.06394", "AAAI 2024", "仅数据集", "Reference", 3,
     "子句级 3 类标注 schema(Accurate/Inaccurate/Analysis)", "Scale AI,M-HalDetect 数据集可借鉴标注格式"),
    (9, "Unsolvable Problem Detection: Robust Understanding Evaluation for Large Multimodal Models", "2403.20331", "ACL 2025 Main", "是", "Reference", 4,
     "3 类不可解(AAD/IASD/IVQD)→ 映射到 agent 工具空返/工具矛盾/记忆不搭", "Dual Accuracy < 6% 是 A2 abstain motivation 金句"),
    (10, "Measuring Epistemic Humility in Multimodal Large Language Models (HumbleBench)", "2509.09658", "2025 arXiv", "是", "Reference", 3,
     "评测设计原则(显式 abstain 选项 + 压力子集)", "HumbleBench-E 上 SOTA 模型崩溃到 0.06%,A2 abstain 价值证据"),
    (11, "Detecting Hallucination in Large Vision-Language Model via Uncertainty Estimation (VL-Uncertainty)", "2411.11919", "2024 arXiv", "是", "Reference + 可融合信号源", 4,
     "熵值作 A2 admissibility 连续输入", "双向 NLI 聚类 + 熵公式,可作 A2 上游信号"),
    (12, "I Know You Don't Know: Visually Dehallucinative Instruction Generation (VQAv2-IDK / IDK-Instructions)", "2402.09717", "2024 arXiv", "是", "Reference", 3,
     "abstention 训练数据构造方法可迁移", "4 类 IDK 数据(Unanswerable/False/DontKnow/NotSure)→ A2 abstain 训练起点"),
    (13, "HalLoc: Token-level Localization of Hallucinations for Vision Language Models", "2506.10286", "CVPR 2025", "是", "Reference + 信号源", 4,
     "token-level 幻觉概率作 A2 admissibility 外部信号", "155K 标注 + 现成 checkpoint,A2 可直接接入"),
    (14, "Unified Hallucination Detection for Multimodal Large Language Models (MHaluBench / UNIHD)", "2402.03190", "ACL 2024", "是", "Reference", 5,
     "自动工具路由(按幻觉类型选工具)+ Claim 拆分", "UNIHD 是 detection,A2 是 in-context suppression,定位区分"),
    (15, "Pelican: Correcting Hallucination in Vision-LLMs via Claim Decomposition and Program-of-Thought Verification", "2407.02352", "2024 arXiv", "否", "Reference", 4,
     "谓词级 claim decomposition + 中间变量绑定", "A2 extends 这个范式到 agent memory(用 extends 不用 inspired by)"),
    (16, "Visual Fact Checker: Enabling High-Fidelity Detailed Caption Generation", "2404.19752", "CVPR 2024", "否", "Reference", 4,
     "verification-in-the-loop 范式", "A2 extends verification-in-the-loop 到 agent action space"),
    (17, "Self-Correcting Decoding with Generative Feedback for Mitigating Hallucinations in Large Vision-Language Models (DeGF)", "2502.06130", "ICLR 2025", "是", "Reference", 3,
     "JSD 阈值机制可借鉴", "4× 延迟,纯生成式自校正代价高 → A2 引入显式 memory 更经济"),
    (18, "Logical Closed Loop: Uncovering Object Hallucinations in Large Vision-Language Models (LogicCheckGPT)", "2402.11622", "ACL 2024 Findings", "是", "Reference", 4,
     "双向闭环自洽检测思路 → agent step t → t+k 反向核查(open question)", "post-hoc 自洽,A2 用外部规则,不同源"),
    (19, "Volcano: Mitigating Multimodal Hallucination through Self-Feedback Guided Revision", "2311.07362", "2023 arXiv", "是", "Reference + Baseline", 5,
     "self-feedback 4 阶段循环(生成/反馈/修订/决策)", "跟 Woodpecker/LURE 同属 post-hoc revision,A2 应当作 baseline"),
    (20, "Interpreting and Mitigating Hallucination in MLLMs through Multi-Agent Debate (MAD)", "2407.20505", "2024 arXiv", "是", "弱 Reference", 3,
     "多源聚合直觉 → A2 多 memory 投票", "起源是 Condorcet Jury,非 MAD 原创,低调引用"),
    (21, "Investigating and Mitigating the Multimodal Hallucination Snowballing in Large Vision-Language Models (MMHalSnowball)", "2407.00569", "ACL 2024 Main", "是", "⚠️ 部分威胁 - 必须正面对抗", 8,
     "双对照 HalluConv vs CleanConv 评测构造", "幻觉传播立题已被占,A2 必须守跨模块垂直传播 vs 单模型水平传播区分"),
    (22, "Mitigating Dialogue Hallucination for Large Vision Language Models via Adversarial Instruction Tuning (AIT / EvalDial)", "2403.10492", "2024 arXiv", "是", "Reference", 3,
     "轮次累积证据(Table 6, GQA 1轮 55.8% → 4轮 48.5%)可援引到 A2 motivation", "训练时方案,A2 inference-time 定位天然区分"),
    (23, "Self-Introspective Decoding: Alleviating Hallucinations for Large Vision-Language Models (SID)", "2408.02032", "2024 arXiv", "是", "Reference", 2,
     "introspection 名不副实(只是注意力分数统计)", "token-logit 干预,跟 A2 不同层"),
    (24, "LongHalQA: Long-Context Hallucination Evaluation for MultiModal Large Language Models", "2410.09962", "2024 arXiv", "是", "Reference + 概念区分", 2,
     "long-output ≠ long-term memory 概念区分", "Long-context 是夸张措辞,实际只 189 词,跟 A2 长程记忆不同"),
    (25, "VGA: Vision GUI Assistant - Minimizing Hallucinations through Image-Centric Fine-Tuning", "2406.14056", "EMNLP 2024", "是", "Reference", 2,
     "A2 适用黑盒 LLM(对比 VGA 必须微调)", "GUI 理解型(非 agent),A2 工程性优势点"),

    # L2 28 篇
    (26, "Hallucination of Multimodal Large Language Models: A Survey", "2404.18930", "2024 arXiv", "-", "Survey 引用", 1,
     "A2 framing 一级引用,taxonomy 完全无 admissibility 维度 → A2 gap 论据", "NUS,228 引用,最权威 MLLM hallucination survey"),
    (27, "A Survey on Hallucination in Large Vision-Language Models", "2402.00253", "2024 arXiv", "-", "Survey 引用", 1,
     "5 类 pipeline 分类无 RAG 子节", "华为诺亚,A2 可引用为 underexplored axis 证据"),
    (28, "CutPaste and Find: Efficient Multimodal Hallucination Detector with Visual-aid Knowledge Base", "2502.12591", "2025 arXiv", "否", "降级 L3", 2,
     "Scaling Factor 归一化公式 s = s / max(S) 防频率偏差", "KB 检索路线,代码未开源,降级"),
    (29, "Beyond Logit Lens: Contextual Embeddings for Robust Hallucination Detection and Grounding in Multimodal LLMs", "2411.19187", "NAACL 2025 Main", "否", "选读 + 信号源", 4,
     "embedding cosine 作 A2 admissibility 信号(中间层而非最后层)", "Count 类别失败,A2 设计需 fallback"),
    (30, "DHCP: Detecting Hallucinations by Cross-modal Attention Pattern in Large Vision-Language Models", "2411.18659", "ACM MM 2025", "是", "降级 L3", 2,
     "cross-modal attention 信号", "纯文本 agent 无 cross-modal,信号不存在"),
    (31, "Pre-Training Detectors with Corrupted Grounding Data", "2409.00238", "2024 arXiv (Scale AI)", "否", "🚀 升级 L1", 5,
     "corrupted grounding 数据构造 → A2 admissibility 分类器无监督训练方案", "可解决 A2 标注数据成本痛点,两阶段(合成预训练+少量真实微调)"),
    (32, "MFC-Bench: Benchmarking Multimodal Fact-Checking with Large Vision-Language Models", "2406.11288", "2024 arXiv", "是", "降级 L3", 1,
     "Veracity Classification 范式", "外部 fact-checking,跟 agent 几乎无关"),
    (33, "MetaToken: Detecting Hallucination in Image Descriptions by Meta Classification", "2405.19186", "2024 arXiv", "否", "选读 + 信号源", 4,
     "meta classification 12+G 维特征 + 校准概率(ECE<2%)框架", "需开源 LVLM 内部状态,黑盒 API 不行"),
    (34, "How Easy is It to Fool Your Multimodal LLMs? An Empirical Analysis on Deceptive Prompts (MAD-Bench)", "2402.13220", "2024 arXiv", "部分", "选读 + 反例集", 4,
     "1000 条 deceptive prompt → A2 admissibility 反例集;think-twice 补丁作消融 baseline", "Non-existent Object 类(778条)易迁移到 A2 文本 agent"),
    (35, "FaithScore: Evaluating Hallucinations in Large Vision-Language Models", "2311.01477", "2023 arXiv", "是", "选读", 3,
     "原子事实分解流程(5 类:entity/count/color/relation/other)可迁移到 A2 评测", "reference-free faithfulness 概念,Pearson r=48.17%"),
    (36, "TruthPrInt: Mitigating LVLM Object Hallucination Via Latent Truthful-Guided Pre-Intervention", "2503.10602", "ICCV 2025", "是", "🚀 升级 L1", 6,
     "pre-intervention 边界约束(句内回溯/5步上限/τ阈值)与 A2 admissibility 形式对应", "plug-in 形式,代码开源,可作直接对比 baseline"),
    (37, "HalCECE: A Framework for Explainable Hallucination Detection through Conceptual Counterfactuals in Image Captioning", "2503.00436", "XAI World Conference 2025", "否", "选读", 2,
     "反事实最小编辑(WordNet 距离)→ A2 admissibility 解释(nearest admissible counterfactual)", "把 admissibility 从二值标签升级为可导航解释"),
    (38, "Exploring Causes and Mitigation of Hallucinations in Large Vision Language Models", "2502.16842", "2025 arXiv", "否", "降级 L3", 1,
     "无", "LVLM decoding 干预,跟 agent 无关"),
    (39, "Mitigating Hallucinations in Multimodal Spatial Relations through Constraint-Aware Prompting (CAP)", "2502.08317", "2025 arXiv", "是", "降级 L3", 1,
     "双向约束 + 传递约束的 prompt 一致性思路", "空间关系幻觉,跟 A2 弱相关"),
    (40, "PAINT: Paying Attention to INformed Tokens to Mitigate Hallucination in Large Vision-Language Models", "2501.12206", "2025 arXiv", "是", "降级 L3", 2,
     "token 分类 + 差异化增益思路", "跟 A2 方向相反(增强 vs 抑制),单数据集单模型可信度打折"),
    (41, "Combating Multimodal LLM Hallucination via Bottom-Up Holistic Reasoning", "2412.11124", "2024 arXiv", "否", "选读 + motivation 金句", 3,
     "输入文本冲突检测模块 + 47.8% 用户查询含视觉不一致(金句)", "多信号融合思路跟 A2 同源"),
    (42, "Thinking Before Looking: Improving Multimodal LLM Reasoning via Mitigating Visual Hallucination (VIC)", "2411.12591", "2024 arXiv", "是", "选读 + 同源", 4,
     "thinking before looking 结构与 A2 同源(接触外部信息前做纯语言推理)", "VIC 是规划性(怎么看),A2 是过滤性(该不该用)"),
    (43, "Reducing Hallucinations in Vision-Language Models via Latent Space Steering (VTI)", "2410.15778", "2024 arXiv", "是", "选读 + 互补", 3,
     "好-坏样本激活差 + PCA 范式 → A2 上游过滤 + VTI 下游矫正双层防线", "用 visual + textual 方向向量,叠加到隐空间"),
    (44, "Interpreting and Editing Vision-Language Representations to Mitigate Hallucinations (VL-Interp)", "2410.02762", "2024 arXiv", "是", "选读", 3,
     "ProjectAway 正交化(0 参数 0 训练)", "image embedding 编辑,A2 在 prompt 层不同,可互补"),
    (45, "HELPD: Mitigating Hallucination of LVLMs by Hierarchical Feedback Learning with Vision-enhanced Penalty Decoding", "2409.20429", "EMNLP 2024", "是", "降级 L3", 2,
     "双粒度反馈(object F1 + sentence GPT-4 评分)", "训练时方案,不适配 inference plug-in"),
    (46, "A Unified Hallucination Mitigation Framework for Large Vision-Language Models (Dentist)", "2409.16494", "TMLR 2024", "是", "降级 L3", 2,
     "perception/reasoning 二分策略", "黑盒依赖 ChatGPT API,不适配 plug-in"),
    (47, "Look, Compare, Decide: Alleviating Hallucination in Large Vision-Language Models via Multi-View Multi-Path Reasoning (MVP)", "2408.17150", "2024 arXiv", "是", "选读 + 公式可移植", 4,
     "多信号加权聚合公式 S = sum_i alpha_i sum_j M_ij (p(A1)-p(A2)) 数学结构与 A2 admissibility 一致", "概率差代替原始概率避免校准偏差,A2 信号归一化可参照"),
    (48, "Reflective Instruction Tuning: Mitigating Hallucinations in Large Vision-Language Models (REVERIE)", "2407.11422", "2024 arXiv", "是", "选读 + 数据范式", 4,
     "正/负 rationale 双轨数据构造 → A2 admissibility 训练负例起点", "115K 数据集 + 代码开源,POPE +12.7 MME +348"),
    (49, "Cantor: Inspiring Multimodal Chain-of-Thought of MLLM", "2404.16033", "2024 arXiv", "是", "选读 + 术语", 3,
     "determining hallucination 术语 → A2 幻觉分类章节直接引用", "感知-决策两阶段 CoT,plug-in 不微调,MathVista +9.2%"),
    (50, "FACT: Teaching MLLMs with Faithful, Concise and Transferable Rationales", "2404.11129", "2024 arXiv", "否", "降级 L3", 2,
     "可执行语义 = faithful 概念", "依赖视觉编程,跟纯文本 A2 不适配"),
    (51, "Enhancing Multimodal Large Language Models with Vision Detection Models (LAR-LAF)", "2401.17981", "2024 arXiv", "是", "降级 L3", 1,
     "LoRA 适配外部知识策略", "VQA 增强非幻觉检测"),
    (52, "OPERA: Alleviating Hallucination in Multi-Modal Large Language Models via Over-Trust Penalty and Retrospection-Allocation", "2311.17911", "CVPR 2024", "是", "选读 - decoding 层对照", 3,
     "列乘积聚合度量(注意力偏差探针)", "over-trust 指 self-attention,不是检索盲信,跟 A2 不撞车"),
    (53, "VIGC: Visual Instruction Generation and Correction", "2308.12714", "AAAI 2024", "是", "背景引用", 2,
     "Iterative Q-Former 迭代写回 + 动态上下文更新→抑制幻觉(66%→10%)", "训练数据生成,跟 Woodpecker 定位不同"),
]

wb = xlsxwriter.Workbook(OUT)
ws = wb.add_worksheet("showlab L1 L2 论文总结")

# Formats
header_fmt = wb.add_format({
    "bold": True, "font_color": "white", "bg_color": "#305496",
    "font_name": "Arial", "font_size": 11,
    "align": "center", "valign": "vcenter", "text_wrap": True,
    "border": 1, "border_color": "#CCCCCC",
})
data_text = wb.add_format({
    "font_name": "Arial", "font_size": 10,
    "valign": "top", "text_wrap": True,
    "border": 1, "border_color": "#CCCCCC",
})
data_center = wb.add_format({
    "font_name": "Arial", "font_size": 10,
    "align": "center", "valign": "vcenter", "text_wrap": True,
    "border": 1, "border_color": "#CCCCCC",
})
l1_text = wb.add_format({
    "font_name": "Arial", "font_size": 10,
    "valign": "top", "text_wrap": True,
    "border": 1, "border_color": "#CCCCCC",
    "bg_color": "#F2F7FC",
})
l1_center = wb.add_format({
    "font_name": "Arial", "font_size": 10,
    "align": "center", "valign": "vcenter", "text_wrap": True,
    "border": 1, "border_color": "#CCCCCC",
    "bg_color": "#F2F7FC",
})

# 威胁度颜色
def threat_fmt(score, is_l1):
    bg = "#F2F7FC" if is_l1 else "#FFFFFF"
    if score <= 2:
        bg = "#E2EFDA"
    elif score <= 4:
        bg = "#FFF2CC"
    elif score <= 6:
        bg = "#FCE4D6"
    else:
        bg = "#F8CBAD"
    return wb.add_format({
        "font_name": "Arial", "font_size": 10, "bold": True,
        "align": "center", "valign": "vcenter",
        "border": 1, "border_color": "#CCCCCC",
        "bg_color": bg,
    })

# Header
headers = ["序号", "论文全称", "arXiv ID", "年份/会议", "代码开源", "对 A2 关系", "威胁度 0-10", "A2 借鉴点", "一句话价值"]
for col_idx, h in enumerate(headers):
    ws.write(0, col_idx, h, header_fmt)

# 列宽
widths = [6, 60, 14, 20, 10, 24, 12, 50, 50]
for col_idx, w in enumerate(widths):
    ws.set_column(col_idx, col_idx, w)

# 数据
for row_idx, row in enumerate(rows, 1):
    is_l1 = row_idx <= 25
    tfmt = threat_fmt(row[6], is_l1)
    text_fmt = l1_text if is_l1 else data_text
    center_fmt = l1_center if is_l1 else data_center
    ws.write(row_idx, 0, row[0], center_fmt)
    ws.write(row_idx, 1, row[1], text_fmt)
    ws.write(row_idx, 2, row[2], center_fmt)
    ws.write(row_idx, 3, row[3], center_fmt)
    ws.write(row_idx, 4, row[4], center_fmt)
    ws.write(row_idx, 5, row[5], text_fmt)
    ws.write(row_idx, 6, row[6], tfmt)
    ws.write(row_idx, 7, row[7], text_fmt)
    ws.write(row_idx, 8, row[8], text_fmt)
    ws.set_row(row_idx, 75)

ws.set_row(0, 32)
ws.freeze_panes(1, 0)
ws.autofilter(0, 0, len(rows), 8)

wb.close()
print(f"Saved: {OUT}")
print(f"Rows: {len(rows)}")
