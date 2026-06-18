# CLAUDE.md

<!-- Project-specific context. Behavioral rules: .claude/rules/core-rules.md -->
<!-- Run /init to auto-populate, or /update-memory-bank to sync state -->
<!-- Keep under 200 lines. If removing a line wouldn't cause mistakes, cut it -->

## Project Overview

- **Name**: A2 — 检索后记忆准入控制器 (Post-Retrieval Memory Gating Controller)
- **Domain**: 智能体长期记忆中的记忆幻觉抑制 (Memory Hallucination Suppression in Agent Long-Term Memory)
- **Version**: A2-v0.4
- **Language**: Python (conda env: `D:\conda_envs\o1`)
- **External APIs**: Mem0, MemOS Cloud, Memobase, OpenAI-compatible LLM endpoints

**One-liner**: A2 is a post-retrieval memory evidence gating + counter-evidence labeling mechanism. It outperforms MMA reliability re-ranking on memory conflict / false-premise correction tasks in HaluMem.

Detailed project documentation is in `README.md`.

## Quick Reference

| What | Where |
|------|-------|
| 项目概述 & 核心结论 | `README.md` |
| 研究问题与边界 | `research_questions.md` |
| 研究路线图 | `Research Roadmap.md` |
| 实验脚本 | `脚本/2.0-修复版/` |
| 实验输出 | `outputs/` |
| 论文材料 | `Paper/` |
| 第三方仓库 | `github/` |
| 环境变量 & API Key | `ENV/` |
| 指令/任务文档 | `指令/` |

## Environment

- **Python**: `D:\conda_envs\o1\python.exe`
- **Shell**: PowerShell (primary), Bash via WSL available
- **Key packages**: `memobase`, `openai`, `mem0ai`, `requests`
- **API keys**: Loaded from `ENV/` directory scripts

## Tools

- Use `rg` not grep, `fd` not find
- Prefer PowerShell for Windows commands, Bash for POSIX
- Git branch: `codex/mem0-new-key-probe` (current work)

---

## Memory System

This project uses a dual-memory architecture:

**Primary (git-shared):** CLAUDE-*.md files in repo root — read on demand:

| File | Read When |
|------|-----------|
| CLAUDE-activeContext.md | Session start (current state and goals) |
| CLAUDE-patterns.md | Before implementing (code patterns) |
| CLAUDE-decisions.md | Before design choices (ADRs) |
| CLAUDE-troubleshooting.md | When debugging (known fixes) |
| CLAUDE-config-variables.md | When touching config |

**Shadow (machine-local):** Auto memory mirrors key content for resilience:

| Auto Memory File | Mirrors | Purpose |
|-----------------|---------|---------|
| memory/MEMORY.md | Index of all memory bank files | Always loaded |
| memory/patterns.md | CLAUDE-patterns.md | Survives CLAUDE.md reset |
| memory/architecture.md | CLAUDE-decisions.md | Survives CLAUDE.md reset |

All optional — check existence first. Exclude CLAUDE-*.md from commits.

### Sync Workflow

After significant work: update CLAUDE-*.md files, then sync key content to auto memory topic files. Use `/update-memory-bank` to trigger a sync pass.

If CLAUDE.md is ever reset or wiped, auto memory retains project knowledge — check `/memory` to recover context.

---

## Context Layers

| Layer | Location | Loads | Shared | Resilient |
|-------|----------|-------|--------|-----------|
| Project context | This file | Always | Git | No |
| Core rules | `.claude/rules/core-rules.md` | Always | Git | Yes |
| Auto memory | memory/MEMORY.md | Always | No | Yes |
| Auto memory topics | memory/*.md | On demand | No | Yes |
| Path-scoped rules | `.claude/rules/*.md` | Matching files | Git | Yes |
| Skills | `.claude/skills/` | On demand | Git | Yes |
| Memory bank | CLAUDE-*.md | On demand | Git | No |

## Key Conventions

- **Chinese-first documentation**: README, research notes, 指令 are all in Chinese. Code comments bilingual.
- **Script organization**: `脚本/2.0-修复版/` is the current active script directory
- **Output structure**: `outputs/<experiment_name>/<phase>/` with progress JSON + QA JSONL + summary MD
- **Baseline experiments**: `run_baseline_full.py`, `run_mem0_medium_sharded_v2.py`, `run_memobase_medium_baseline.py`, etc.
- **Diagnostic scripts**: `_check_progress.py`, `_xreport_*.py`, `diagnose_*.py`
- **Never modify**: memory store, retriever, or HaluMem distractor labels as inference features

## Current Phase

A2-v0.4 已完成闭环验证。下一步优先级:
1. 写 A2-v0.4 论文初稿
2. 将 MMA 对比纳入实验部分
3. 明确主结论: 记忆冲突/错误前提纠正
4. 动态更新写成次要结果和失败分析

## Claude Code Official Documentation

When working on Claude Code features (hooks, skills, subagents, MCP servers), use the `claude-code-guide` subagent (natively built into Claude Code) for questions about Claude Code CLI features, hooks, slash commands, MCP servers, settings, IDE integrations, Claude Agent SDK, and Claude API usage.
