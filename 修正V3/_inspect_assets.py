# -*- coding: utf-8 -*-
import json, glob, os, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

d = r"D:\幻觉\修正V3"
print("--- 修正V3 files ---")
for f in sorted(glob.glob(d + r"\*")):
    if os.path.isfile(f):
        print(os.path.basename(f), os.path.getsize(f))

print("\n--- Mem0 results structure ---")
mp = r"D:\幻觉\github\HaluMem\eval\results\memzero-long\memzero_eval_results.jsonl"
with open(mp, encoding="utf-8") as f:
    lines = [l for l in f if l.strip()]
print("n_mem0_users:", len(lines))
rec = json.loads(lines[0])
print("top keys:", list(rec.keys()))
print("user_name:", rec.get("user_name"))
print("uuid:", rec.get("uuid"))
print("n_sessions:", len(rec.get("sessions", [])))
qa = rec["sessions"][0]["questions"][0]
print("qa keys:", list(qa.keys()))
for k in qa:
    v = qa[k]
    print(f"  {k}: {repr(v)[:200]}")

print("\n--- HaluMem-Medium user count ---")
mpath = r"D:\幻觉\github\HaluMem\data\HaluMem-Medium.jsonl"
with open(mpath, encoding="utf-8") as f:
    n = sum(1 for l in f if l.strip())
print("n_medium_users:", n)
