# -*- coding: utf-8 -*-
import subprocess, sys

try:
    import openpyxl
except ImportError:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "openpyxl", "-q"])
    import openpyxl

from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment

EXCEL_PATH = r"D:\幻觉\notes\学术研究\幻觉\showlab论文总结.xlsx"
SHEET_NAME = "NishilBalar仓库"

papers = [
    {
        "序号": 1,
        "论文全称": "TUBench: Benchmarking LVLMs on Trustworthiness with Unanswerable Questions",
        "arxiv": "2410.04107",
        "年份会议": "2024 arXiv",
        "代码开源": "是（NLPCode/TUBench）",
        "来源仓库": "NishilBalar",
        "威胁度": "2/10",
        "A2借鉴点": "'不可回答'问题构造逻辑（信息遮挡/条件缺失）可类比设计A2 admissibility=False的测试用例；所有LVLM均无法可靠拒答，支持显式admissibility门控的必要性",
        "一句话价值": "2354道不可回答视觉题基准，28个LVLM全部失败，支持post-retrieval显式admissibility判断的动机",
    },
    {
        "序号": 2,
        "论文全称": "VBackChecker: Rich-Context Hallucination Detection via Backward Visual Grounding",
        "arxiv": "2511.12140",
        "年份会议": "2025 arXiv",
        "代码开源": "是（PinxueGuo/VBackChecker）",
        "来源仓库": "NishilBalar",
        "威胁度": "4/10",
        "A2借鉴点": "反向grounding核验逻辑（将生成内容回溯到原始输入）与A2 admissibility判断同构；[SEG]/[REJ]二分判断可作plug-in检测层参考",
        "一句话价值": "reference-free反向视觉grounding幻觉检测，输出分割掩码或拒绝解释，富上下文场景SOTA",
    },
    {
        "序号": 3,
        "论文全称": "Toward Robust Hyper-Detailed Image Captioning: A Multiagent Approach (CapMAS)",
        "arxiv": "2412.15484",
        "年份会议": "2024 arXiv",
        "代码开源": "是（adobe-research/CapMAS）",
        "来源仓库": "NishilBalar",
        "威胁度": "3/10",
        "A2借鉴点": "原子命题分解+逐命题幻觉评分可移植到A2 admissibility判断，作记忆chunk的reliability过滤层",
        "一句话价值": "三阶段多agent流水线（分解-核查-修正）专治长字幕幻觉，Adobe Research，代码开源",
    },
    {
        "序号": 4,
        "论文全称": "RE-ALIGN: Retrieval-Augmented Direct Preference Optimization for LVLMs",
        "arxiv": "2502.13146",
        "年份会议": "2025 arXiv",
        "代码开源": "是（taco-group/Re-Align）",
        "来源仓库": "NishilBalar",
        "威胁度": "2/10",
        "A2借鉴点": "多条chunk间一致性作为admissibility辅助信号；可用于对比说明A2是推理时plug-in而非训练时内化",
        "一句话价值": "用CLIP检索近邻图像构造视觉偏好对做rDPO，推理时无检索，与A2正交（训练vs推理）",
    },
    {
        "序号": 5,
        "论文全称": "Hydra: Agentic Reasoning for Adversarial Robustness and Hallucination Mitigation",
        "arxiv": "2504.14395",
        "年份会议": "2025 arXiv",
        "代码开源": "否",
        "来源仓库": "NishilBalar",
        "威胁度": "3/10",
        "A2借鉴点": "shared memory缓存critique轨迹设计可参考A2的escalate动作；admissibility失败时触发补充检索而非直接拒绝",
        "一句话价值": "多模型迭代Action-Critique Loop，无需训练对抗攻击+幻觉两手抓，但推理成本高",
    },
    {
        "序号": 6,
        "论文全称": "RVCD: Retrieval Visual Contrastive Decoding to Mitigate Object Hallucinations in LVLMs",
        "arxiv": "2505.20569",
        "年份会议": "ACL 2025 Findings",
        "代码开源": "是（JiHoonLee9898/RVCD）",
        "来源仓库": "NishilBalar",
        "威胁度": "3/10",
        "A2借鉴点": "正/负双锚logit对比的无训练plug-in框架可参考A2 admissibility判断层；'post-retrieval logit adjustment without retraining'是A2无参数特性的解码层先例",
        "一句话价值": "400张AI生成参考图做正负锚点logit对比，CHAIRS降幅49%，比HALC快4×，ACL 2025",
    },
    {
        "序号": 7,
        "论文全称": "MDSAM: Memory-Driven Sparse Attention Matrix for Hallucination Mitigation in LVLMs",
        "arxiv": "2506.17664",
        "年份会议": "2025 arXiv",
        "代码开源": "否",
        "来源仓库": "NishilBalar",
        "威胁度": "3/10",
        "A2借鉴点": "跨层指数衰减加权的时序机制可迁移到A2对历史检索结果的置信度建模（名字有Memory但非记忆模块）",
        "一句话价值": "跨层累积稀疏注意力矩阵+指数衰减加权，training-free，与VCD/OPERA正交",
    },
    {
        "序号": 8,
        "论文全称": "Induce-Detect-Suppress: Why LVLMs Hallucinate in Longer Responses (HalTrapper)",
        "arxiv": "2510.20229",
        "年份会议": "ICCV 2025",
        "代码开源": "是（SooLab/HalTrapper）",
        "来源仓库": "NishilBalar",
        "威胁度": "3/10",
        "A2借鉴点": "inadmissible记忆可编码为contrastive prefix让LLM主动回避而非直接截断；注意力相似度可作记忆项可信度辅助信号",
        "一句话价值": "主动诱导幻觉→注意力相似度检测→CCD对比解码，ICCV 2025，专治长响应对象幻觉",
    },
    {
        "序号": 9,
        "论文全称": "InEx: Hallucination Mitigation via Introspection and Multi-Agent Collaboration",
        "arxiv": "2512.02981",
        "年份会议": "2024.12 arXiv",
        "代码开源": "否",
        "来源仓库": "NishilBalar",
        "威胁度": "4/10",
        "A2借鉴点": "TVER（Text-to-Visual Entropy Ratio）熵维度可参考设计A2的reliability得分特征；Internal路径的视觉token检索加权与A2 admissibility过滤可并联",
        "一句话价值": "TVER熵比检测不确定性触发内省解码+多agent交叉验证，training-free双路径框架",
    },
    {
        "序号": 10,
        "论文全称": "Countering the Over-Reliance Trap: Mitigating Object Hallucination via a Self-Validation Framework",
        "arxiv": "2601.22451",
        "年份会议": "2025 arXiv",
        "代码开源": "是（Liushiyu-0709/SelfVal）",
        "来源仓库": "NishilBalar",
        "威胁度": "3/10",
        "A2借鉴点": "LPFV去语言先验采样（验证时屏蔽历史context，仅凭检索片段打分）可类比A2在post-retrieval验证时剥离context-bias以分离admissibility与reliability",
        "一句话价值": "training-free两阶段自验证，LPFV给候选caption打置信分再Best-of-N聚合，AUROC 0.85",
    },
    {
        "序号": 11,
        "论文全称": "ResDec: History-Aware Residual Guidance for Hallucination Mitigation",
        "arxiv": "2602.01047",
        "年份会议": "2026 arXiv",
        "代码开源": "否",
        "来源仓库": "NishilBalar",
        "威胁度": "3/10",
        "A2借鉴点": "历史logit JSD稳定相作为内部置信度信号，可辅助判断检索内容是否被模型真正'采纳'；与A2在admissibility vs reliability解耦上互补",
        "一句话价值": "用历史logit JSD U形模式作残差引导，inference-time干预，开销仅+0.02×，超越VCD/OPERA",
    },
]

