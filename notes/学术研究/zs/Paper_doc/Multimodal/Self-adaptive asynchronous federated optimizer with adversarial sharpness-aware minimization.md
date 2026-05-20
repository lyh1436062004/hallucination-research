Zhang, X., Wang, J., Bao, W., Xiao, W., Zhang, Y., & Liu, L. (2024). Self-adaptive asynchronous federated optimizer with adversarial sharpness-aware minimization. _Future Generation Computer Systems_, _161_, 638–654. [https://doi.org/10.1016/j.future.2024.07.045](https://doi.org/10.1016/j.future.2024.07.045)
### What is sharpness-aware minimization?
Kleiner, A., & Mobahi, H. (2021). _SHARPNESS-AWARE MINIMIZATION FOR EFFICIENTLY IMPROVING GENERALIZATION_.
#### Abstract
Today's heavily overparameterized model.
Motivated by connecting the ==geometry of the loss landscape and generalization==, the novel, effective procedure for instead ==simultaneously minimizing **loss value** and **loss sharpness**==. SAM seeks parameters that lie in neighborhoods having uniformly low loss; this formulation results in a **min-max optimization problem** on which gradient descent can be performed efficiently. We present empirical results showing that SAM **improves model generalization** across a variety of benchmark datasets and models, yielding novel state-of-the-art performance for several. Additionally, we find that SAM **==natively provides robustness to label noise==** on par with that provided by state-of-the-art procedures that specifically target learning with noisy labels.
#### 1.Introduction
Simply minimizing commonly used loss functions on the training set is typically not sufficient to achieve satisfactory generalization. Understanding the optimizer's relationship to model generalization remains *nascent*(新生的). Relatedly, a panoply of methods for modifying the training  process have been proposed.
The connection between the geometry of the loss landscape-in particular, the flatness of minima-and generalization has been studied extensively from both theoretical and empirical perspectives.
SAM functions by seeking parameters that lie in neighborhoods having uniformly low loss value(rather than parameters that only themselves have low loss value), and can be implemented efficiently and easily.
#### 2.Sharpness-Aware Minimization(SAM)
详细推导参见[SAM解析：Sharpness-Aware Minimization for Efficiently Improving Generalization-CSDN博客](https://blog.csdn.net/qq_40744423/article/details/121570423)
$$
\nabla_{\pmb{w}}L^{SAM}_{\mathcal{S}}(w)\approx\nabla_{\pmb{w}}L_{\mathcal{S}}(w)|_{\pmb{w}+\hat{\epsilon}(\pmb{w})}
$$

# Abstract
