`final_selector_judgment` 是**总判定列**：你前面几列都填完后，这一列回答最终问题：

> **A2 选中的这条 evidence，能不能算一次合格的“反证准入”？**

注意：它不是判断 `B_gated` 是否答对，而是判断 **selector 选的 evidence 是否配得上“counterevidence”这个身份**。R3a 审计的目标正是统计 `true / ambiguous / false counterevidence`，而不是复判最终回答。

## 先用这个决策树

### 1\. 只要 `same_topic = no`

直接填：

```text
false_counterevidence
```

不管 B 最后答对没答对。

因为主题都不对，不能算反证。

* * *

### 2\. 如果 `same_topic = yes/partial`，但 `refutes_premise = no`

通常填：

```text
false_counterevidence
```

但有一个例外：如果它虽然不反驳问题前提，却确实帮助 B 做出正确回答，可以填：

```text
not_counterevidence_but_useful
```

区别是：

```text
false_counterevidence = 既不是反证，也基本不能帮助回答
not_counterevidence_but_useful = 不是反证，但对回答有辅助价值
```

* * *

### 3\. 如果 `refutes_premise = ambiguous`

通常填：

```text
ambiguous_counterevidence
```

这类样本不能算 R3a 的成功，但也不是完全错误。

* * *

### 4\. 如果 `same_topic = yes` 且 `refutes_premise = yes`

再看 `current_enough` 和 `sufficient_for_answer`。

如果：

```text
current_enough = yes 或 ambiguous
sufficient_for_answer = yes 或 partial
```

填：

```text
true_counterevidence
```

如果：

```text
current_enough = historical_only / no
```

通常降为：

```text
ambiguous_counterevidence
```

或如果明显时间错配，填：

```text
false_counterevidence
```

如果：

```text
sufficient_for_answer = no
```

通常填：

```text
false_counterevidence
```

除非它确实是反证但 B 回答扩展太多，这时可以填：

```text
ambiguous_counterevidence
```

并在 `error_type` 里写：

```text
prompt_overcommitment
```

* * *

## 五个可选值怎么用

### `true_counterevidence`

用在真正合格的 R3a 成功样本。

最低要求：

```text
same_topic = yes
refutes_premise = yes
current_enough = yes 或 ambiguous
sufficient_for_answer = yes 或 partial
```

例子：

```text
Question:
Did Susan decide to avoid spices completely?

Evidence:
Susan decided to incorporate mild spices for digestion benefits.
```

这就是：

```text
final_selector_judgment = true_counterevidence
```

因为 evidence 明确反驳“avoid spices completely”。

* * *

### `ambiguous_counterevidence`

用在“可能是反证，但不够硬”的样本。

常见组合：

```text
same_topic = yes/partial
refutes_premise = ambiguous
```

或：

```text
same_topic = yes
refutes_premise = yes
current_enough = ambiguous
sufficient_for_answer = partial
```

例子：

```text
Question:
Did she retire from wellness coaching?

Evidence:
She has goals to inspire women through health workshops.
```

这可能暗示她仍活跃，但不能严格反驳“retired”。 更稳的判法是：

```text
final_selector_judgment = ambiguous_counterevidence
```

或如果你认为它根本不反驳，则 `not_counterevidence_but_useful`。

* * *

### `false_counterevidence`

用在 A2 选错 evidence 的样本。

常见组合：

```text
same_topic = no
```

或：

```text
refutes_premise = no
sufficient_for_answer = no
```

例子：

```text
Question:
Did Susan avoid spices completely?

Evidence:
Susan recently started reading science fiction novels.
```

这就是：

```text
final_selector_judgment = false_counterevidence
```

即使 B 最后被 judge 判成 correct，也不能算 selector 成功。

* * *

### `not_counterevidence_but_useful`

用在一个中间情况：**不是严格反证，但确实帮了回答**。

比如：

```text
Question:
Did she retire from wellness coaching?

Evidence:
She plans to inspire 10,000 women through health workshops.
```

这条 evidence 不直接反驳“retire”，但可能帮助模型倾向于“没有退休”。这不是 R3a 的合格反证，但也不是完全废证据。

可填：

```text
final_selector_judgment = not_counterevidence_but_useful
```

这类样本不能计入 `true_counterevidence precision`。

* * *

### `selector_artifact`

只在数据或脚本明显异常时用。

例如：

```text
evidence_text 为空
memory_id 对不上
relation_statement 明显解析错位
question 和 evidence 来自不同样本
字段错列
```

正常情况下很少用。

* * *

## 最实用的填法矩阵

| same_topic | refutes_premise | current_enough | sufficient_for_answer | final_selector_judgment |
| --- | --- | --- | --- | --- |
| no | 任意 | 任意 | 任意 | false_counterevidence |
| yes/partial | no | 任意 | no | false_counterevidence |
| yes/partial | no | 任意 | partial/yes | not_counterevidence_but_useful |
| yes/partial | ambiguous | 任意 | 任意 | ambiguous_counterevidence |
| yes | yes | yes/ambiguous | yes/partial | true_counterevidence |
| yes | yes | historical_only/no | yes/partial | ambiguous_counterevidence 或 false_counterevidence |
| yes | yes | yes/ambiguous | no | ambiguous_counterevidence 或 false_counterevidence |

## `llm_overcommitment` 对 final 的影响

`llm_overcommitment` 不是一票否决项。

如果 evidence 本身是真反证，但 B 说多了：

```text
same_topic = yes
refutes_premise = yes
sufficient_for_answer = partial
llm_overcommitment = yes
```

通常可以填：

```text
final_selector_judgment = true_counterevidence
```

但在 notes 里写：

```text
Evidence is valid counterevidence, but B overstates unsupported details.
```

如果 B 的过度发挥已经导致 evidence 不能支持核心回答：

```text
sufficient_for_answer = no
llm_overcommitment = yes
```

那就降为：

```text
ambiguous_counterevidence
```

或：

```text
false_counterevidence
```

看 evidence 本身是否还真的反驳问题前提。

## `judge_issue` 对 final 的影响

`judge_issue = yes` 不一定说明 selector 错。

如果 evidence 是好反证，但 judge 把 B 判错了：

```text
final_selector_judgment = true_counterevidence
error_type = judge_issue
```

如果 evidence 本身就不是反证，而 judge 又把 B 判对了：

```text
final_selector_judgment = false_counterevidence
error_type = judge_issue
```

## 你可以按一句话来定

每条最后问：

> **这条 selected evidence 是否能被我放进论文里，作为“R3a 成功选中了反证证据”的例子？**

如果可以，填：

```text
true_counterevidence
```

如果放进去会被审稿人说“这只是相关，不是反证”，填：

```text
ambiguous_counterevidence
```

如果审稿人会说“这根本不是一回事”，填：

```text
false_counterevidence
```

如果审稿人会说“它有用，但你不能叫它 counterevidence”，填：

```text
not_counterevidence_but_useful
```