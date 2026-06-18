# AGENTS.md

This file provides guidance to AI coding agents (Codex, Cursor, Copilot, etc.) working in this repository.

## Project Identity

- **Name**: A2 — 检索后记忆准入控制器
- **Domain**: Agent Long-Term Memory Hallucination Suppression
- **Version**: A2-v0.4
- **Primary Language**: Python (conda env: `D:\conda_envs\o1`)

## Key Documents

Start with these files to understand the project:
1. `README.md` — complete project overview, methodology, and current conclusions
2. `research_questions.md` — current research questions and boundary claims
3. `Research Roadmap.md` — roadmap from A2-v0.4 to paper draft

## Script Conventions

- Active scripts: `脚本/2.0-修复版/`
- Run via: `& "D:\conda_envs\o1\python.exe" "<script_path>"`
- Experiment scripts follow naming: `run_<system>_<dataset>_baseline.py`
- Diagnostic scripts prefixed with `_` (e.g., `_check_progress.py`, `_xreport_*.py`)

## Constraints

- Never modify the memory store or retriever
- Never use HaluMem distractor labels as inference features
- A2 is a post-retrieval gating controller, not a memory re-writer
- Do not claim generality beyond memory conflict / false-premise correction
