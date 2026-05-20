import sys
import subprocess

try:
    import openpyxl
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "openpyxl", "-q"])
    import openpyxl

from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

EXCEL_PATH = r"D:\幻觉\notes\学术研究\幻觉\GitHub论文总结.xlsx"
SHEET_NAME = "EdinburghNLP"

# 列结构（与其他sheet一致，将"威胁度"改为"类型"）
# 序号 / 论文全称 / arxiv / 年份会议 / 代码开源 / 来源仓库 / 类型 / A2借鉴点 / 一句话价值
col_widths = [6, 55, 18, 22, 10, 14, 10, 55, 45]
headers = ["序号", "论文全称", "arxiv", "年份/会议", "代码开源", "来源仓库", "类型", "A2借鉴点", "一句话价值"]

# 数据：(类型, 论文全称, arxiv, 年份会议, 代码开源, 来源仓库, A2借鉴点, 一句话价值)
papers = [
    # ===== 方法类 =====
    ("方法", "Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection",
     "2310.11511", "2023/ICLR 2024", "是", "EdinburghNLP",
     "A2五动作机制最直接先例：critique token等价于accept/downweight/abstain决策，通过特殊反思token判断检索是否必要及结果是否可信",
     "自反思RAG，通过特殊token动态决定是否检索、是否采纳检索结果，在生成质量和事实性上超越GPT-4"),

    ("方法", "FLARE: Active Retrieval Augmented Generation",
     "2305.06983", "2023/EMNLP", "是", "EdinburghNLP",
     "主动按需检索逻辑对应A2的escalate/abstain触发：当模型对下一句不确定时主动触发检索，而非每次都检索",
     "主动检索增强生成，按不确定性动态决定何时检索，避免无效检索，在多种知识密集任务上优于静态RAG"),

    ("方法", "Trusting Your Evidence: Hallucinate Less with Context-aware Decoding",
     "2305.14739", "2023/NAACL 2024", "是", "EdinburghNLP",
     "直接处理post-retrieval admissibility核心问题：给定上下文后放大模型对已有证据的信任，downweight参数记忆对admissibility≠reliability的实证",
     "上下文感知解码，通过放大条件概率与无条件概率之差让模型优先信任已提供证据，减少对参数记忆的幻觉依赖"),

    ("方法", "When Not to Trust Language Models: Investigating Effectiveness of Parametric and Non-Parametric Memories",
     "2212.10511", "2023/ACL", "是", "EdinburghNLP",
     "理论基础：PopQA实验量化何时应信任检索记忆vs参数记忆，直接支撑A2 accept/quarantine判断中的知识源选择逻辑",
     "系统探究参数记忆与检索记忆的分工，发现长尾实体知识参数记忆不可靠，检索增强可显著提升事实准确性"),

    ("方法", "SelfCheckGPT: Zero-Resource Black-Box Hallucination Detection for Generative LLMs",
     "2303.08896", "2023/EMNLP", "是", "EdinburghNLP",
     "多次采样一致性评估幻觉，可集成到A2的quarantine步骤，在固定store+retriever下无需外部标注即可评估检索结果可靠性",
     "零资源黑盒幻觉检测，通过多次随机采样检验输出一致性来识别幻觉，无需外部知识库或标注数据"),

    ("方法", "INSIDE: LLMs' Internal States Retain the Power of Hallucination Detection",
     "见仓库README", "2024/ICLR", "是", "EdinburghNLP",
     "EigenScore利用内部隐藏状态检测幻觉，为A2提供无需额外推理的轻量post-retrieval可靠性信号，与NLI互补",
     "利用LLM隐层表示的主成分方差（EigenScore）检测幻觉，无需外部调用，速度快且与语义熵等方法高度互补"),

    ("方法", "The Internal State of an LLM Knows When It's Lying",
     "见仓库README", "2023/EMNLP Findings", "是", "EdinburghNLP",
     "内部状态probe识别错误，可为A2 downweight/quarantine提供实时probe-based信号，实现轻量在线可靠性判断",
     "训练线性probe从LLM内部激活中识别陈述真假，发现内部状态包含比输出概率更可靠的真实性信号"),

    ("方法", "Kernel Language Entropy: Fine-grained Uncertainty Quantification for LLMs from Semantic Similarities",
     "见仓库README", "2024/NeurIPS", "是", "EdinburghNLP",
     "细粒度语义不确定性量化，比token-level熵更鲁棒地捕捉语义层不确定性，可直接作为A2置信度评估模块",
     "用核函数在语义相似度空间计算不确定性，克服token-level熵对语义等价表达的低估，在幻觉检测上超越语义熵"),

    ("方法", "Semantic Density: Uncertainty Quantification for LLMs through Confidence Measurement in Semantic Space",
     "见仓库README", "2024", "是", "EdinburghNLP",
     "语义空间置信度度量，可为A2 accept/downweight提供连续置信度分数，适合作为admissibility评分的基础信号",
     "在语义嵌入空间中通过聚类密度测量LLM输出置信度，无需多次采样即可估计不确定性"),

    ("方法", "DeCoRe: Decoding by Contrasting Retrieval Heads to Mitigate Hallucinations",
     "见仓库README", "2024", "是", "EdinburghNLP",
     "对比检索注意力头识别哪些头负责接受/拒绝检索内容，可为A2固定retriever输出的post-hoc处理提供注意力层信号",
     "识别LLM中专门负责检索知识利用的注意力头，通过对比这些头减少幻觉，无需额外训练"),

    ("方法", "DoLa: Decoding by Contrasting Layers to Improve Factuality in LLMs",
     "2309.03883", "2024/ICLR", "是", "EdinburghNLP",
     "层对比解码提升事实性同时给出层级置信度信号，可用于A2 downweight步骤的轻量置信度估计",
     "对比浅层与深层的logit分布差异来解码，使模型优先输出深层事实性知识，减少语言先验导致的幻觉"),

    ("方法", "Inference-Time Intervention: Eliciting Truthful Answers from a Language Model",
     "2306.03341", "2023/NeurIPS", "是", "EdinburghNLP",
     "推理时操控特定注意力头提升真实性，为A2提供不改变模型权重的轻量post-retrieval干预手段",
     "识别并干预与真实性相关的注意力头方向，推理时施加少量激活偏移，显著提升TruthfulQA准确率"),

    ("方法", "Mitigating Hallucinations in LLMs: A Multi-Stage Framework Using RAG and Introspection",
     "见仓库README", "2024", "未知", "EdinburghNLP",
     "架构上与A2最接近：固定store+retriever+多阶段post-hoc动作序列，可作为A2整体设计的直接参考框架",
     "多阶段RAG+内省框架，先检索再内省核验再修订，系统性减少LLM幻觉，提出可插拔的后处理流水线"),

    ("方法", "Check Your Facts and Try Again: Improving LLMs with External Knowledge and Automated Feedback",
     "见仓库README", "2023", "是", "EdinburghNLP",
     "外部知识+自动反馈迭代验证，对应A2的escalate动作实现路径：无法接受时升级到外部验证后重试",
     "用外部知识库自动核查LLM输出并反馈给模型重新生成，迭代提升事实准确性"),

    ("方法", "RARR: Researching and Revising What Language Models Say, Using Language Models",
     "2210.08726", "2023/ACL", "是", "EdinburghNLP",
     "自动化post-hoc幻觉修订框架，为A2的quarantine+escalate动作提供具体的检索→核查→修订实现路径",
     "用LLM自动研究并修订LLM输出中的幻觉，通过搜索引擎检索证据后归因式编辑，无需任务特定训练"),

    ("方法", "Steering Knowledge Selection Behaviours in LLMs via SAE-Based Representation Engineering",
     "见仓库README", "2024", "是", "EdinburghNLP",
     "用SAE引导LLM的知识源选择，可解释A2 accept/downweight决策中模型为何倾向某知识源",
     "用稀疏自编码器分解LLM表示并引导知识选择偏好（倾向内部vs外部知识），无需微调实现知识源控制"),

    ("方法", "FactCheckmate: Preemptively Detecting and Mitigating Hallucinations in LMs",
     "见仓库README", "2024", "是", "EdinburghNLP",
     "先发制人式幻觉检测，对应A2在检索内容进入生成前的admissibility预判逻辑，可减少quarantine误判",
     "在生成过程中实时预测当前token是否即将产生幻觉并提前干预，减少事后修复的代价"),

    ("方法", "Cognometry v0: 8-Benchmark Cross-Validated Hallucination Detection in Production LLMs",
     "zenodo:19703527", "2025", "是", "EdinburghNLP",
     "9信号pooled LR(文本风险+实体验证+知识落地+NLI矛盾等)幻觉检测器AUC 0.998，可直接用作A2 admissibility评分函数起点；8基准交叉验证的failure modes也是A2设计需规避的边界情况",
     "将9类文本信号合并为逻辑回归幻觉检测器，在8个公开基准交叉验证AUC最高0.998，是repo作者自制的核心成果"),

    ("方法", "A Probabilistic Framework for LLM Hallucination Detection via Belief Tree Propagation (BTProp)",
     "ACL:2025.naacl-long.158", "2025/NAACL", "未知", "EdinburghNLP",
     "递归展开目标陈述为相关主张树+隐马尔可夫树推断，为A2 quarantine/escalate步骤提供基于多跳置信树的可靠性评估",
     "将幻觉检测建模为置信树上的概率推断，递归分解主张并传播置信度，比点级检测更鲁棒"),

    ("方法", "ICRProbe: Tracking Hidden State Dynamics for Reliable Hallucination Detection in LLMs",
     "ACL:2025", "2025/ACL", "未知", "EdinburghNLP",
     "ICR Score聚合残差流信息贡献，轻量无参考幻觉检测，适合A2在固定retriever约束下的实时downweight场景",
     "逐层追踪隐藏状态动态，通过残差流信息贡献分数(ICR Score)无参考地检测幻觉，速度快且不依赖外部知识"),

    # ===== 数据集类 =====
    ("数据集", "HaluEval: A Large-Scale Hallucination Evaluation Benchmark",
     "2305.11747", "2023/EMNLP", "是", "EdinburghNLP",
     "包含QA/对话/摘要三类幻觉样本，覆盖A2需要测试的检索后场景，HaluEval-QA是多个幻觉检测方法的核心测试集",
     "大规模幻觉评测基准，含35K QA/摘要/对话幻觉样本，区分事实幻觉和对话幻觉，广泛用于幻觉检测系统评估"),

    ("数据集", "RAGTruth: A Hallucination Corpus for Developing Trustworthy Retrieval-Augmented Language Models",
     "见仓库README", "2024/ACL", "是", "EdinburghNLP",
     "唯一word-level标注的RAG场景幻觉语料，含与检索文档冲突类型标注，可直接验证A2的admissibility≠reliability区分，是A2最重要的评测数据集",
     "专为RAG场景构建的幻觉标注语料库，word-level标注幻觉类型（冲突/捏造/遗漏），覆盖QA/摘要/数据转文本三类任务"),

    ("数据集", "TruthfulQA: Measuring How Models Mimic Human Falsehoods",
     "2109.07958", "2022/ACL", "是", "EdinburghNLP",
     "经典真实性基准，817个高置信度错误问题，可用作A2 abstain动作的负样本来源和校准测试集",
     "包含817个人类易犯错误的问题，测试模型是否复制常见迷思，即使RLHF模型仍有显著幻觉"),

    ("数据集", "FaithDial: A Faithful Benchmark for Information-Seeking Dialogue",
     "见仓库README", "2022/TACL", "是", "EdinburghNLP",
     "信息检索对话忠实性数据含hallucination span标注，适合评测A2在对话记忆检索场景中的admissibility判断效果",
     "知识接地对话的忠实性基准，通过众包标注修订不忠实回复，提供幻觉span级别标注，用于对话忠实性评估"),

    ("数据集", "MultiHal: Multilingual Dataset for Knowledge-Graph Grounded Evaluation of LLM Hallucinations",
     "2505.14101", "2025", "是", "EdinburghNLP",
     "多语言知识图谱接地幻觉评测，扩展A2到非英语场景，基于SimpleQA/HaluEval/TruthfulQA多基准融合",
     "覆盖多语言的KG接地幻觉数据集，利用Wikidata三元组验证LLM输出的事实性，填补非英语幻觉评测空白"),

    ("数据集", "RECALL: A Benchmark for LLMs Robustness against External Counterfactual Knowledge",
     "见仓库README", "2023", "是", "EdinburghNLP",
     "专门测试LLM面对反事实检索证据时的行为，直接模拟A2中admissibility通过但reliability低的核心场景",
     "测试LLM在提供错误外部知识时能否正确拒绝或纠正，揭示模型对反事实检索内容的过度信任问题"),

    ("数据集", "ClashEval: Quantifying the Tug-of-War Between an LLM's Internal Prior and External Evidence",
     "见仓库README", "2024", "是", "EdinburghNLP",
     "量化内部先验与外部检索证据冲突强度，为A2核心假设admissibility≠reliability提供可量化的实验支撑",
     "构建内部先验与外部证据冲突程度不同的测试集，量化LLM在两者冲突时的偏向，提供冲突强度与行为的函数关系"),

    ("数据集", "When Models Lie, We Learn: Multilingual Span-Level Hallucination Detection with PsiloQA",
     "见仓库README", "2025", "是", "EdinburghNLP",
     "多语言span级幻觉标注，为A2提供fine-grained幻觉位置监督信号，支持对quarantine动作的精细化训练",
     "多语言span级幻觉标注数据集PsiloQA，覆盖多种语言和任务类型，可用于训练细粒度幻觉检测模型"),

    ("数据集", "FAVA: Language Model Output Calibration with Semantic Augmentations",
     "见仓库README", "2024/ACL", "是", "EdinburghNLP",
     "细粒度幻觉类型标注(实体/关系/日期/数字等六类)，适合训练A2的downweight/quarantine分类器",
     "提供六类幻觉类型的细粒度标注数据集及检测/编辑模型，覆盖实体替换/关系错误/日期数字等幻觉子类"),

    ("数据集", "ExpertQA: Expert-Curated Questions and Attributed Answers",
     "2309.07852", "2023/NeurIPS", "是", "EdinburghNLP",
     "专家级带归因答案数据集，测试A2在高要求领域(医学/法律/科学)的escalate动作准确性和归因能力",
     "由领域专家策划的问题与带引用来源的答案，覆盖医学/法律/科学等领域，评测LLM归因生成的可信度"),

    # ===== Benchmark类 =====
    ("Benchmark", "HalluLens: LLM Hallucination Benchmark",
     "ACL:2025", "2025/ACL", "是", "EdinburghNLP",
     "区分外在幻觉(与上下文冲突→quarantine)和内在幻觉(自相矛盾→abstain)，为A2两类动作提供分别的评测集",
     "区分外在幻觉(与提供信息冲突)和内在幻觉(模型自身矛盾)的LLM幻觉基准，评测多种检测方法的分类能力"),

    ("Benchmark", "RAGAS: Automated Evaluation of Retrieval Augmented Generation",
     "见仓库README", "2023", "是", "EdinburghNLP",
     "专门评估RAG系统的框架，测量faithfulness/answer relevancy/context precision/recall，可直接作为A2在RAG场景的外部评估工具",
     "RAG系统自动化评估框架，无需人工标注即可测量检索质量和生成忠实性，广泛用于RAG系统的开发迭代"),

    ("Benchmark", "ARES: An Automated Evaluation Framework for Retrieval-Augmented Generation Systems",
     "见仓库README", "2023", "是", "EdinburghNLP",
     "基于LLM裁判的RAG评估，含context relevance和answer faithfulness维度，直接测量A2动作链的输出质量",
     "用LLM作为裁判自动评估RAG系统，通过合成训练数据训练轻量分类器，评测检索相关性和答案忠实性"),

    ("Benchmark", "FActScore: Fine-grained Atomic Evaluation of Factual Precision in Long Form Text Generation",
     "2305.14251", "2023/EMNLP", "是", "EdinburghNLP",
     "将长文本分解为原子事实逐一核查，为A2的accept/downweight提供比句子级更细的评估粒度",
     "将长文本分解为原子事实并用知识库逐一验证，提供事实精度的细粒度度量，比整句评估更敏感"),

    ("Benchmark", "Understanding Factuality in Abstractive Summarization with FRANK: A Benchmark for Factuality Metrics",
     "见仓库README", "2022/NAACL", "是", "EdinburghNLP",
     "比较多种factuality metric在摘要场景的表现，帮助A2选择最合适的admissibility评分函数及信号组合",
     "对NLI/QA/n-gram等多种事实性度量在摘要任务上进行系统比较，揭示不同指标的优劣和适用场景"),

    ("Benchmark", "TRUE: Re-Evaluating Factual Consistency Evaluation",
     "见仓库README", "2022/NAACL", "是", "EdinburghNLP",
     "统一评估NLI/QA/n-gram等多种一致性度量，为A2的信号选择(NLI vs 其他)提供量化对比依据",
     "在多个数据集上统一评估各种事实一致性度量方法，发现NLI-based方法通常优于n-gram方法"),

    ("Benchmark", "FactCHD: Benchmarking Fact-Conflicting Hallucination Detection",
     "见仓库README", "2024", "是", "EdinburghNLP",
     "专注事实冲突幻觉检测，可直接评估A2 quarantine动作在检索文档与已有知识冲突场景下的精度",
     "专为事实冲突幻觉检测设计的基准，包含多类型冲突场景和多难度级别，评测模型的细粒度冲突识别能力"),

    ("Benchmark", "MedHallu: A Comprehensive Benchmark for Detecting Medical Hallucinations in LLMs",
     "见仓库README", "2024", "是", "EdinburghNLP",
     "医学领域专项幻觉基准，测试A2在高风险垂直领域中escalate动作的准确性和召回率",
     "医学领域LLM幻觉检测综合基准，覆盖诊断/治疗/药物等医学子领域，评测模型在高风险场景的可靠性"),

    ("Benchmark", "HallusionBench: An Advanced Diagnostic Suite for Entangled Language Hallucination and Visual Illusion in LVLMs",
     "见仓库README", "2024/CVPR", "是", "EdinburghNLP",
     "多模态幻觉诊断，覆盖语言幻觉与视觉幻象纠缠场景，若A2扩展至多模态agent可作为评测基准",
     "高级多模态幻觉诊断套件，专门测试语言幻觉与视觉幻象的纠缠效应，揭示LVLM在视觉推理中的系统性缺陷"),

    ("Benchmark", "GraphEval: A Knowledge-Graph Based LLM Hallucination Evaluation Framework",
     "见仓库README", "2024", "是", "EdinburghNLP",
     "基于知识图谱的LLM幻觉评估，可为A2提供结构化知识一致性验证的评测框架，支持三元组级别的事实核查",
     "利用知识图谱三元组作为事实核查来源，为LLM幻觉提供结构化评估框架，比自由文本比较更精确"),
]

