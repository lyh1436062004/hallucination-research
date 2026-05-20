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
SHEET_NAME = "NishilBalar仓库_中相关"

# 列：序号 / 论文全称 / arxiv / 年份会议 / 代码开源 / 来源仓库 / 威胁度 / A2借鉴点 / 一句话价值
HEADERS = ["序号", "论文全称", "arxiv", "年份会议", "代码开源", "来源仓库", "威胁度", "A2借鉴点", "一句话价值"]
COL_WIDTHS = [6, 55, 14, 22, 20, 10, 8, 55, 45]

# 32 篇数据
# 前 17 篇来自 §3.7（已有结果，论文全称为简称占位，待后续补充）
# 后 15 篇为本次新读
DATA = [
    # --- §3.7 已知 17 篇 ---
    (1,  "VideoHallucer（全称待补充）",
         "2406.16338", "2024 arXiv", "—", "NishilBalar", "1/10",
         "extrinsic幻觉定义可映射admissibility≠reliability区分框架",
         "benchmark，专论视频幻觉分类"),

    (2,  "EventHallusion（全称待补充）",
         "2409.16597", "2024 arXiv", "—", "NishilBalar", "1/10",
         "language prior易感框架，说明检索偏差根因",
         "benchmark+TCD解码，视频事件幻觉"),

    (3,  "CAST（全称待补充）",
         "2409.11007", "2024 arXiv", "—", "NishilBalar", "1/10",
         "跨模态自一致性作为幻觉代理信号",
         "benchmark，多模态一致性检测"),

    (4,  "LLMs Check Own Results（全称待补充）",
         "2409.12580", "2024 arXiv", "—", "NishilBalar", "1/10",
         "医疗/交通领域自验证，SelfCheckGPT领域化",
         "SelfCheckGPT变体，专领域post-hoc"),

    (5,  "PROVE（全称待补充）",
         "2410.13121", "2024 arXiv", "—", "NishilBalar", "2/10",
         "hscore/tscore双指标映射覆盖率vs真实性，可参考A2二维评分",
         "benchmark，双维度幻觉评分"),

    (6,  "VIDHAL（全称待补充）",
         "2411.16771", "2024 arXiv", "—", "NishilBalar", "1/10",
         "分级幻觉严重度支持阈值式admissibility设计",
         "benchmark，幻觉严重度分级"),

    (7,  "ZINA（全称待补充）",
         "2506.13130", "CVPR 2026", "—", "NishilBalar", "2/10",
         "6类taxonomy(Object/Attr/Num/Text/Rel/Fact)可参考A2 related work分类",
         "detection+post-hoc，CVPR 2026"),

    (8,  "RadFlag（全称待补充）",
         "2411.00299", "2024 arXiv", "—", "NishilBalar", "1/10",
         "Conformal Risk Control校准幻觉标记，统计保障思路",
         "post-hoc检测，放射医疗领域"),

    (9,  "EUQ（全称待补充）",
         "2602.05535", "ICLR 2026", "—", "NishilBalar", "3/10",
         "conflict vs ignorance不确定性分解可辅助admissibility判断",
         "ICLR 2026，不确定性量化"),

    (10, "Uncertainty-Guided Dropout（全称待补充）",
         "2412.06474", "2024 arXiv", "—", "NishilBalar", "2/10",
         "epistemic vs aleatoric不确定性分解框架",
         "decoding，dropout不确定性估计"),

    (11, "FaithSCAN（全称待补充）",
         "2601.00269", "2025 arXiv", "—", "NishilBalar", "2/10",
         "单次前向内部状态融合，无外部参考的可信度估计",
         "post-hoc检测，无外部参考"),

    (12, "LQCD（全称待补充）",
         "2408.11261", "2024 arXiv", "—", "NishilBalar", "2/10",
         "中性化vs引导logit对比，对比解码抑制谄媚",
         "decoding，抑制谄媚(sycophancy)"),

    (13, "Fine-Grained Verifiers（全称待补充）",
         "2410.14148", "ICLR 2025", "—", "NishilBalar", "1/10",
         "token级评分框架，细粒度验证思路",
         "training(PPO)，ICLR 2025"),

    (14, "Socratic Questioning（全称待补充）",
         "2501.02964", "2025 arXiv", "—", "NishilBalar", "2/10",
         "self-ask→self-answer→consolidate三步自问自答",
         "VQA推理，自问自答"),

    (15, "TPO（全称待补充）",
         "2411.17265", "NeurIPS 2025", "—", "NishilBalar", "1/10",
         "topic级自纠正，粗粒度纠错思路",
         "training(DPO)，NeurIPS 2025"),

    (16, "REVERSE（全称待补充）",
         "2504.13169", "NeurIPS 2025", "—", "NishilBalar", "2/10",
         "置信度标记+回顾性重采样，推理后重评估",
         "training+inference，NeurIPS 2025"),

    (17, "VisVM（全称待补充）",
         "2412.03704", "2024 arXiv", "—", "NishilBalar", "2/10",
         "TD学习句级价值模型，inference-time scaling引导",
         "inference-time scaling，价值模型引导"),

    # --- 本次新读 15 篇 ---
    (18, "Have the VLMs Lost Confidence? A Study of Sycophancy in VLMs",
         "2410.11302", "2024 arXiv", "否（承诺释放）", "NishilBalar", "2/10",
         "sycophancy-correction trade-off：过激admissibility过滤可能压制有效证据，A2 limitation节需显式讨论",
         "benchmark，VLM谄媚研究，揭示sycophancy-correction权衡"),

    (19, "TLDR: Token-Level Detective Reward Model for Large Vision Language Models",
         "2410.04734", "ICLR 2025", "否", "NishilBalar", "2/10",
         "扰动合成hard negatives策略→A2训练数据构造「貌似admissible但unreliable」负样本",
         "training+post-hoc，token级奖励模型，ICLR 2025"),

    (20, "SECOND: Selective and Contrastive Decoding (SHE)",
         "2506.08391", "ICML 2025", "是(github.com/AIDASLab/SECOND)", "NishilBalar", "1/10",
         "Attention Dice Coefficient幻觉上界证明框架，若A2需理论上界可参考",
         "decoding，多尺度patch选择+多阶段对比，ICML 2025"),

    (21, "MMGrounded-PostAlign",
         "2506.17901", "2025 arXiv", "否", "NishilBalar", "2/10",
         "Negative Rejection(<REJ> token)机制类比A2拒绝admissible but unreliable检索结果的门控逻辑",
         "training post-hoc，视觉grounding+负拒绝损失，Oxford等"),

    (22, "ReCo: Reminder Composition Mitigates Hallucinations in Vision-Language Models",
         "2506.22636", "2025 arXiv", "是(github.com/SPChytas/ReCo)", "NishilBalar", "3/10",
         "周期性重注入防遗忘类比A2多轮检索持续校验初始任务约束；「轻量plug-in」表述相似，审稿可能要求对比",
         "training轻量plug-in，VSA几何代数绑定视觉token，UW-Madison等"),

    (23, "Controlling Multimodal LLMs via Reward-guided Decoding (MRGD)",
         "2508.11616", "ICCV 2025", "否", "NishilBalar", "2/10",
         "双奖励加权s=w·r_hal+(1-w)·r_rec结构→A2 admissibility/reliability二维评分融合设计参考",
         "decoding，双奖励引导解码减少物体幻觉70%，ICCV 2025"),

    (24, "Self-Consistency as a Free Lunch: Reducing Hallucinations in VLMs via Self-Reflection",
         "2509.23236", "2025 arXiv", "否", "NishilBalar", "2/10",
         "二元yes/no探针比开放生成更可靠→A2 admissibility判断采用二元格式探针的实证依据",
         "training(DPO)，自洽性信号构建偏好数据，MBZUAI+USTC+ByteDance"),

    (25, "ChainMPQ: Interleaved Text-Image Reasoning Chains for Mitigating Relation Hallucinations",
         "2510.06292", "2025 arXiv", "否", "NishilBalar", "2/10",
         "多视角问题分解(subject/object/relation三角度反问)→A2对memory chunk三槽位交叉核查",
         "decoding training-free，交叉链推理抑制关系幻觉，东南大学等"),

    (26, "On Epistemic Uncertainty of Visual Tokens for Object Hallucinations in Large Vision-Language Models",
         "2510.09008", "NeurIPS 2025", "是(github.com/joohoonlee/Epistemic)", "NishilBalar", "2/10",
         "Spearman ρ=0.794高不确定token与幻觉强相关→A2 admissibility score与幻觉率相关性分析支撑motivation",
         "attention masking training-free，对抗扰动定位不确定视觉token，NeurIPS 2025"),

    (27, "TITA: Token-level Inference-Time Alignment for Vision-Language Models",
         "2510.21794", "2025 arXiv", "否", "NishilBalar", "2/10",
         "冻结底模+轻量reward model外挂→为A2 plug-in「不重训LLM通过外挂抑制幻觉」动机背书",
         "decoding，token级logit reweighting，浙大+中山大"),

    (28, "Taming Object Hallucinations with Verified Atomic Confidence Estimation (TACO)",
         "2511.09228", "2025 arXiv", "否", "NishilBalar", "2/10",
         "原子查询分解→A2对检索片段按实体/属性/关系细粒度admissibility打分而非整块判断",
         "post-hoc，原子化分解+自信度聚合，无需外部视觉专家"),

    (29, "Context Embedding Injection (CEI)",
         "2601.05939", "2026 arXiv", "否（计划释放）", "NishilBalar", "2/10",
         "per-token动态置信度自适应注入→A2对低置信检索chunk施加更强admissibility过滤",
         "decoding，Logit Lens分析+隐状态重注入，George Mason"),

    (30, "Unveiling Hallucination in Text, Image, Video, and Audio Foundation Models: A Comprehensive Survey",
         "2405.09589", "2024 arXiv", "否", "NishilBalar", "引用价值3/10",
         "四类幻觉分类法(contextual/semantic/content/factual)可作A2 intro广义幻觉背景铺垫",
         "survey，四模态幻觉综述，IIT Patna等"),

    (31, "A Survey of Multimodal Hallucination Evaluation and Detection",
         "2507.19024", "2025 arXiv", "否", "NishilBalar", "引用价值2/10",
         "明确指出现有评估「对memory/retrieval-augmented场景覆盖不足」→A2 motivation gap旁证引用",
         "survey，faithfulness/factuality双轴评估综述，中科院计算所"),

    (32, "Review of Hallucination Understanding in Large Language and Vision Models",
         "2510.00034", "2025 arXiv", "否", "NishilBalar", "引用价值2/10",
         "MOWI框架(Model/Observer/World/Input)→幻觉成因机制背景铺垫，Inductive Biases子维度可解释检索后仍幻觉",
         "survey，MOWI统一框架分类幻觉机制，内部机制视角"),
]

