![[Pasted image 20251223150317.png]]
## **📌 简单理解**
**就像整理笔记**
```
# 准备一个空笔记本
formatted_results = []  # ← 新笔记本

# 把每个搜索结果抄到笔记本上
for result in response.get("results", []):  # 遍历每份资料
    # 整理成"标题: 内容"的格式
    formatted_results.append(f"- {result['title']}: {result['content']}")
    # ↑ 在笔记本上记一条
```
## **📌 分步详解**
1.**准备一个空的results框架**
```
formatted_results = []
```

2.**遍历每一条搜索结果**
```
for result in response.get("results", []):
```
![[Pasted image 20251223150832.png]]
for循环会第一次取第一个字典。第二次取第二个字典
每次循环：result = 当前这条搜索结果
3.**获取每条结果的标题和内容**
```
{result['title']}: {result['content']}
```
以第2点的假设为例，第一次循环：result['title']=“故宫介绍”，{result['content']}=“故宫是明清两代的皇宫”
4.**格式化字符串**
```
f"- {result['title']}: {result['content']}"

```
结果："- 故宫介绍: 故宫是明清两代的皇宫..."

#### 5.**添加到列表中**`**
```
.append()
```

```
formatted_results = []  # 空的
formatted_results.append("第一条笔记")  # → ["第一条笔记"]
formatted_results.append("第二条笔记")  # → ["第一条笔记", "第二条笔记"]
```
## **📌 最后结果**
**最后formatted_results变成：**
![[Pasted image 20251223155202.png]]
