# -*- coding: utf-8 -*-
"""Detached background launcher (UTF-8 safe). Usage: _launch.py <backend> <scope>"""
import subprocess, sys
backend, scope = sys.argv[1], sys.argv[2]
d = r"D:\幻觉\修正V3\context_assets"
script = r"D:\幻觉\修正V3\build_context_assets.py"
out = open(fr"{d}\{backend}_run.log", "w", encoding="utf-8")
err = open(fr"{d}\{backend}_run.err", "w", encoding="utf-8")
p = subprocess.Popen(
    [sys.executable, script, "--backend", backend, "--scope", scope],
    stdout=out, stderr=err,
    creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP,
)
print(f"launched {backend} scope={scope} pid={p.pid}")