def make_border():
    thin = Side(style='thin', color='CCCCCC')
    return Border(left=thin, right=thin, top=thin, bottom=thin)

def add_sheet(wb):
    if SHEET_NAME in wb.sheetnames:
        del wb[SHEET_NAME]
    ws = wb.create_sheet(SHEET_NAME)

    # 列宽
    for i, w in enumerate(col_widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w

    # 表头
    header_fill = PatternFill("solid", fgColor="2F5496")
    header_font = Font(bold=True, color="FFFFFF", size=11)
    for col, h in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = make_border()
    ws.row_dimensions[1].height = 30

    # 类型颜色
    type_colors = {
        "方法":     "DDEEFF",
        "数据集":   "E2EFDA",
        "Benchmark": "FFF2CC",
    }

    for row_idx, p in enumerate(papers, 2):
        ptype, title, arxiv, year, code, repo, a2, value = p
        values = [row_idx - 1, title, arxiv, year, code, repo, ptype, a2, value]
        fill_color = type_colors.get(ptype, "FFFFFF")
        row_fill = PatternFill("solid", fgColor=fill_color)

        for col, v in enumerate(values, 1):
            cell = ws.cell(row=row_idx, column=col, value=v)
            cell.fill = row_fill
            cell.border = make_border()
            if col == 1:
                cell.alignment = Alignment(horizontal="center", vertical="center")
            else:
                cell.alignment = Alignment(vertical="top", wrap_text=True)
        ws.row_dimensions[row_idx].height = 65

    print(f"✅ Sheet '{SHEET_NAME}' 写入完成，共 {len(papers)} 行")
    print(f"   方法类: {sum(1 for p in papers if p[0]=='方法')} 篇")
    print(f"   数据集类: {sum(1 for p in papers if p[0]=='数据集')} 篇")
    print(f"   Benchmark类: {sum(1 for p in papers if p[0]=='Benchmark')} 篇")

wb = load_workbook(EXCEL_PATH)
add_sheet(wb)
wb.save(EXCEL_PATH)
print(f"💾 已保存到 {EXCEL_PATH}")