HEADERS = ["序号", "论文全称", "arxiv", "年份会议", "代码开源", "来源仓库", "威胁度", "A2借鉴点", "一句话价值"]

wb = load_workbook(EXCEL_PATH)

if SHEET_NAME in wb.sheetnames:
    del wb[SHEET_NAME]

ws = wb.create_sheet(title=SHEET_NAME)

header_fill = PatternFill("solid", fgColor="4472C4")
header_font = Font(bold=True, color="FFFFFF")

for col_idx, header in enumerate(HEADERS, 1):
    cell = ws.cell(row=1, column=col_idx, value=header)
    cell.font = header_font
    cell.fill = header_fill
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

for row_idx, paper in enumerate(papers, 2):
    for col_idx, key in enumerate(HEADERS, 1):
        cell = ws.cell(row=row_idx, column=col_idx, value=paper[key])
        cell.alignment = Alignment(vertical="top", wrap_text=True)

col_widths = [6, 55, 14, 22, 20, 10, 8, 55, 45]
for col_idx, width in enumerate(col_widths, 1):
    ws.column_dimensions[ws.cell(row=1, column=col_idx).column_letter].width = width

ws.row_dimensions[1].height = 30
for row_idx in range(2, len(papers) + 2):
    ws.row_dimensions[row_idx].height = 65

wb.save(EXCEL_PATH)
print(f"完成：新工作表「{SHEET_NAME}」已写入 {EXCEL_PATH}，共 {len(papers)} 行。")
