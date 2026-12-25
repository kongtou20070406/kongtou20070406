English · [简体中文](README.zh-CN.md)

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/hero-light.svg">
    <img src="assets/hero-light.svg" alt="Kongtou — Looped Language Models, Formal Dynamics, Analytical GPU Systems" width="100%">
  </picture>
</p>

Working on **clock-free looped language models**, **machine-checked recurrent dynamics**, and **zero-GPU performance modeling** — building minimal, falsifiable research systems where theory, formal verification, and hardware cost stay coupled.

## Research Focus

- **Clock-Free Looped Recurrence** — Eliminating implicit step clocks, residual norm drift, and attention measure jumps in weight-tied looped transformers so models trained at small depth (T ≤ 4) extrapolate cleanly to deep test-time unrolling under constant KV memory.
- **2D State Propagation & Formal Stability** — Replacing scan-order-dependent 1D sweeps with synchronous 2D neighborhood state-space recurrence, backed by machine-checked **Lean 4** contraction and step-independent stability bounds.
- **Analytical GPU Systems & Research Tooling** — Modeling Roofline bottlenecks, layout/tiling schedules, and kernel costs analytically on CPU before spending GPU hours, paired with deterministic agent workflows for reproducible experiments.

## Selected Work

| Project | Area | Summary |
| :--- | :--- | :--- |
| **[FERN-Looped-LM](https://github.com/kongtou20070406/FERN-Looped-LM)** | Looped LM · Preprint | Fixed-Evidence Recurrent Network (50M & 125M) removing implicit clocks; trained at T ≤ 4, flatly extrapolates to T = 32,768 at constant 21.5 MB KV memory and cuts Core compute by 38.1% via zero-parameter early exit. |
| **[Beyond-Sequential-Scanning](https://github.com/kongtou20070406/Beyond-Sequential-Scanning)** | 2D SSM · Lean 4 | Neighborhood State Interaction (NSI) for image restoration: synchronous coupled 2×2 rotation–scaling transitions (ρ = 0.95) with formally verified contraction bounds in Lean 4. |
| **[proofline](https://github.com/kongtou20070406/proofline)** | C++23 / Python · Roofline | Zero-GPU analytical profiler and low-level GPU optimization planner for PyTorch, Hugging Face, GGUF, and ONNX — layout, tiling, CuTe swizzle, PTX/ptxas audit, editable codegen, and agent skills. |
| **[research-direction-selector](https://github.com/kongtou20070406/research-direction-selector)** | Python · Research Workflow | Low-friction agent workflow for scientific projects: hypothesis-first scoping, literature verification, deterministic code/theory/LaTeX gates, and submission checks. |

## Activity & Languages

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/stats-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="assets/stats-light.svg">
    <img src="assets/stats-light.svg" alt="GitHub activity and original repository language statistics" width="100%">
  </picture>
</p>
