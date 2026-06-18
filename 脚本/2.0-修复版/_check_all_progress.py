# -*- coding: utf-8 -*-
import io, sys, os, json, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

checks = [
    ("SM 第17次", r"D:\幻觉\脚本\2.0-修复版\outputs\baseline_full\supermemory_medium",
     "add_progress.json", "supermemory_medium_qa.jsonl", 1387, 3467),
    ("Mem0",      r"D:\幻觉\脚本\2.0-修复版\outputs\baseline_full\mem0_medium",
     "add_progress.json", "mem0_medium_qa.jsonl", None, 3467),
    ("MemOS",     r"D:\幻觉\脚本\2.0-修复版\outputs\baseline_full\memos_medium",
     "add_progress.json", "memos_medium_qa.jsonl", None, 3467),
    ("Memobase",  r"D:\幻觉\outputs\baseline_full\memobase_medium",
     "add_progress.json", "memobase_medium_qa.jsonl", None, 3467),
]

for label, d, pf, qf, total_s, total_q in checks:
    if not os.path.exists(d):
        print(f"[{label}] dir not found")
        continue
    # progress
    pp = os.path.join(d, pf)
    prog_str = "no_progress_file"
    if os.path.exists(pp):
        try:
            p = json.load(open(pp, encoding="utf-8"))
            done = p.get("done", p.get("completed", []))
            n = len(done) if isinstance(done, list) else done
            ts = str(total_s) if total_s else "?"
            prog_str = str(n) + "/" + ts
        except Exception as e:
            prog_str = "err:" + str(e)
    # qa
    qp = os.path.join(d, qf)
    qa_n = 0
    if os.path.exists(qp):
        qa_n = sum(1 for l in open(qp, encoding="utf-8", errors="replace") if l.strip())
    # errors
    err_str = ""
    for ef in glob.glob(os.path.join(d, "*.err")) + glob.glob(os.path.join(d, "*error*.log")):
        raw = open(ef, "rb").read()
        txt = raw.decode("utf-8", errors="replace").strip()
        if txt:
            err_str = txt[-150:]
    print(f"[{label}]  add={prog_str}  qa={qa_n}/{total_q}  err={err_str or 'none'}")
    for f in sorted(os.listdir(d)):
        fp = os.path.join(d, f)
        print(f"  {f}: {os.path.getsize(fp)} bytes")
