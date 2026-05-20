## if + get 的妙用
例
![[Pasted image 20251223144015.png]]
![[Pasted image 20251223144046.png]]
==**response.get("answer")**==就是说如果有，返回“背景晴天推荐故宫”
                         如果没，返回none，不会报错
   所以， **`if response.get("answer"):`** **"如果包裹里有'answer'，而且它不是空的..."**
        **`return response["answer"]`**  **"那就直接把这个'answer'拿出来给用户"**


#### **💡这么写的好处
其实也可以直接写**`return response["answer"]，但如果response里没有answer,代码会崩溃
