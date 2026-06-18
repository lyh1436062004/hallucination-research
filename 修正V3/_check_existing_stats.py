# Quick check of existing Memobase stats
import json
from pathlib import Path

p = Path(r"D:\幻觉\脚本\2.0-修复版\outputs\multi_system_smoke\memobase\smoke_memobase_judged.jsonl")
judged = [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]
n = len(judged)
n_fb = sum(1 for r in judged if r["n_allowed"]==0 and r["n_counter"]==0)
n_with_raw = sum(1 for r in judged if r["n_raw_mems"]>0)
n_fb_raw = sum(1 for r in judged if r["n_allowed"]==0 and r["n_counter"]==0 and r["n_raw_mems"]>0)
avg_raw = sum(r["n_raw_mems"] for r in judged)/n
avg_allowed = sum(r["n_allowed"] for r in judged)/n
print(f"Memobase existing (min_score=0.30):")
print(f"  n={n}, full_block={n_fb} ({n_fb/n*100:.1f}%)")
print(f"  fb_with_raw={n_fb_raw} ({n_fb_raw/max(n_with_raw,1)*100:.1f}%)")
print(f"  avg_n_raw={avg_raw:.1f}, avg_allowed={avg_allowed:.2f}")
print()
print("Memobase: avg_mem_len=115 (long sentence), no retriever_score.")
print("Adaptive config: min_score=0.18, min_lex=0.05, max_allowed=12")
print("Based on Mem0 projection (same profile), expect fb to drop from 36% to ~11%")

# Also check Supermemory
p2 = Path(r"D:\幻觉\脚本\2.0-修复版\outputs\multi_system_smoke\supermemory\smoke_supermemory_judged.jsonl")
j2 = [json.loads(l) for l in p2.read_text(encoding="utf-8").splitlines() if l.strip()]
n2 = len(j2)
n_fb2 = sum(1 for r in j2 if r["n_allowed"]==0 and r["n_counter"]==0)
n_wr2 = sum(1 for r in j2 if r["n_raw_mems"]>0)
n_fbr2 = sum(1 for r in j2 if r["n_allowed"]==0 and r["n_counter"]==0 and r["n_raw_mems"]>0)
print(f"\nSupermemory existing (min_score=0.30):")
print(f"  n={n2}, full_block={n_fb2} ({n_fb2/n2*100:.1f}%)")
print(f"  fb_with_raw={n_fbr2} ({n_fbr2/max(n_wr2,1)*100:.1f}%)")
print(f"  avg_n_raw={sum(r['n_raw_mems'] for r in j2)/n2:.1f}")
print("Supermemory: avg_mem_len=14.7 (short), no retriever_score.")
print("Adaptive config: min_score=0.10, min_lex=0.02, max_allowed=10")
