我读完了。我的核心判断是：**你们现在真正卡住的不是 Supermemory 的 threshold，也不是 A2 的打分公式，而是“候选召回、证据治理、回答策略”这三层被混成了一层。** 只要这三层不拆开，A2 就会在论文叙事里不断被质疑“你到底是准入控制器，还是重排器/检索器”。

我会给一个比较直接的指挥官判断：**“top\_k=20、不设阈值 + A2 只做使用资格 + ablation 守定位”这个方向是对的，但还不够干净。更干净的版本应该是：检索层负责高召回候选池，A2 默认放行，只在有明确证据状态问题时介入。**

* * *

## 1\. 我认为你们当前最大的问题：A2 的默认姿态错了

现在 A2 的实现逻辑大概是：

> 记忆先打相关性分数，低于 min\_score 就 BLOCK；然后再做反证、冲突、时间支配等。

这会导致一个很麻烦的叙事后果：**A2 首先像一个 relevance filter，然后才像一个 memory admission controller。**

所以别人质疑“你是不是在替检索器做二次过滤”，其实不是无理取闹。因为你们现在的 `score = 0.40 lexical + ...`，再加 `min_score=0.30`，确实让“相关性准入”变成了第一道门。

我建议把 A2 的哲学反过来：

> **默认 ALLOW，除非有明确理由不能用。**

也就是说，A2 不应该问：“这条记忆够不够相关，能不能进来？” 而应该问：“这条记忆是否存在使用资格问题，比如过时、冲突、反证、错误实体、越界、被更新链支配？”

这两句话差别非常大。

前者是检索/重排器逻辑。 后者才是准入控制器逻辑。

* * *

## 2\. Supermemory threshold 的问题，本质上是“召回策略”问题，不是 A2 问题

