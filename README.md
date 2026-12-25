### Hi, I'm Kongtou · 空投

Working on looped language models, recurrent dynamics, and zero-GPU performance modeling.

### Research Focus

- **Clock-Free Looped Recurrence** — Studying how weight-tied looped transformers can keep iterating at test time without relying on implicit step clocks, norm drift, or attention jumps.
- **2D State Propagation & Formal Stability** — Exploring synchronous neighborhood state-space recurrence as an alternative to 1D sequential scanning, with contraction and stability bounds checked in Lean 4.
- **Analytical Performance Modeling** — Reasoning about GPU kernel bottlenecks, layouts, and execution schedules directly on CPU before spending compute on empirical sweeps.
- **Research Tooling** — Building lightweight agent workflows and deterministic checks to take repetitive plumbing out of day-to-day experiments.

### Building

- **[FERN-Looped-LM](https://github.com/kongtou20070406/FERN-Looped-LM)** — Clock-free looped language models (50M & 125M) with constant KV memory and zero-parameter early exit.
- **[Beyond-Sequential-Scanning](https://github.com/kongtou20070406/Beyond-Sequential-Scanning)** — Synchronous 2D neighborhood state interaction for image restoration, paired with Lean 4 stability proofs.
- **[proofline](https://github.com/kongtou20070406/proofline)** — Analytical Roofline profiler and low-level GPU optimization planner for PyTorch, Hugging Face, GGUF, and ONNX.
- **[research-direction-selector](https://github.com/kongtou20070406/research-direction-selector)** — Low-friction workflow for hypothesis-driven experiments, literature checks, and reproducible verification.

### Beyond Open Source

Alongside the public repositories above, I'm working on several unpublished research directions around pure-recurrence architectures, test-time depth extrapolation, and dynamical stability.
