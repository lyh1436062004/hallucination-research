# 12:00 MemOS 服务启动记录

日期：2026-05-23  
执行者：Codex  
状态：只做服务准备检查，不阻塞离线 mini-eval 主线。

## 1. HaluMem README 中找到的信息

HaluMem repo 的评测 README 只给出了 MemOS adapter 和环境变量说明，没有在本仓库内提供 MemOS 服务启动脚本。

相关文件：

```text
D:\幻觉\github\HaluMem\eval\README.md
D:\幻觉\github\HaluMem\eval\eval_memos.py
```

确认到的配置项：

```text
MEMOS_KEY="Token mpg-xxxxx"
MEMOS_URL="http://127.0.0.1:8001"
MEMOS_ONLINE_URL="https://memos.memtensor.cn/api/openmem/v1"
```

`eval_memos.py` 实际调用：

```text
POST {MEMOS_URL}/product/add
POST {MEMOS_URL}/product/search
```

## 2. 端口检查

检查命令：

```powershell
Test-NetConnection -ComputerName 127.0.0.1 -Port 8001 -InformationLevel Quiet
Test-NetConnection -ComputerName 127.0.0.1 -Port 8002 -InformationLevel Quiet
```

结果：

```text
127.0.0.1:8001=False
127.0.0.1:8002=False
```

结论：

- 当前本地 MemOS 服务未启动。
- 当前 Memobase 示例 DB 端口也未启动。

## 3. 最小 add/search 验证状态

未执行 `/product/add` 和 `/product/search` 请求。

原因：

```text
127.0.0.1:8001 未开放，请求必然失败。
```

## 4. 后续需要补的动作

如果要走真实在线 `eval_memos.py`，下一步需要：

1. 获取或确认 MemOS 本地服务启动方式；
2. 启动服务并确认 `127.0.0.1:8001=True`；
3. 使用 `eval\.env` 中的 `MEMOS_KEY` 和 `MEMOS_URL`；
4. 先发最小 `/product/add`；
5. 再发最小 `/product/search`；
6. 确认返回结构包含：

```text
data.text_mem[0].memories[*].memory
data.pref_mem[0].memories[*].memory
data.pref_string
```

## 5. 当前执行判断

按照指挥官命令，今天主线继续放在：

```text
A2 离线 mini-eval 表 + 规则修正记录 + eval_memos patch 方案
```

MemOS 服务准备作为副线记录，不阻塞主交付。
