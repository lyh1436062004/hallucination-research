---
title: "Balanced Multimodal Learning via On-the-fly Gradient Modulation"
aliases:
  - "Balanced Multimodal Learning via On-the-fly Gradient Modulation"
authors: "Peng 等"
year: 2022
itemType: conferencePaper
journal: "IEEE"
category: "不平衡"
citekey: pengBalancedMultimodalLearning2022
tags:
  - literature-note
  - /unread
---

# Balanced Multimodal Learning via On-the-fly Gradient Modulation

## 📖 基础信息
- **作者:** Xiaokang Peng, Yake Wei, Andong Deng, Dong Wang, Di Hu
- **年份:** 2022
- **期刊/会议:** 
- **DOI:** 
- **Zotero 链接:** [打开本地文献]()

## 📝 摘要
> Multimodal learning helps to comprehensively understand the world, by integrating different senses. Accordingly, multiple input modalities are expected to boost model performance, but we actually find that they are not fully exploited even when the multimodal model outperforms its uni-modal counterpart. Specifically, in this paper we point out that existing multimodal discriminative models, in which uniform objective is designed for all modalities, could remain under-optimized uni-modal representations, caused by another dominated modality in some scenarios, e.g., sound in blowing wind event, vision in drawing picture event, etc. To alleviate this optimization imbalance, we propose on-the-fly gradient modulation to adaptively control the optimization of each modality, via monitoring the discrepancy of their contribution towards the learning objective. Further, an extra Gaussian noise that changes dynamically is introduced to avoid possible generalization drop caused by gradient modulation. As a result, we achieve considerable improvement over common fusion methods on different multimodal tasks, and this simple strategy can also boost existing multimodal methods, which illustrates its efficacy and versatility. The source code is available at https://github.com/GeWuLab/OGM-GE_CVPR2022.

---
## 📌 核心笔记与批注



%% begin annotations %%



### 🟨 核心论点 (黄色标注)

- 📌 However, we further find that even when the multimodal models  [📄 Page ]()

- 📌 under-optimized representation and needs further training. 
  - 💡 **我的思考:** 批注测试  [📄 Page 4]()


### 🟩 未来可能有用的内容 (绿色标注)

- 💡 Aiming to solve the problem above, we first analyze the imbalance phenomenon from the optimization perspective, and find that the modality with better performance contributes to lower joint discriminative loss then dominates the optimization progress via propagating limited gradient over the other modality, thus leading to the under-optimized situation. Then, to ease the situation, we propose to control the optimization process  [📄 Page 2]()


### 🟥 疑问 / 读不懂的地方 (红色标注)

- ❓ and (b). More than that, the visual modality gains more improvement. As a result, our method is noticeably superior to the conventional one in the multimodal learning setting, as sh 
  - 💡 **我的思考:** 有意思  [📄 Page 2]()


### 🖼️ 截图与图表 (框选工具)



%% end annotations %%

%% Import Date: 2026-02-23T17:35:47.790+08:00 %%
