from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from mem0 import MemoryClient


ROOT = Path(r"D:\幻觉")
HALUMEM = ROOT / "github" / "HaluMem"
ENV_PATH = HALUMEM / "eval" / ".env"
DATA_PATHS = {
    "medium": HALUMEM / "data" / "HaluMem-Medium.jsonl",
    "long": HALUMEM / "data" / "HaluMem-Long.jsonl",
}
OUT_DIR = ROOT / "outputs" / "baseline_full" / "mem0_new_key_probe"


def extract_user_name(persona_info: str) -> str:
    match = re.search(r"Name:\s*(.*?);\s*Gender:", persona_info)
    if not match:
        raise ValueError("No user name found")
    return match.group(1).strip()


def namespace_suffixes(dataset: str) -> list[str]:
    suffixes = [f"_{dataset}_base_v1"]
    if dataset == "medium":
        suffixes.append("_base_v1")
    return suffixes


def load_probe_questions(dataset: str, limit: int) -> list[dict]:
    rows: list[dict] = []
    with DATA_PATHS[dataset].open("r", encoding="utf-8") as f:
        for user_idx, line in enumerate(f, 1):
            if not line.strip():
                continue
            user = json.loads(line)
            user_name = extract_user_name(user["persona_info"])
            for session_idx, session in enumerate(user.get("sessions", []), 1):
                for question_idx, qa in enumerate(session.get("questions") or [], 1):
                    for suffix in namespace_suffixes(dataset):
                        rows.append(
                            {
                                "dataset": dataset,
                                "user_idx": user_idx,
                                "session_idx": session_idx,
                                "question_idx": question_idx,
                                "user_name": f"{user_name}{suffix}",
                                "namespace_suffix": suffix,
                                "qa_key": f"{user_idx}:{session_idx}:{question_idx}",
                                "question": qa.get("question", ""),
                                "gold_answer": qa.get("answer", ""),
                            }
                        )
                        if len(rows) >= limit:
                            return rows
    return rows


def search_once(client: MemoryClient, question: str, user_name: str) -> dict:
    started = time.time()
    response = client.search(
        query=question,
        top_k=20,
        output_format="v1.1",
        version="v2",
        filters={"AND": [{"user_id": user_name}]},
    )
    return {
        "duration_ms": round((time.time() - started) * 1000, 2),
        "response": response,
        "n_results": len(response.get("results") or []),
        "n_relations": len(response.get("relations") or []),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mem0-key", required=True)
    parser.add_argument("--limit", type=int, default=3)
    args = parser.parse_args()

    load_dotenv(ENV_PATH, override=False)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    client = MemoryClient(api_key=args.mem0_key)
    records: list[dict] = []

    for dataset in ("medium", "long"):
        for probe in load_probe_questions(dataset, args.limit):
            record = {**probe, "mem0_key_prefix": args.mem0_key[:8]}
            try:
                result = search_once(client, probe["question"], probe["user_name"])
                record.update(
                    {
                        "status": "ok",
                        "n_results": result["n_results"],
                        "n_relations": result["n_relations"],
                        "duration_ms": result["duration_ms"],
                        "sample_results": (result["response"].get("results") or [])[:3],
                    }
                )
            except Exception as exc:  # noqa: BLE001
                record.update({"status": "error", "error": str(exc)})
            records.append(record)
            print(
                f"[{dataset}] {record['qa_key']} user={record['user_name']} "
                f"status={record['status']} n={record.get('n_results', 0)}",
                flush=True,
            )

    out_path = OUT_DIR / f"probe_{int(time.time())}.jsonl"
    with out_path.open("w", encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")

    ok = sum(1 for record in records if record.get("status") == "ok")
    nonempty = sum(1 for record in records if record.get("n_results", 0) > 0)
    summary = {
        "mem0_key_prefix": args.mem0_key[:8],
        "records": len(records),
        "ok": ok,
        "nonempty": nonempty,
        "output": str(out_path),
    }
    summary_path = OUT_DIR / "latest_summary.json"
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
