# -*- coding: utf-8 -*-
import json, os, glob, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

base = r"D:\幻觉\脚本\2.0-修复版\outputs\baseline_full"

for system_dir in sorted(glob.glob(base + r"\*")):
    name = os.path.basename(system_dir)
    lines = {}
    for jf in glob.glob(system_dir + r"\*.jsonl"):
        n = sum(1 for l in open(jf, encoding="utf-8", errors="replace") if l.strip())
        lines[os.path.basename(jf)] = n
    progs = {}
    for pf in glob.glob(system_dir + r"\*progress*.json"):
        try:
            p = json.load(open(pf, encoding="utf-8"))
            progs[os.path.basename(pf)] = p
        except Exception:
            pass
    errs = {}
    for ef in glob.glob(system_dir + r"\*.err") + glob.glob(system_dir + r"\*error*.log"):
        raw = open(ef, "rb").read()
        txt = raw.decode("utf-8", errors="replace") or raw.decode("gbk", errors="replace")
        if txt.strip():
            errs[os.path.basename(ef)] = txt.strip()[-300:]
    print(f"\n=== {name} ===")
    for fn, n in lines.items():
        print(f"  {fn}: {n} lines")
    for fn, p in progs.items():
        done = p.get("done", p.get("completed", []))
        total = p.get("total", "?")
        print(f"  {fn}: done={len(done) if isinstance(done,list) else done}/{total}")
    for fn, e in errs.items():
        print(f"  ERR {fn}: {e[:200]}")
