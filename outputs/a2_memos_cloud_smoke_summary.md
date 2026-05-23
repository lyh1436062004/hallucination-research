# MemOS Cloud Smoke Summary

## 1. add 成功数 / 失败数

| metric | value |
|---|---|
| add 成功 | 20 |
| add 失败 | 0 |
| add 成功率 | 100% |

## 2. search 成功数 / 失败数

| metric | value |
|---|---|
| search 成功 | 20 |
| search 失败 | 0 |
| search 成功率 | 100% |

## 3. search retry 次数分布

Cloud add 返回 task_id 后 search 立即可检索到 memory，未触发 retry 逻辑。

| metric | value |
|---|---|
| retry 触发次数 | 0 |
| retry 成功率 | N/A |

## 4. 平均 retrieved memory 数

| metric | value |
|---|---|
| 平均 | 8.3 |
| 最小 | 1 |
| 最大 | 12 |

## 5. raw_context 平均 token 数

| metric | value |
|---|---|
| 平均字符数 | 2938 |

## 6. a2_context 平均 token 数

| metric | value |
|---|---|
| 平均字符数 | 2606 |

## 7. A2 allowed / blocked / counterevidence 平均数

| metric | value |
|---|---|
| avg allowed | 2.9 |
| avg blocked | 5.4 |
| avg counterevidence | 0.1 |

## 8. raw_answer 非空率

| metric | value |
|---|---|
| 非空 | 20/20 |
| 非空率 | 100% |

## 9. a2_answer 非空率

| metric | value |
|---|---|
| 非空 | 20/20 |
| 非空率 | 100% |

## 10. 失败样例

无失败样例。

## 验收结论

| 标准 | 要求 | 实际 | 状态 |
|---|---|---|---|
| add 成功率 | 100% | 100% | ✅ |
| search 成功率 | 100% | 100% | ✅ |
| retrieved_memories 平均数 | > 0 | 8.3 | ✅ |
| raw_answer 非空率 | > 90% | 100% | ✅ |
| a2_answer 非空率 | > 90% | 100% | ✅ |

**全部达标，smoke 通过。**
