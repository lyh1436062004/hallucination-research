陆含,**MIRIX 报告回来 — 揭示一个时间线确认 + 一个工程路径优化**:

| 维度               | 结果                                                                                            |
| ---------------- | --------------------------------------------------------------------------------------------- |
| 关系               | **MMA 的官方底座**(MMA 自己声明,MMA paper-analyst 已确认),**MIRIX 论文本身不知道**(MIRIX 2025.07 早于 MMA 2026.02) |
| 架构               | **8 个 agent**(1 Meta Manager + 6 Memory Manager + 1 Chat Agent),sqlite 后端,Gemini API VLM      |
| 6 类记忆            | Core / Episodic / Semantic / Procedural / Resource / Knowledge Vault                          |
| LoCoMo SOTA      | **85.38%**(MIRIX 当前最强),Full-Context 上界 87.52% —— **A2 在 LoCoMo 上必须打的数字**                      |
| ScreenshotVQA    | MIRIX 自建,3 名 PhD 学生收集,2 万张截图,准确率 0.595(对比 RAG 0.441,存储压缩 99.9%)                               |
| Hallucination 研究 | **零** —— 全文无 hallucination/confidence/factuality 字眼                                           |

**🎯 关键工程路径优化**(agent 提出):**A2 把 MIRIX 当黑盒后端,自己是前端单 agent**

- 用 MIRIX 提供的 `search_in_memory()` 和 memory update 接口
- MIRIX 的 8 个 agent 内部结构对 A2 透明
- A2 写作上是"基于 MIRIX 记忆系统的单 agent 幻觉抑制"
- **这是最低工程成本路线**(2-3 天 vs 复现 MMA-on-MIRIX 的 4-7 天)

**风险点**:Gemini API 国内访问 + Google Cloud 截图上传依赖 — 这两个对国内用户是绑定风险。但纯文本 LoCoMo 实验可以绕开多模态部分,只用 Gemini 文本 API。

**当前判断更新**:
- A2 不需要"在 MIRIX 内部加 Confidence Module",可以**外挂在 MIRIX 之上**(更干净的 plug-in 定位)
- LoCoMo 上的 baseline 阶梯:Full-Context 87.52% > MIRIX 85.38% > MMA(未在 LoCoMo 上跑过,但比 MIRIX 高) > A-MEM 0.58 > Nemori 0.59 > 其他
- A2 想超 MMA 不容易,但 A2 的卖点不是 LoCoMo 整体数字,而是**Adversarial 子集 + 失败模式归因**

**当前进度**:7 个后台 agent 完成 5/7(ACE/HiAgent/G-Memory/MAGMA/MIRIX ✅),剩 2 个(AUGUSTUS/Memory Survey)。