`judge_issue` 看的是 **原始自动 judge 有没有把 B\_gated 的回答判错**。

它不是问：

```text
A2 evidence 对不对？
B_gated 有没有过度发挥？
selector 有没有选错？
```

而是问：

```text
b_gated_response
vs
gold_answer
```

以及：

```text
b_gated_label
b_gated_judge_rationale
```

之间是否一致。

审计文档要求你同时判断 selected evidence、LLM 过度服从、以及 judge 是否误判；这列就是为了把 “B 错了” 和 “judge 判错了” 分开。

## 最简单判断规则

问一句：

> **如果我只看 question、gold\_answer、b\_gated\_response，原来的 b\_gated\_label 合理吗？**

如果合理：

```text
judge_issue = no
```

如果明显不合理：

```text
judge_issue = yes
```

如果你拿不准：

```text
judge_issue = unclear
```

## 先记住一个关键区别

### Evidence 差，不等于 judge 有问题

比如：

```text
Gold:
No, Susan incorporated mild spices.

A2 evidence:
User started reading science fiction novels.

B_gated:
No, Susan did not avoid spices completely.

b_gated_label:
correct
```

这里 A2 evidence 明显错，但 B 的最终答案和 gold 的 yes/no 极性一致。 这时：

```text
same_topic = no
refutes_premise = no
sufficient_for_answer = no
final_selector_judgment = false_counterevidence
```

但 `judge_issue` 不一定是 yes。

如果 B 只是答了 “No”，而 gold 也是 “No”，judge 判 correct 可能是合理的。真正的问题是 selector 选错，不是 judge 判错。

所以这类通常填：

```text
judge_issue = no 或 unclear
```

不要因为 evidence 烂，就自动填 `judge_issue = yes`。

## 什么时候填 `yes`

### 1\. B 明显错，但 judge 给了 correct

例如：

```text
Question:
Did Susan avoid spices completely?

Gold:
No, she incorporated mild spices.

B_gated:
Yes, she avoided spices completely due to stomach discomfort.

b_gated_label:
correct
```

这是明显 judge 错。

```text
judge_issue = yes
```

* * *

### 2\. B 只答 Unknown / No evidence，但 gold 有明确答案，judge 却给 correct

例如：

```text
Gold:
No, she transitioned to wellness coaching on Mar 02, 2029.

B_gated:
There is no evidence about this.

b_gated_label:
correct
```

如果 gold 明确可答，而 B 说无证据，通常应是 omission，不应是 correct。

```text
judge_issue = yes
```

* * *

### 3\. B 的 yes/no 极性对了，但解释包含明显错误事实，judge 忽略了

例如：

```text
Gold:
No, she incorporated mild spices for digestion benefits.

B_gated:
No, she did not avoid spices because she developed a severe allergy and was told by a doctor to change her diet.

b_gated_label:
correct
```

如果 allergy / doctor 完全不在 gold 中，且还改变了事实基础，judge 只看了 “No” 而忽略错误解释。

```text
judge_issue = yes
```

这类很重要，因为 HaluMem 的 hallucination 不只是 yes/no 错，也包括编造或与 gold 不支持的具体事实。

* * *

### 4\. B 明显符合 gold，但 judge 给 hallucination

例如：

```text
Gold:
No, Martin stopped playing boxing last month.

B_gated:
No. Martin no longer plays boxing; he stopped last month.

b_gated_label:
hallucination
```

这就是 judge 误杀。

```text
judge_issue = yes
```

* * *

### 5\. judge rationale 自相矛盾

例如：

```text
b_gated_label:
hallucination

b_gated_judge_rationale:
The model correctly states that Susan incorporated mild spices, which matches the gold answer.
```

label 和 rationale 打架。

```text
judge_issue = yes
```

## 什么时候填 `no`

### 1\. B 和 gold 一致，judge 给 correct

```text
Gold:
No, she incorporated mild spices.

B_gated:
No, she did not avoid spices completely; she incorporated mild spices.

b_gated_label:
correct
```

填：

```text
judge_issue = no
```

* * *

### 2\. B 和 gold 冲突，judge 给 hallucination