我核对了一下公开的 HaluMem 资料。HaluMem 本身强调的是 operation-level benchmark，把记忆流程拆成 Memory Extraction、Memory Update、Memory Question Answering 三类操作，而不是只做黑盒端到端 QA。这个定位其实正好支持你们把“检索召回”和“A2 准入”分层讨论。([GitHub](https://github.com/MemTensor/HaluMem/blob/main/README.md "HaluMem/README.md at main · MemTensor/HaluMem · GitHub"))

公开 README 里 Supermemory 在 HaluMem-Medium 的 QA 结果是 C/H/O = 54.07 / 22.24 / 23.69，而你们当前 Supermemory medium 因为 86% 空 context，变成了 38.6 / 47.3 / 14.1，这个偏差非常大，不能直接当作正常 baseline。([GitHub](https://github.com/MemTensor/HaluMem/blob/main/README.md "HaluMem/README.md at main · MemTensor/HaluMem · GitHub")) 另外，公开的 `eval_supermemory.py` 里 Supermemory search 的确使用了 `top_k=20` 和 `threshold=0.7` 这一类配置，所以你们说“这是官方脚本口径”是有根据的。([GitHub](https://raw.githubusercontent.com/MemTensor/HaluMem/main/eval/eval_supermemory.py "raw.githubusercontent.com"))

但我要强调：**官方脚本口径不等于方法论最合理口径。**

对一个 post-retrieval controller 来说，上游检索器的职责应该是提供“候选池”，不是过早做强裁决。尤其 Memory Conflict / 错误前提纠正类问题，本来就会出现“问句措辞”和“正确记忆措辞”方向相反的情况。高阈值会把最需要 A2 处理的样本提前杀死，A2 就无米下锅。

所以我支持你们把 Supermemory 重新跑一版：

> **top\_k=20，尽量不设 similarity threshold；如果 API 必须设，就设一个只用于去除明显垃圾的低阈值，例如 0.0 / 0.1 / 0.3，并做 sensitivity。**

但这件事在论文里不能叫“为了 A2 调阈值”。应该叫：

> **recall-preserving candidate retrieval setting** 或者 **candidate-pool evaluation setting**

它的意思是：我们不是优化检索器，而是为了评估一个“检索后模块”，需要先保证候选池不要被上游阈值过早截断。

* * *

## 3\. 我建议你们把实验拆成两个口径，而不是只选一个

不要在“官方 threshold=0.7”和“top\_k no threshold”之间二选一。二选一会被抓住打。

我建议做两个主实验口径：

### 口径 A：Official-compatible baseline

严格复现官方 adapter / 官方 threshold。这个口径用来说明：

> 在官方配置下，各系统原始表现如何；Supermemory 的高空召回现象是否复现；A2 在缺候选时无法恢复被漏召的证据。

这个口径不一定是 A2 的主战场，但它能保护你们免受“你们不尊重官方设置”的质疑。

### 口径 B：Recall-preserving candidate pool

统一使用 top\_k=20、不设强阈值，baseline 和 +A2 使用完全相同的 raw\_memories。这个口径用来回答真正的研究问题：

> 当检索器已经给出了候选记忆后，一个纯规则、零训练、检索后准入控制器，能不能改善记忆使用阶段的幻觉？

这才是 A2 的主实验。

论文里要明确说：**A2 不是用来补救 retrieval false negative 的；A2 只处理 candidate pool 内部的使用资格问题。**

这句话非常关键。

* * *

## 4\. A2 的相关性成分：我建议“保留，但降级，不参与核心准入”

你们现在纠结 lexical/min\_score 要不要彻底剥离。我的建议比较折中，但立场很明确：

> **相关性可以保留为 budget guard，不能保留为 admission rule。**

也就是说，A2 的核心动作不应该是：

```text
低相关 → BLOCK
```

而应该是：

```text
明确过时 → DEPRECATED / BLOCK
明确反证 → COUNTEREVIDENCE
明确同槽位新值覆盖旧值 → 当前值保留，旧值降权或标注
明确错误实体/错误用户/越界记忆 → BLOCK
没有明确问题 → ALLOW
```

相关性分数最多只能在这两种情况下使用：

第一，候选太多，超过 context budget，需要排序裁剪。 第二，某条记忆既没有实体、也没有槽位、也没有时间、也没有任何可解释连接，此时可以作为 weak guard。

但它不能作为 headline mechanism。否则 A2 很难摆脱“二次检索器”的嫌疑。

我会把 A2 v0.5 的动作空间改成四类，而不是现在的 ALLOW / BLOCK / COUNTEREVIDENCE 三类：

```text
ALLOW：正常可用
COUNTEREVIDENCE：作为反证进入
DEPRECATED：过时/被更新链支配，不作为当前事实，但可作为历史背景
QUARANTINE：明确错误实体、错误用户、越界、不可用，才真正阻断
```

这比简单 BLOCK 更像“证据治理层”。

* * *

## 5\. 你们现在的 O 暴涨，不只是阈值问题，而是 answer policy 问题

文件里说 A2 全开后 C 下降、H 大降、O 暴涨。这个现象我会这样解读：

> A2 现在不是在“提高正确率”，而是在“把幻觉风险转化为遗漏风险”。

这不一定完全没价值，但如果 HaluMem 主指标是 C/H/O 三分类，且 C 是最直观的收益指标，那么 O 暴涨会让审稿人觉得你们只是让模型更保守。

这里有一个关键修复：**unknown\_only 不能由“准入为空”直接触发。**

因为“准入为空”可能有两种含义：

1.  真的没有足够记忆；
2.  A2 误杀了记忆。

现在你们把两者合并成 Unknown，就会制造 O。

我建议改成：

```text
只有当原始检索候选也弱，并且 A2 没找到任何可用证据时，才 Unknown。
如果原始候选非空，但 A2 只是没有高置信证据状态判断，则 pass-through。
```

换句话说，**A2 不确定时应该少动，不应该让系统 abstain。**

* * *

## 6\. 最重要的改法：Selective A2，不要全题型全开

你们已经意识到 A2 不该处理 Generalization / Multi-hop。我会更进一步：

> A2 不应该按题型处理，而应该按“可观测触发条件”处理。

因为论文里不能依赖 HaluMem 的 question\_type 标签。那就用 question + raw\_memories 的可观测信号触发。

我建议触发条件分三档：

### 强触发：A2 必须介入

这些是 A2 的主战场。

```text
同一实体 + 同一槽位 + 多个不同值
存在明显否定/反向语义
问题是 yes/no 且候选中有反证
候选中存在 update/original memory 链
问题有 now/current/latest/recently/previously 等时间锚
```

这些场景对应 Memory Conflict、Dynamic Update、Memory Boundary 的一部分。

### 弱触发：A2 只标注，不阻断

```text
多个候选相关但无明确冲突
时间线不完整
记忆粒度太粗
可能需要组合推理
```

这里 A2 只给 LLM 加提示，例如“以下记忆可能来自不同时间，请优先使用较新的明确事实”。

### 不触发：完全 pass-through

```text
Multi-hop Inference
Generalization & Application
开放式建议类问题
需要利用多条记忆做归纳，而非抽取单一事实
```

这些题 A2 不要碰。至少 v0.5 不要碰。

这会让 A2 的定位变成：

> **high-precision intervention layer**

而不是：

> **universal memory filter**

这比“全题型都想提升”更容易成立，也更容易写成论文贡献。

* * *

## 7\. 一个很重要但容易忽略的离线评测技巧：no-op 样本直接复用 baseline\_response

你们现在说每版 A2 都要重新生成答案和重新裁判，这在全量迭代里是可以的。但对于“选择性 A2”来说，我建议加一个非常重要的机制：

> **如果 A2 没有改变 context、没有改变 prompt、没有触发 answer policy，就直接复用 baseline\_response 和 baseline\_label。**

这不是偷懒，而是方法论上更干净。因为 A2 的 no-op 路径本来就应该等价于 baseline。否则你每次重新调用 LLM，即使 temp=0，也可能引入模型侧微小漂移，让你很难判断变化到底来自 A2 还是来自重新生成。

这样做还有一个战略好处：

> A2 只对触发样本承担责任；不触发样本保持 baseline，不会无故拉低 C。

这会直接缓解你们现在“全开负贡献”的问题。

* * *

## 8\. Ablation 设计要围绕“不是重排器”来打

你们已经想到 ablation，这个方向对。但我建议 ablation 不要只做“关掉相关性 block”。要做成一套能证明机制归因的组合拳。

我会设计这几组：

```text
Baseline
+A2-full
+A2-no-relevance-block
+A2-conflict-only
+A2-temporal-only
+A2-counterevidence-only
+A2-relevance-only
+Top-k truncation baseline
+Retriever-rank-only baseline
```

关键预期应该是：

1.  **A2-relevance-only 不应该是最强的。**
2.  **A2-no-relevance-block 在 Memory Conflict / Dynamic Update 上仍然有主要收益。**
3.  **A2-conflict-only / counterevidence-only 能解释冲突题收益。**
4.  **Top-k truncation / rank-only 无法达到 A2 的冲突纠错效果。**

这样你们就能说：

> A2 的增益不是来自“过滤掉低相关记忆”，而是来自“显式识别记忆之间的使用资格关系”。

这是最重要的论文叙事。

* * *

## 9\. 检索阈值在论文里可以这样交代

我建议论文里不要说：

> We lower the threshold to 0.3.

这听起来像调参。

应该说：

> We evaluate A2 under a recall-preserving candidate-pool setting. Since A2 operates strictly after retrieval and cannot recover memories excluded by the retriever, we configure each retriever to return a fixed-size top-k candidate pool whenever possible. The same candidate pool is used for both the baseline and A2-enhanced systems.

中文意思就是：

> 因为 A2 是检索后模块，不能恢复检索阶段已经漏掉的记忆，所以我们把检索器配置为返回固定大小候选池，并保证 baseline 和 +A2 使用完全相同候选。A2 的研究对象不是“能不能检索到”，而是“检索到以后能不能正确使用”。

然后再补一句：

> We additionally report official-adapter results and threshold sensitivity to ensure that conclusions are not an artifact of a single retrieval configuration.

这样审稿人很难说你们是为了 A2 特调检索。

* * *

## 10\. 我对你们当前三问的直接回答

### Q1：top\_k 不设阈值 + A2 只做使用资格 + ablation 守定位，站得住吗？

站得住，但要改名和改实现。

不要叫“不设阈值”。叫 **recall-preserving candidate pool**。 不要让 A2 先用 lexical/min\_score 杀记忆。改成 **默认放行，只处理明确证据状态问题**。 不要只报一个 setting。加 official-compatible 和 sensitivity。

这样就站得住。

### Q2：检索阈值怎么交代，才不被质疑为“为 A2 量身定做”？

用三层防御：

第一，baseline 和 +A2 使用完全相同候选池。 第二，报告 official threshold 结果，承认高阈值下 A2 也救不了 retrieval false negative。 第三，做 threshold/top\_k sensitivity，证明 A2 的主要收益在候选池存在时来自冲突/反证/时间机制，而不是某个阈值魔法。

### Q3：相关性成分该保留还是剥离？

我的建议是：

> **从核心准入逻辑里剥离，从 context budget fallback 里保留。**

也就是说：

```text
不能因为低 lexical 就 BLOCK。
可以在候选超预算时，用 lexical / retriever rank / entity overlap 做最后排序。
```

如果你们想让定位最干净，A2 v0.5 的主结果最好用：

```text
A2-no-relevance-block
```

作为 headline。 然后把 relevance-aware version 放到附录或辅助实验。

这会非常有说服力：你们主动把最像重排器的部分关掉，A2 仍然有效，那定位就稳了。

* * *

## 11\. 我会给 A2 v0.5 定一个新原则

我建议你们给内部版本立一条硬原则：

> **A2 may suppress a memory only with positive evidence of ineligibility, never merely due to weak relevance.**

翻成中文：

> **A2 只有在有明确“不具备使用资格”的证据时才能阻断记忆，不能仅仅因为相关性弱而阻断。**

这条原则能解决你们现在 70% 的定位问题。

基于这条原则，A2 不再是“检索后再筛一遍”，而是：

> **记忆证据的使用资格治理层。**

这个定位比“准入控制器”还更稳，因为它强调的是 evidence governance，不是 retrieval refinement。

* * *

## 12\. 我的最终战略建议

我会把下一步优先级排成这样：

1.  **Supermemory medium 先不要只重跑一版。** 跑 threshold sweep：0.7 / 0.5 / 0.3 / no-threshold 或最低阈值，记录非空召回率、平均候选数、C/H/O。
2.  **A2 v0.5 先做 selective no-op。** 不触发就复用 baseline，不要全题型重生成。
3.  **把 min\_score 从准入主门移除。** 改为“明确不合格才阻断”。
4.  **先打 Memory Conflict / Dynamic Update / Boundary，不碰 Generalization / Multi-hop。**
5.  **headline 实验用 A2-no-relevance-block。** 用它证明 A2 不是重排器。
6.  **relevance 只作为 budget 裁剪，不作为理论贡献。**

一句话总结我的不同见解：

> 你们不应该继续把 A2 设计成“更聪明的过滤器”，而应该把它设计成“保守的证据状态标注器”。过滤器天然像重排器；证据状态标注器才是 A2 的独立位置。