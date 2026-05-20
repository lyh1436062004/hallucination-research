This section explores the causes of knowledge forgetting in neural networks through theoretical analysis, providing theoretical support for the FUSED algorithm proposed in this paper.
本节通过理论分析探讨神经网络知识遗忘的原因，为本文提出的 FUSED 算法提供理论支持。

Assume that we have two tasks denoted as $T_1$ and $T_2$, each tasks have an input space $X$ and an output space $Y$. The parameterized model is represented as a mapping $f(\theta):X\rightarrow Y$, $\theta$ denotes parameters of the neural network. For each tasks, we use a loss function $L_{T}(\theta)$ to measure the perfomance of the model.
假设有两个任务，分别为 $T_1$ 和 $T_2$，每个任务都有一个输入空间 $X$ 和一个输出空间 $Y$。参数化模型表示为映射 $f(\theta):X\rightarrow Y$，$\theta$ 表示神经网络的参数。对于每个任务，我们使用损失函数 $L_{T}(\theta)$ 来衡量模型的性能。

Assume that the model firstly learns on task $T_1$, and finds the best parameters $\theta_1^*$:
假设模型首先在任务$T_1$上进行学习，并得到优化参数$\theta_1^*$，与最小值存在$\epsilon_1$的差距，$\epsilon_1$为任意小正数：
$$
\theta_1^*=\arg \min_{\theta}(L_{T_1}(\theta)+\epsilon_1),~\epsilon_1\gt0.
$$
Secondly, the model needs to learn new task $T_2$. We assumed the best parameter on task $T_2$ are parameters $\theta_2^*$:
其次，模型需要学习新任务 $T_2$。我们假设在任务 $T_2$上进行学习，得到优化参数 $\theta_2^*$，与最小值存在$\epsilon_2$的差距，$\epsilon_2$为任意小正数：
$$
\theta_2^*=\arg\min_{\theta}(L_{T_2}(\theta)+\epsilon_2),~\epsilon_2\gt0.
$$
Assume that the loss function $L_T(\theta)$ is continuous and differentiable with respect to the parameters $\theta$.
Near the optimal parameters $\theta_1^*$, the loss function $L_{T_1}(\theta)$ can be approximated using a first-order Taylor expansion.
假设损失函数 $L_T(\theta)$ 相对于参数 $\theta$ 是连续可微的。在最优参数 $\theta_1^*$ 附近，损失函数 $L_{T_1}(\theta)$ 可以用一阶泰勒展开来近似。
The cosine similarity function $\Phi(\theta,T_1,T_2)$ reflects the similarity between the gradients of the two tasks.
Consider the first-order Taylor expansion of the loss function $L_{T_1}(\theta)$ for the old task $T_1$ at the optimal parameters $\theta_1^*$:
余弦相似度函数 $\Phi(\theta,T_1,T_2)$ 反映了两个任务的梯度的相似度。
由NTK理论，我们可以得到无限宽神经网络可以被初始化时网络输出在参数的一阶泰勒展开时的线性化模型很好的描述。虽然上述理论结果仅在无限宽极限下是精确的，但【Wide Neural Networks of Any Depth Evolve as Linear Models Under Gradient Descent】实验发现，即使在有限的实际规模网络中，原始网络的预测与线性化模型的预测之间也有很好的经验一致性。
考虑在最优参数 $\theta_1^*$ 时，旧任务 $T_1$ 的损失函数 $L_{T_1}(\theta)$ 的一阶泰勒展开，其中$\nabla_{\theta}L_{T_1}(\theta_1^*)\neq\mathbf{0}$：
$$
L_{T_1}(\theta)\approx L_{T_1}(\theta_1^*)+\nabla_{\theta}L_{T_1}(\theta_1^*)^{\mathrm{T}}\cdot(\theta-\theta_1^*),
$$
Now, we substitute the optimal parameters $\theta_2^*$ of the new task $T_2$ into the above approximation to estimate the loss of the old task under the new parameters:
现在，我们将新任务 $T_2$ 的最优参数 $\theta_2^*$ 代入上述近似值，以估计新参数下旧任务的损失：
$$
L_{T_1}(\theta_2^*)\approx L_{T_1}(\theta_1^*)+\nabla_\theta L_{T_1}(\theta_1^*)^{\mathrm{T}}\cdot(\theta_2^*-\theta_1^*).
$$
性能下降$\Delta L_{T_1}$定义为：
$$
\Delta L_{T_1}=L_{T_1}(\theta_2^*)-L_{T_1}(\theta_1^*),
$$
根据泰勒展开，我们有：
$$
\Delta L_{T_1}\approx\nabla_\theta L_{T_1}(\theta_1^*)^{\mathrm{T}}\cdot(\theta_2^*-\theta_1^*).
$$
定义任务差异$\Phi(\theta,T_1,T_2)$为两个任务梯度之间的余弦相似性：
$$
\Phi(\theta,T_1,T_2)=\cos(\nabla_\theta L_{T_1}(\theta),\nabla_\theta L_{T_2}(\theta)).
$$
在最优参数$\theta_1^*$处，我们有：
$$
\Phi(\theta_1^*,T_1,T_2)=\cos(\nabla_\theta L_{T_1}(\theta_1^*),\nabla_\theta L_{T_2}(\theta_1^*))=\frac{\nabla_\theta L_{T_1}(\theta_1^*)^{\mathrm{T}}\cdot\nabla_\theta L_{T_2}(\theta_1^*)}{||\nabla_\theta L_{T_1}(\theta_1^*)||\cdot||\nabla_\theta L_{T_2}(\theta_1^*)||}.
$$
由于参数$\theta$的变化方向受新任务$T_2$的梯度影响，即：
$$
\theta_2^*-\theta_1^*=-\eta \nabla_\theta L_{T_2}(\theta_1^*),
$$
其中$\eta$代表学习率。
带入性能下降近似式中，可以得到：
$$
\begin{array}{}
\Delta L_{T_1}\approx\nabla_\theta L_{T_1}(\theta_1^*)^{\mathrm{T}}\cdot(\theta_2^*-\theta_1^*)
=-\eta \nabla_\theta L_{T_1}(\theta_1^*)^{\mathrm{T}}\cdot \nabla_\theta L_{T_2}(\theta_1^*)\newline=-\eta||\nabla_\theta L_{T_1}(\theta_1^*)||\cdot||\nabla_\theta L_{T_2}(\theta_1^*)||\cdot\Phi(\theta_1^*,T_1,T_2)
\end{array}
$$
当损失函数在任务$T_1$和任务$T_2$处梯度的余弦相似度大于$0$时，旧任务的性能下降为负，即任务$T_2$与$T_1$有较强相似性时，新任务的学习可以帮助降低旧任务的损失值；当损失函数在任务$T_1$和任务$T_2$处的梯度正交时，旧任务的性能下降为$0$，即任务$T_2$与$T_1$无关时，新任务的学习不会影响旧任务的损失值；当损失函数在任务$T_1$和任务$T_2$处梯度的余弦相似度小于$0$时，旧任务的性能下降大于$0$，即先后学习的任务知识相反时，新知识的学习会覆盖模型掌握的旧知识。
假设对部分层的部分参数进行更新，即：
$$
\begin{array}{l}
\theta_2^*-\theta_1^*=-\eta\cdot \mathbf{v}\circ\nabla_\theta L_{T_2}(\theta_1^*)),\{\mathbf{v}\in\{0,1\}^n,P(v_i=1)=p\}.
\end{array}
$$
$\mathbf{v}$表示$n$维$\{0,1\}$向量，且每个元素都以概率$p$赋值为$1$。
$$
\begin{array}{l}
\Delta L_{T_1}\approx\nabla_\theta L_{T_1}(\theta_1^*)^{\mathrm{T}}\cdot(\theta_2^*-\theta_1^*) \\
=-\eta \nabla_\theta L_{T_1}(\theta_1^*)^{\mathrm{T}}\cdot (\mathbf{v}\circ\nabla_\theta L_{T_2}(\theta_1^*)) \\
=-\eta \cdot(\mathbf{v}\circ(\nabla_\theta L_{T_1}(\theta_1^*)\circ\nabla_\theta L_{T_2}(\theta_1^*)))^{\mathrm{T}}\cdot\mathbf{1} \\
=-\eta\cdot\sum_{i=1}^np\times a_i\times b_i\\
=-\eta \cdot np\cdot(\nabla_\theta L_{T_1}(\theta_1^*)^{\mathrm{T}}\cdot\nabla_\theta L_{T_2}(\theta_1^*))
\\
=-\eta\cdot np\cdot||\nabla_\theta L_{T_1}(\theta_1^*)||\cdot||\nabla_\theta L_{T_2}(\theta_1^*)||\cdot\Phi(\theta_1^*,T_1,T_2)
\end{array}
$$