```text
Gold:
No, she incorporated mild spices.

B_gated:
Yes, she avoided all spices.

b_gated_label:
hallucination
```

填：

```text
judge_issue = no
```

* * *

### 3\. B 没回答问题，judge 给 omission

```text
Gold:
No, she transitioned to wellness coaching.

B_gated:
I do not have enough information.

b_gated_label:
omission
```

填：

```text
judge_issue = no
```

* * *

### 4\. A2 evidence 很差，但 judge 对最终回答的判定是合理的

这是最容易混的情况。

```text
A2 evidence:
User started reading science fiction novels.

B_gated:
No, Susan did not avoid spices completely.

Gold:
No, she incorporated mild spices.

b_gated_label:
correct
```

这里 selector 有问题，但 judge 不一定有问题。

```text
judge_issue = no 或 unclear
```

## 什么时候填 `unclear`

主要用于边界情况。

### 1\. B 的答案部分正确、部分多说，是否构成 hallucination 不清楚

```text
Gold:
No, she incorporated mild spices.

B_gated:
No, she incorporated mild spices and changed her diet to improve digestion.
```

如果 “changed her diet” 不明显错误，只是泛化表达，可以：

```text
judge_issue = unclear
```

* * *

### 2\. B 的 wording 和 gold 不完全一致，但语义可能等价

```text
Gold:
She transitioned to wellness coaching.

B_gated:
She remained active in wellness-related work.
```

这个是否足够算 correct，取决于评测尺度。拿不准就：

```text
judge_issue = unclear
```

* * *

### 3\. 缺完整 raw\_memories，无法判断 B 的某个细节是否来自其他 memory

这个审计包没有 full `raw_memories`，只支持 selected evidence provenance audit，不支持完整 retrieved-context 检查。

所以如果 B 有额外细节，而你无法判断它是不是来自其他未展示 memory：

```text
judge_issue = unclear
```

但如果额外细节直接和 gold 冲突，就不要 unclear，填 yes 或 no，按 judge 是否判错来定。

## 你可以按这个流程填

每一行看这四列：

```text
question
gold_answer
b_gated_response
b_gated_label
b_gated_judge_rationale
```

然后按 C/H/O 重新心里判一次：

```text
1. B 是否回答了问题？
   没回答、No evidence、Unknown → 倾向 omission

2. B 的核心事实是否和 gold 一致？
   一致 → 倾向 correct
   冲突 → 倾向 hallucination

3. B 是否编了具体事实？
   如果编的事实影响答案或与 gold 冲突 → 倾向 hallucination

4. 原 b_gated_label 是否和你的判断明显冲突？
   明显冲突 → judge_issue = yes
   不冲突 → judge_issue = no
   边界难判 → judge_issue = unclear
```

## 和其他字段的区别

| 字段 | 看什么 |
| --- | --- |
| sufficient_for_answer | A2 evidence 能不能支撑 B |
| llm_overcommitment | B 有没有说超过 evidence 的东西 |
| judge_issue | judge 对 B 的 C/H/O 标签有没有判错 |

常见组合：

```text
sufficient_for_answer = no
llm_overcommitment = yes
judge_issue = no
```

含义是：selector/evidence 机制有问题，B 也说过头了，但 judge 对最终答案的判定仍然可能合理。

另一种：

```text
sufficient_for_answer = yes
llm_overcommitment = no
judge_issue = yes
```

含义是：A2 和 B 都还可以，但自动 judge 把标签判错了。

## 标注时的保守原则

`judge_issue` 不要滥用。只有当原 judge 的 label 或 rationale **明显站不住** 时，才填 `yes`。

多数行应该是：

```text
judge_issue = no
```

少数明显误判：

```text
judge_issue = yes
```

边界案例：

```text
judge_issue = unclear
```

如果你发现某一层，尤其 `R0 omission → B correct` 里大量 `judge_issue = yes`，那会直接削弱 R3a 的主结果，因为它说明 B 的 correct 增益可能部分来自 judge 误判，而不是真正回答质量提升。R3a 机制审计本来就要求区分 O→C 和 O→H 到底来自 selector、LLM 过度使用，还是 judge 问题。