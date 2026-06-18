# 修正 V3（方案3 诚实版：MB-focused + 检索不足自动 bypass）

_建立于 2026-05-31。本目录存放方案3（路径1+3）的实现、离线验证投影、以及 Memory Conflict limitation 的分层证据。_

## 背景（一句话）
五系统 smoke 横向对比证明：A2 现状版（全题全开）在所有真实后端上负贡献；MC 在真实后端低分的主因是**检索层没召回答案**（A2 作用域外，无法救）；A2 唯一跨后端稳赢的主场是 **Memory Boundary**。

## 方案3（路径1+3）定位
- **路径3（实现）**：A2 默认只在 Memory Boundary 主动介入；当 A2 判定 insufficient_memory（=检索没召回可用记忆）时，对非主场题自动 bypass 回 baseline，不让 A2 的弃答覆盖 baseline 的尝试。**全部在挂载层(runner)实现，不碰封版 a2 包。**
- **路径1（收尾）**：MC 在真实后端受限于各系统检索召回，用 4 后端 × 分层归因证据钉死为 limitation，不 over-claim。

## 红线
- 不改 a2 包（controller/schemas/adapter/answer_pilot 封版）。门控/bypass 在挂载层做（admit() 不接收 question_type，天然不碰本体）。
- 裁判 gold_only，口径不变。
- 诚实优先：MC 救不动就如实列 limitation，用证据支撑，不硬撑叙事。

## 目录内容（陆续产出）
- `MC_limitation_分层证据.md` — MC 被打坏题的检索/准入/回答三层归因（钉死 limitation）
- `方案3_门控投影对比.md` — 各 bypass 变体的离线 C/H/O 投影，数据选型
- `a2_gating.py` — 挂载层门控/bypass 实现（不碰封版包）
- （后续）全量验证指令与结果
