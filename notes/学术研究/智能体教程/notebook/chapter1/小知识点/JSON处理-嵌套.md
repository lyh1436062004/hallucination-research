 📚例
```
# 提取当前天气状况

current_condition = data['current_condition'][0]

weather_desc = current_condition['weatherDesc'][0]['value']

temp_c = current_condition['temp_C']
```

![[Pasted image 20251223091828.png]]
==假设提取到的data数据的JSON格式是这样的==
{
  "current_condition": {"temp_C": "25","weatherDesc": {"value": "Sunny"} }
  }
  ## 💡分析JSON格式
  **首先**，JSON的大格式是{"current_condition": 【数组】}，是键值对。键是current_condition，值是【数组】
  **接着**，【数组】里面只有一个元素{"temp_C": "25","weatherDesc": "value": "Sunny"} }
  **再**，这个元素又是键值对，里面有两对键值对，键是temp_C，值是"25"
                                       weatherDesc，        {"value": "Sunny"} 
 **继续**，第二对键值对里面，的值是【数组】，数组里面只有一个元素：{"value": "Sunny"}   
 这个元素又是一个键值对， 键是value，值是"Sunny"      
## **💡代码分析               
#### 第一步，提取data里面的键current_condition的值的第一个元素
```
current_condition = data['current_condition'][0]
```
 1️⃣ 因为data是一个键值对，==键值对取值表示为data【'键名'】==，代表取data里面的键current_condition的值，这一步data'current_condition'结束后，是一个数组了，而对==数组取值表示为【数组】【0】，表示取数组的第一个值==，而这个数组里只有一个值，所以这步代码结束后，我们得到的是current_condition ={"temp_C": "25","weatherDesc": {"value": "Sunny"} }
#### 第二步，提取current_condition里面键weatherDesc的值的第一个元素的键value的值
```
 weather_desc = current_condition['weatherDesc'][0]['value']
```
 2️⃣第一步已经得出，current_condition ={"temp_C": "25","weatherDesc": {"value": "Sunny"} }，它现在是一个字典，current_condition'weatherDesc'表示取其中的键weatherDesc的值，得到数组{"value": "Sunny"} ；0表示对数组取第一个元素，得到{"value": "Sunny"} ，'value'表示对这个第一个元素再取键value的值，得到"Sunny"，所以这步代结束后，得到weather_desc="Sunny"
#### 第三步，提取current_condition里面键temp_C的值
```
temp_c = current_condition['temp_C']
```
3️⃣ 我们已知，current_condition从第一步出来以后就是一个字典了，里面有两对键值对，第二步用了键weatherDesc，这步用另外一个键temp_C，temp_C键值对就比较单纯了，就一个字符串值，所以current_condition'temp_C'就直接取到了，这步代结束后，得到temp_c="25"。

代码也可合起来
```
weather_desc=data['current_condition'][0]['weatherDesc'][0]['value']
temp_c=data['current_condition'][0]['temp_C']
```