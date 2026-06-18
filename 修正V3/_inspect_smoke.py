# -*- coding: utf-8 -*-
import json, glob, os, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
base = r"D:\幻觉\脚本\2.0-修复版\outputs\multi_system_smoke"
for f in sorted(glob.glob(base + r"\**\*.jsonl", recursive=True)):
    rows = [json.loads(l) for l in open(f, encoding="utf-8") if l.strip()]
    names = sorted({r.get("user_name", "") for r in rows})
    print(os.path.relpath(f, base), "| n=", len(rows), "| users=", names)
