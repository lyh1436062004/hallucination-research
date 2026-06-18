# -*- coding: utf-8 -*-
import io, sys, os, json, glob
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

# SM (第17次)
d = r"D:\幻觉\脚本\2.0-修复版\outputs\baseline_full\supermemory_medium"
p = json.load(open(d + r"\add_progress.json", encoding="utf-8"))
n_done = len(p["done"])
qa_path = d + r"\supermemory_medium_qa.jsonl"
qa_n = sum(1 for l in open(qa_path, encoding="utf-8") if l.strip()) if os.path.exists(qa_path) else 0
print(f"[SM 第17次]  add: {n_done}/1387  qa: {qa_n}/3467")

# All other baseline_full dirs
base = r"D:\幻觉\脚本\2.0-修复版\outputs\baseline_full"
for sd in sorted(os.listdir(base)):
    if sd == "supermemory_medium":
        continue
    full = os.path.join(base, sd)
    if not os.path.isdir(full):
        continue
    print(f"\n[{sd}]")
    for f in sorted(os.listdir(full)):
        fp = os.path.join(full, f)
        if f.endswith(".jsonl"):
            n = sum(1 for l in open(fp, encoding="utf-8", errors="replace") if l.strip())
            print(f"  {f}: {n} lines")
        elif "progress" in f and f.endswith(".json"):
            try:
                pp = json.load(open(fp, encoding="utf-8"))
                done = pp.get("done", pp.get("completed", []))
                total = pp.get("total", "?")
                print(f"  {f}: done={len(done) if isinstance(done, list) else done}/{total}")
            except Exception as e:
                print(f"  {f}: parse error {e}")
        elif f.endswith(".err") or "error" in f:
            raw = open(fp, "rb").read()
            txt = (raw.decode("utf-8", errors="replace") or raw.decode("gbk", errors="replace")).strip()
            if txt:
                print(f"  ERR {f}: {txt[-200:]}")
