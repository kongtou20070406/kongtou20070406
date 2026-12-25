[English](README.md) · 简体中文

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/hero-light.svg">
    <img src="assets/hero-light.svg" alt="Kongtou — 无时钟循环语言模型、形式化动力学与零 GPU 性能建模" width="100%">
  </picture>
</p>

聚焦**无时钟循环语言模型**、**可形式化验证的状态空间动力学**与**零 GPU 底层性能建模**——做轻量、可证伪的研究系统，让理论边界、机器证明与硬件代价始终咬合。

## 研究方向

- **无时钟循环推理（Clock-Free Looped Recurrence）** — 消除权重共享循环 Transformer 中的隐式步数时钟、残差范数漂移与注意力测度跳变，使浅深度训练（T ≤ 4）的模型在恒定 KV 显存下稳定外推至极深测试时迭代。
- **二维状态传播与形式化稳定性（2D State Propagation & Formal Stability）** — 用同步 2D 邻域状态空间循环替代依赖扫描顺序的 1D 序列扫描，并以 **Lean 4** 机器证明锁定收缩性与步数无关稳定界。
- **静态性能建模与科研工程闭环（Analytical GPU Systems & Research Tooling）** — 在消耗 GPU 算力前，于纯 CPU 上解析评估 Roofline 瓶颈、排布/分块调度与算子代价，并配合确定性门禁的多智能体研究工作流保障实验可复现。

## 核心项目

| 项目 | 方向 | 简介 |
| :--- | :--- | :--- |
| **[FERN-Looped-LM](https://github.com/kongtou20070406/FERN-Looped-LM)** | Looped LM · 预印本 | 无隐式时钟的固定证据循环网络（50M / 125M）：仅在 T ≤ 4 下训练即可平稳外推至 T = 32,768（恒定 21.5 MB KV 显存），并支持零参数无空洞早退，削减 38.1% Core 计算量。 |
| **[Beyond-Sequential-Scanning](https://github.com/kongtou20070406/Beyond-Sequential-Scanning)** | 2D SSM · Lean 4 | 面向图像复原的邻域状态交互（NSI）：采用增益受限（ρ = 0.95）的同步 2D 耦合 2×2 旋转–缩放转移，收缩性与状态界经 Lean 4 形式化验证。 |
| **[proofline](https://github.com/kongtou20070406/proofline)** | C++23 / Python · Roofline | 面向 PyTorch、Hugging Face、GGUF 与 ONNX 的零 GPU 解析剖析器与底层优化规划器，覆盖排布、分块、CuTe swizzle、PTX/ptxas 审计、可编辑算子生成与 agent 技能。 |
| **[research-direction-selector](https://github.com/kongtou20070406/research-direction-selector)** | Python · 科研工作流 | 面向科学研究的低摩擦智能体工作流：接管文献核查、假设驱动边界管理与代码/理论/LaTeX 确定性门禁，把精力留给问题与实验本身。 |

## 活跃与语言概览

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/stats-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/stats-light.svg">
    <img src="assets/stats-light.svg" alt="GitHub 公开原创仓库语言占比与近 16 周活跃度概览" width="100%">
  </picture>
</p>
