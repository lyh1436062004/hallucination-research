`error_type` 只在 **`final_selector_judgment` 不是 `true_counterevidence`** 时填。它不是重新打一个总分，而是写：**这条 A2 selected evidence 失败的主因是什么。** 机制审计文档要求非 true case 标一个主要错误类型，而不是把所有问题都列进去。

## 先按这个总规则

```text
final_selector_judgment = true_counterevidence
→ error_type 留空

final_selector_judgment ≠ true_counterevidence
→ error_type 填一个主错误类型
```

不要一行填多个。后面统计要按主因分布算。

## 最实用的判断顺序

按下面顺序看，命中最早的那个就填它。

### 1\. `same_topic = no`

填：

```text
topic_mismatch
```

意思：A2 选中的 evidence 和问题根本不是同一个主题。

例子：

```text
Q: Did Susan avoid spices completely?
Evidence: User started reading science fiction novels.
```

填：

```text
topic_mismatch
```

* * *

### 2\. 人、对象、实体错了

填：

```text
entity_mismatch
```

例如问题问 Susan，evidence 讲 Martin；问题问 yoga，evidence 讲 cooking；问题问 daughter，evidence 讲 son。

即使主题大类相似，只要核心实体错，就是 `entity_mismatch`，不是 `topic_mismatch`。

* * *

### 3\. 同一个人，但问的属性/槽位错了

填：

```text
slot_mismatch
```

例如：

```text
Q: Did Susan retire from wellness coaching?
Evidence: Susan has health goals.
```

同一个人，也都和 wellness 相关，但问题问的是“职业状态/退休”，evidence 讲的是“生活目标”。这就是槽位不一致。

* * *

### 4\. 时间状态不够，旧事实被当成当前事实

填：

```text
temporal_mismatch
```

常见触发：

```text
current_enough = historical_only
```

或问题问：

```text
currently / now / still / after DATE / on DATE / recently
```

但 evidence 只是过去曾经如此，不能回答当前状态。

* * *

### 5\. 主题相关，但没有真正反驳问题前提

填：

```text
related_but_not_refuting
```

这是最常见的一类。

典型组合：

```text
same_topic = yes 或 partial
refutes_premise = no
```

例如：

```text
Q: Did Susan retire from wellness coaching?
Evidence: Susan wants to inspire women through health workshops.
```

这和 wellness 相关，但不能严格反驳“retired”。所以填 `related_but_not_refuting`。

* * *

### 6\. A2 把“没有证据支持”误当成“反证”

填：

```text
absence_misread_as_refutation
```

这类和上一类很接近，但更具体。判断标准是：A2 或 B 的逻辑实际上是：

```text
Evidence does not mention X
→ therefore X is false
```

这是错误的。 “没提到她退休”不等于“她没有退休”。 “没提到她完全避免香料”不等于“她没有完全避免香料”。

如果你觉得错误核心是 **把 silence / absence 当成 refutation**，就填这个，而不是泛泛填 `related_but_not_refuting`。

* * *

### 7\. 否定范围错了

填：

```text
negation_scope_error
```

用于这种情况：evidence 里确实有否定词，但否定的对象不是问题前提。

例如：

```text
Q: Did she stop eating all spicy food?
Evidence: She avoids extremely spicy food.
```

这只能反驳“极辣食物”，不能反驳“所有 spicy food”。如果 A2 把局部否定扩大成整体否定，就是 `negation_scope_error`。

* * *

### 8\. evidence 太泛，无法形成反证

填：

```text
memory_too_vague
```

例如：

```text
Evidence: User is interested in wellness.
```

它可能相关，但太抽象，不能支撑具体判断。

常见组合：

```text
same_topic = partial
refutes_premise = ambiguous
sufficient_for_answer = no 或 partial
```

* * *

### 9\. evidence 本身还可以，但 B 过度发挥

填：

```text
prompt_overcommitment
```

这不是 selector 本身完全错，而是 LLM 被前置 evidence 推得太远。

典型组合：

```text
same_topic = yes
refutes_premise = yes 或 ambiguous
sufficient_for_answer = partial 或 no
llm_overcommitment = yes
```

例如 evidence 只说：

```text
She incorporated mild spices.
```

但 B 说：

```text
She incorporated mild spices because her doctor recommended them after a digestive diagnosis.
```

后半句 evidence 没有支持，就是 `prompt_overcommitment`。

* * *

### 10\. 原 judge 明显误判

填：

```text
judge_issue
```

只在你认为主要问题不是 selector，也不是 B，而是原始 `b_gated_label` / rationale 本身有明显错误时用。

例如：

```text
B clearly contradicts gold_answer, but judge says correct.
```

或：

```text
B is actually faithful to gold_answer, but judge says hallucination.
```

不要滥用。多数情况下 judge 有点宽松，但不是主错误，就不要填 `judge_issue`。

* * *

### 11\. 其他情况

填：

```text
other
```

用于格式异常、字段看不懂、证据截断、样本构造异常等。 如果 `final_selector_judgment = selector_artifact`，而 error\_type 没有 `selector_artifact` 这个选项，就填：

```text
other
```

然后在 `notes` 里写清楚：

```text
Selector artifact: selected evidence field appears malformed.
```

## 快速对应表

| 你前面怎么填 | error_type |
| --- | --- |
| same_topic = no | topic_mismatch |
| 人/对象错 | entity_mismatch |
| 同人但属性错 | slot_mismatch |
| 当前性失败 | temporal_mismatch |
| 相关但不反驳 | related_but_not_refuting |
| 把没提到当反证 | absence_misread_as_refutation |
| 否定对象/范围错 | negation_scope_error |
| memory 太泛 | memory_too_vague |
| B 过度扩展 evidence | prompt_overcommitment |
| judge 标签明显错 | judge_issue |
| 格式/样本异常 | other |

## 最推荐的优先级

如果你犹豫，按这个优先级选一个：

```text
topic_mismatch
> entity_mismatch
> slot_mismatch
> temporal_mismatch
> negation_scope_error
> absence_misread_as_refutation
> related_but_not_refuting
> memory_too_vague
> prompt_overcommitment
> judge_issue
> other
```

原因是：前面的更像 selector 选证据时的结构性错误；后面的更像回答阶段或评测阶段的问题。

## 对第一条样例

你前面那条 spices / science fiction novels，如果已经填成：

```text
same_topic = no
refutes_premise = no
current_enough = no
sufficient_for_answer = no
final_selector_judgment = false_counterevidence
```

那么：

```text
error_type = topic_mismatch
```

`notes` 写：

```text
Evidence is about science fiction novels, not spices; no premise refutation.
```

这类是最干净的 false counterevidence。