def make_sheet(wb):
    # 删除已有同名 sheet
    if SHEET_NAME in wb.sheetnames:
        del wb[SHEET_NAME]

    ws = wb.create_sheet(SHEET_NAME)

    # 列宽
    for i, w in enumerate(COL_WIDTHS, 1):
        ws.column_dimensions[get_column_letter(i)].width = w

    # 表头
    header_fill = PatternFill("solid", fgColor="4472C4")
    header_font = Font(bold=True, color="FFFFFF", size=11)
    header_align = Alignment(horizontal="center", vertical="center", wrap_text=True)

    ws.row_dimensions[1].height = 30
    for col, h in enumerate(HEADERS, 1):
        cell = ws.cell(row=1, column=col, value=h)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = header_align

    # 数据行
    data_align_center = Alignment(horizontal="center", vertical="center", wrap_text=True)
    data_align_left   = Alignment(horizontal="left",   vertical="center", wrap_text=True)
    alt_fill = PatternFill("solid", fgColor="EBF3FB")

    for row_idx, row_data in enumerate(DATA, 2):
        ws.row_dimensions[row_idx].height = 65
        fill = alt_fill if (row_idx % 2 == 0) else None

        for col_idx, val in enumerate(row_data, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=str(val))
            # 序号/arxiv/年份会议/来源仓库/威胁度 居中；论文全称/A2借鉴点/一句话价值 左对齐
            if col_idx in (1, 3, 4, 6, 7):
                cell.alignment = data_align_center
            else:
                cell.alignment = data_align_left
            if fill:
                cell.fill = fill

    print(f"Sheet '{SHEET_NAME}' 写入完成，共 {len(DATA)} 行数据。")


def main():
    wb = load_workbook(EXCEL_PATH)
    make_sheet(wb)
    wb.save(EXCEL_PATH)
    print(f"已保存：{EXCEL_PATH}")
    print(f"现有 sheets：{wb.sheetnames}")


if __name__ == "__main__":
    main()
