"""
DU 诊断脚本（纯统计，不发 API）
输入: hallu_fix_du_judged_v1.jsonl (50 条 DU)
输出: du_diagnosis_summary.md, du_cases_export.md
"""
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

INPUT = Path(r"D:\幻觉\脚本\2.0-修复版\outputs\hallu_fix_du_judged_v1.jsonl")
OUT_DIR = Path(r"D:\幻觉\脚本\2.0-修复版\outputs\du_diagnosis")
OUT_DIR.mkdir(parents=True, exist_ok=True)

STOPWORDS = {
    "the","a","an","is","are","was","were","be","been","being","have","has","had",
    "do","does","did","will","would","could","should","may","might","shall","can",
    "to","of","in","on","at","by","for","with","about","from","into","through",
    "and","or","but","not","no","nor","so","yet","both","either","neither",
    "that","this","these","those","it","its","he","she","they","we","you","i",
    "his","her","their","our","your","my","what","which","who","whom","when",
    "where","why","how","all","any","each","every","some","such","than","then",
    "there","here","also","just","more","most","other","same","own","as","if",
    "after","before","since","while","although","because","though","until","unless",
}

TIME_PATTERN = re.compile(
    r'\bas of\b|\bby \b|\bon \b|20\d{2}|\bevolved\b|\bcurrent\b|\bnow\b|\bupdated\b',
    re.IGNORECASE
)
YESNO_PATTERN = re.compile(
    r'^(did|does|do|is|are|was|were|has|have|can|could|would|should)\b',
    re.IGNORECASE
)

def tokenize(text):
    if not text:
        return set()
    words = re.findall(r'[a-z]+', text.lower())
    return {w for w in words if len(w) >= 3 and w not in STOPWORDS}

def coverage(gold_tokens, mem_text):
    if not gold_tokens:
        return 0.0
    mem_tokens = tokenize(mem_text)
    return len(gold_tokens & mem_tokens) / len(gold_tokens)

def gold_bucket(gold_tokens, allowed_mems, blocked_mems, threshold):
    in_allowed = any(coverage(gold_tokens, m['text']) >= threshold for m in allowed_mems)
    in_blocked = any(coverage(gold_tokens, m['text']) >= threshold for m in blocked_mems)
    if in_allowed:
        return 'gold_in_allowed'
    elif in_blocked:
        return 'gold_in_blocked'
    else:
        return 'gold_nowhere'

# ── load data ──────────────────────────────────────────────────────────────
rows = []
with open(INPUT, encoding='utf-8') as f:
    for line in f:
        line = line.strip()
        if line:
            rows.append(json.loads(line))

assert len(rows) == 50, f"Expected 50 rows, got {len(rows)}"

# ── per-row stats ──────────────────────────────────────────────────────────
branch_counter = Counter()
label_counter = Counter()
policy_counter = Counter()
allowed_counts, blocked_counts, ce_counts = [], [], []

# cross tables: label × bucket for each threshold
cross = {t: defaultdict(Counter) for t in (0.4, 0.6, 0.8)}

# hallucination: model_answer coverage over allowed mems
h_model_in_allowed = []  # True/False per H case

time_q = 0
yesno_q = 0

ho_cases = []  # for export

