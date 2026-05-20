## 📌 基础理解HTTP
什么是HTTP:- **H**yper**T**ext **T**ransfer **P**rotocol**超文本传输协议**
### 💡想象一下 **点外卖** 的过程：

1. **你（客户端）** 打开手机上的外卖APP（比如**浏览器**）。
    
2. **你告诉APP**：“我要一份宫保鸡丁饭，送到XX地址”（这就像你在浏览器地址栏输入 `www.某个网站.com`）。
    
3. **APP把你的要求**，整理成一个清晰的**订单**（这就是 **HTTP请求**），发送给**餐厅的厨房（服务器）**。
    
4. **厨房收到订单**，开始做饭。做好后，把饭和一张**小票**一起打包。小票上写着：“餐已做好，总计38元”（这张“小票”就是 **HTTP响应** 里的**状态码**，最常见的就是 `200 OK`，意思是“成功收到！”）。
    
5. **外卖员** 把这份打包好的餐（**网页内容**）和小票一起送回到你手里。
    
6. **你打开包装**，开始享用这顿饭（**浏览器解析内容，显示出你看到的完整网页**）
### 💡所以，HTTP 到底是什么？

它就是 **“点外卖的规则”**。

它规定了：

- **你怎么下单**（是“获取”一个网页，还是“提交”一个表单）。
    
- **订单要怎么写**（格式要规范，不然厨房看不懂）。
    
- **厨房怎么回复你**（是告诉你“好了”，还是说“这个菜卖完了【404错误】”，或者说“厨房着火了【500错误】”）。
    
###### - **外卖怎么送**（是普通送，还是加个保密袋送）。
- **HTTP**：就像你点的普通外卖。**订单小票贴在塑料袋外面**，路上谁都能看到你点了什么、送到了哪里。**不太安全。**
    
- **HTTPS**：就像**保密配送**。订单和小票都装在一个**加锁的密封袋**里，只有你和餐厅有钥匙能打开。路上的人看不到任何信息。**非常安全。**
### 💡一句话总结

**HTTP 就是让我们的电脑（手机）能从网上拿到东西（网页、图片、视频）或发出信息（登录、评论）的一套最基础、最通用的快递规则。**
## 📌 基础理解HTTP库
**HTTP 库（HTTP Library）** 是编程中用于发送和接收 HTTP 请求/响应的代码库或模块，它封装了底层的网络通信细节，让开发者能够更方便地进行网络数据交互。
### 💡核心作用
#### 1. **简化 HTTP 通信**

- 无需手动处理 TCP 套接字连接
    
- 无需手动构建 HTTP 协议报文
    
- 自动处理连接、发送、接收、断开等流程
    

#### 2. **常见功能包括：**

- 发送 GET、POST、PUT、DELETE 等请求
    
- 设置请求头（headers）
    
- 处理请求参数和请求体
    
- 管理 Cookie 和会话
    
- 处理重定向
    
- 支持 HTTPS/SSL
    
- 设置超时和重试机制
### 💡HTTP 库的主要组件：
#### 1. **客户端（Client）**

python

创建会话，保持连接和 cookies
session = requests.Session()
session.get('https://example.com')

#### 2. **请求构建器**

python

构建复杂的请求
requests.post(
    url='https://api.example.com/login',
    data={'username': 'user', 'password': 'pass'},
    headers={'User-Agent': 'MyApp/1.0'},
    timeout=10
)

#### 3. **响应处理器**

python

response = requests.get('https://api.example.com/data')
print(response.status_code)  # 状态码 200, 404, 500 等
print(response.headers)      # 响应头
print(response.text)         # 响应内容文本
print(response.json())       # 解析 JSON 响应
### 💡python常用 HTTP 库
1.requests 库（简洁易用，功能全面）
```
import requests
response = requests.get('https://api.example.com/data')
data = response.json()
```
2.httpx库（支持异步，兼容 requests）
```
import httpx

# 最简单的 GET 请求
response = httpx.get("https://httpbin.org/get")
print("状态码:", response.status_code)  # 200
print("网页内容:", response.text[:100])  # 前100个字符
print("JSON数据:", response.json())  # 如果是JSON格式
```
