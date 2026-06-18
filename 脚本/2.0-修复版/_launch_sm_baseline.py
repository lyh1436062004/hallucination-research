# -*- coding: utf-8 -*-
import subprocess, sys
script = r"D:\幻觉\脚本\2.0-修复版\run_sm_baseline_full.py"
out_dir = r"D:\幻觉\脚本\2.0-修复版\outputs\baseline_full\supermemory_medium"
import os; os.makedirs(out_dir, exist_ok=True)
stdout = open(out_dir + r"\run.log", "w", encoding="utf-8")
stderr = open(out_dir + r"\run.err", "w", encoding="utf-8")
p = subprocess.Popen(
    [sys.executable, script],
    stdout=stdout, stderr=stderr,
    creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP,
)
print(f"launched pid={p.pid}")