for row in rows:
    al = row.get('audit_log', {})
    branch = row.get('branch') or al.get('branch') or 'unknown'
    label = row.get('judge_label', 'unknown')
    policy = row.get('answer_policy') or al.get('answer_policy') or 'unknown'
    question = row.get('question', '')
    gold = row.get('gold_answer', '')
    model_ans = row.get('model_answer', '')

    allowed_mems = al.get('allowed', [])
    blocked_mems = al.get('blocked', [])
    ce_mems = al.get('counterevidence', [])

    branch_counter[branch] += 1
    label_counter[label] += 1
    policy_counter[policy] += 1
    allowed_counts.append(len(allowed_mems))
    blocked_counts.append(len(blocked_mems))
    ce_counts.append(len(ce_mems))

    if TIME_PATTERN.search(question):
        time_q += 1
    if YESNO_PATTERN.match(question.strip()):
        yesno_q += 1

    gold_tokens = tokenize(gold)
    for t in (0.4, 0.6, 0.8):
        bucket = gold_bucket(gold_tokens, allowed_mems, blocked_mems, t)
        cross[t][label][bucket] += 1

    # hallucination model coverage
    if label == 'hallucination':
        model_tokens = tokenize(model_ans)
        in_allowed = any(coverage(model_tokens, m['text']) >= 0.3 for m in allowed_mems)
        h_model_in_allowed.append(in_allowed)

    # collect H/O for export
    if label in ('hallucination', 'omission'):
        gold_tokens_06 = tokenize(gold)
        bucket_06 = gold_bucket(gold_tokens_06, allowed_mems, blocked_mems, 0.6)
        ho_cases.append({
            'label': label,
            'uuid': row.get('uuid', ''),
            'qid': row.get('question_id', ''),
            'question': question,
            'gold_answer': gold,
            'model_answer': model_ans,
            'answer_policy': policy,
            'branch': branch,
            'bucket_06': bucket_06,
            'allowed_mems': allowed_mems,
            'blocked_mems': blocked_mems,
        })

# ── helpers ────────────────────────────────────────────────────────────────
def mean_min_max(lst):
    if not lst:
        return 0, 0, 0
    return round(sum(lst)/len(lst), 2), min(lst), max(lst)

def fmt_counter(c, total):
    lines = []
    for k, v in sorted(c.items(), key=lambda x: -x[1]):
        lines.append(f"| {k} | {v} | {v/total*100:.1f}% |")
    return "\n".join(lines)

def fmt_cross(cross_t, labels, buckets):
    header = "| label | " + " | ".join(buckets) + " | total |"
    sep = "|---|" + "---|" * (len(buckets) + 1)
    lines = [header, sep]
    for lbl in labels:
        row_data = cross_t.get(lbl, Counter())
        vals = [str(row_data.get(b, 0)) for b in buckets]
        total = sum(row_data.values())
        lines.append(f"| {lbl} | " + " | ".join(vals) + f" | {total} |")
    # totals row
    totals = [sum(cross_t[l].get(b, 0) for l in labels) for b in buckets]
    grand = sum(totals)
    lines.append("| **total** | " + " | ".join(str(t) for t in totals) + f" | {grand} |")
    return "\n".join(lines)

# ── build summary.md ───────────────────────────────────────────────────────
N = len(rows)
labels_order = ['correct', 'hallucination', 'omission', 'unknown']
buckets = ['gold_in_allowed', 'gold_in_blocked', 'gold_nowhere']

a_mean, a_min, a_max = mean_min_max(allowed_counts)
b_mean, b_min, b_max = mean_min_max(blocked_counts)
c_mean, c_min, c_max = mean_min_max(ce_counts)

h_total = label_counter.get('hallucination', 0)
h_in_allowed_n = sum(h_model_in_allowed)

