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
SHEET_NAME = "shikiw和BradyFU仓库"

papers = [
    {
        "序号": 1,
        "论文全称": "Hallucination Detection in Foundation Models for Decision-Making",
        "arxiv": "2403.16527",
        "年份会议": "2024 arXiv",
        "代码开源": "否",
        "来源仓库": "shikiw",
        "威胁度": "1/10",
        "A2借鉴点": "Compliance维度与A2 admissibility判断逻辑吻合，可作定义层理论背书",
        "一句话价值": "四维幻觉定义综述（Compliance/Desirability/Relevancy/Plausibility），纯survey无算法无威胁",
    },
    {
        "序号": 2,
        "论文全称": "CrossCheckGPT: Universal Hallucination Ranking for Multimodal Foundation Models",
        "arxiv": "2405.13684",
        "年份会议": "2024 arXiv",
        "代码开源": "否",
        "来源仓库": "shikiw",
        "威胁度": "3/10",
        "A2借鉴点": "CrossCheck-implicit（直接问外部模型有无错误）可作admissibility轻量实现，避免生成完整evidence的开销",
        "一句话价值": "多系统交叉一致性无参考幻觉排名，仅检测不修复，对SelfCheckGPT的延伸",
    },
    {
        "序号": 3,
        "论文全称": "Hallucination Mitigation Prompts Long-term Video Understanding",
        "arxiv": "2406.11333",
        "年份会议": "2024 CVPR LOVEU Workshop",
        "代码开源": "是（github.com/lntzm/CVPR24Track-LongVideo）",
        "来源仓库": "shikiw",
        "威胁度": "2/10",
        "A2借鉴点": "CLIP引导的post-retrieval帧筛选逻辑类比A2在固定retriever输出后做admissibility二次过滤，'retrieval后再筛'先例",
        "一句话价值": "竞赛报告，CLIP引导选帧+CoT+ICL抑制长视频幻觉，无理论新颖性",
    },
    {
        "序号": 4,
        "论文全称": "Reference-free Hallucination Detection for Large Vision-Language Models",
        "arxiv": "2408.05767",
        "年份会议": "2024 arXiv",
        "代码开源": "否（未确认）",
        "来源仓库": "shikiw",
        "威胁度": "3/10",
        "A2借鉴点": "SUQ激活层分类信号可作admissibility辅助特征，无需外部参考在线判断检索内容可信度",
        "一句话价值": "系统对比三类无参考检测方法，SUQ（激活层分类器）AUC-PR最高94%，纯检测benchmark",
    },
    {
        "序号": 5,
        "论文全称": "Mitigating Hallucinations in LVLMs via Summary-Guided Decoding",
        "arxiv": "2410.13321",
        "年份会议": "2024 arXiv",
        "代码开源": "否（will be available）",
        "来源仓库": "shikiw",
        "威胁度": "2/10",
        "A2借鉴点": "仅对图像相关POS token施加干预的选择性策略，启发A2对entity/number token做细粒度置信度加权",
        "一句话价值": "decoding时把已生成文本压缩为摘要再约束解码，纯解码类与A2无竞争",
    },
    {
        "序号": 6,
        "论文全称": "Temporal Insight Enhancement: Mitigating Temporal Hallucination in Multimodal Large Language Models",
        "arxiv": "2401.09861",
        "年份会议": "2024 arXiv",
        "代码开源": "否",
        "来源仓库": "BradyFU",
        "威胁度": "2/10",
        "A2借鉴点": "检测-检索-改写三段式框架与A2结构同构，可作plug-in框架概念对照",
        "一句话价值": "视频时序幻觉post-hoc修正，CLIP+BLIP2帧检索+GPT-3.5改写，弱基线对比",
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

col_widths = [6, 55, 14, 22, 20, 10, 8, 50, 45]
for col_idx, width in enumerate(col_widths, 1):
    ws.column_dimensions[ws.cell(row=1, column=col_idx).column_letter].width = width

ws.row_dimensions[1].height = 30
for row_idx in range(2, len(papers) + 2):
    ws.row_dimensions[row_idx].height = 60

wb.save(EXCEL_PATH)
print(f"完成：新工作表「{SHEET_NAME}」已写入 {EXCEL_PATH}，共 {len(papers)} 行。")