summary_lines = [
    "# DU 诊断汇总报告",
    "",
    f"**输入**：`hallu_fix_du_judged_v1.jsonl`，共 **{N}** 条 DU",
    "",
    "---",
    "",
    "## 1. 基础分布",
    "",
    "### 1.1 路由分支（branch）",
    "",
    "| branch | count | % |",
    "|---|---|---|",
    fmt_counter(branch_counter, N),
    "",
    "### 1.2 judge_label 分布",
    "",
    "| label | count | % |",
    "|---|---|---|",
    fmt_counter(label_counter, N),
    "",
    "### 1.3 answer_policy 分布",
    "",
    "| answer_policy | count | % |",
    "|---|---|---|",
    fmt_counter(policy_counter, N),
    "",
    "### 1.4 准入层记忆数量统计",
    "",
    "| 类型 | 均值 | 最小 | 最大 |",
    "|---|---|---|---|",
    f"| allowed | {a_mean} | {a_min} | {a_max} |",
    f"| blocked | {b_mean} | {b_min} | {b_max} |",
    f"| counterevidence | {c_mean} | {c_min} | {c_max} |",
    "",
    "---",
    "",
    "## 2. 核心诊断：gold 答案位置 × judge_label 交叉表",
    "",
    "> token 覆盖率近似分桶（实词集合，停用词过滤，长度≥3）",
    "> - gold_in_allowed：allowed 记忆中存在覆盖率≥阈值的条目",
    "> - gold_in_blocked：blocked 记忆中存在覆盖率≥阈值（allowed 中无）",
    "> - gold_nowhere：两者均无覆盖率≥阈值的条目",
    "",
    "### 2.1 阈值 = 0.4",
    "",
    fmt_cross(cross[0.4], labels_order, buckets),
    "",
    "### 2.2 阈值 = 0.6（主参考）",
    "",
    fmt_cross(cross[0.6], labels_order, buckets),
    "",
    "### 2.3 阈值 = 0.8",
    "",
    fmt_cross(cross[0.8], labels_order, buckets),
    "",
    "---",
    "",
    "## 3. 问题形态统计",
    "",
    "| 特征 | count | % |",
    "|---|---|---|",
    f"| 含时间限定词 | {time_q} | {time_q/N*100:.1f}% |",
    f"| yes/no 问句 | {yesno_q} | {yesno_q/N*100:.1f}% |",
    "",
    "---",
    "",
    "## 4. Hallucination 专项：model_answer 是否被 allowed 记忆覆盖",
    "",
    f"H 总数：{h_total}",
    "",
    "| 情况 | count | % |",
    "|---|---|---|",
    f"| model_answer 实词与 allowed 记忆有≥0.3 覆盖（可能被带偏） | {h_in_allowed_n} | {h_in_allowed_n/h_total*100:.1f}% |" if h_total else "| N/A | 0 | - |",
    f"| model_answer 与 allowed 无明显覆盖（可能凭空编造） | {h_total - h_in_allowed_n} | {(h_total-h_in_allowed_n)/h_total*100:.1f}% |" if h_total else "",
    "",
    "---",
    "",
    "## 5. 诊断解读提示",
    "",
    "- **omission + gold_in_allowed 多** → 回答层问题（证据够却弃答 / answer_policy=insufficient_memory 误判）",
    "- **任意 label + gold_in_blocked 多** → 准入层误杀（controller 把含答案的记忆 block 掉）",
    "- **gold_nowhere 多** → 检索层问题（答案根本没检索进来，不是 A2 的锅）",
    "- **H + model_answer 被 allowed 覆盖** → 被 allowed 里的干扰记忆带偏",
    "- **H + model_answer 无覆盖** → 模型凭空编造",
    "",
    "> 以上为 token 近似分桶，语义结论请结合 `du_cases_export.md` 人工判读。",
]

(OUT_DIR / "du_diagnosis_summary.md").write_text(
    "\n".join(summary_lines), encoding='utf-8'
)

# ── build cases_export.md ──────────────────────────────────────────────────
def fmt_mem_list(mems):
    if not mems:
        return "  （无）"
    lines = []
    for m in mems:
        rc = ", ".join(m.get('reason_codes', []))
        lines.append(f"  - [{rc}] {m.get('text', '')}")
    return "\n".join(lines)

export_lines = [
    "# DU H/O 案例明细导出",
    "",
    f"共 {len(ho_cases)} 条（hallucination + omission），供人工语义判读。",
    "",
]

for i, c in enumerate(ho_cases, 1):
    export_lines += [
        f"---",
        f"",
        f"### [{c['label'].upper()}] #{i}  uuid={c['uuid']}  qid={c['qid']}",
        f"",
        f"- **question**: {c['question']}",
        f"- **gold_answer**: {c['gold_answer']}",
        f"- **model_answer**: {c['model_answer']}",
        f"- **answer_policy**: {c['answer_policy']}  |  **branch**: {c['branch']}",
        f"- **gold 位置 (阈值0.6)**: {c['bucket_06']}",
        f"",
        f"**allowed 记忆**（{len(c['allowed_mems'])} 条）：",
        fmt_mem_list(c['allowed_mems']),
        f"",
        f"**blocked 记忆**（{len(c['blocked_mems'])} 条）：",
        fmt_mem_list(c['blocked_mems']),
        f"",
    ]

(OUT_DIR / "du_cases_export.md").write_text(
    "\n".join(export_lines), encoding='utf-8'
)

print(f"Done. N={N}")
print(f"  label dist: {dict(label_counter)}")
print(f"  H/O cases exported: {len(ho_cases)}")
print(f"  Output: {OUT_DIR}")
