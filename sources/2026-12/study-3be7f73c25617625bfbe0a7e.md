---
id: "3be7f73c25617625bfbe0a7e"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.mlr.press/v267/ajanthan25a.html"
coverage: "paper"
venue: "ICML"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training"
version: "ICML 2025 proceedings PDF"
evidence_url: "https://raw.githubusercontent.com/mlresearch/v267/main/assets/ajanthan25a/ajanthan25a.pdf"
sha256: "f25fe7e99b771cbbf1b82e91f207baae885e0b6015f60f4d02ce83f066045185"
pages: "16"
design_page: "3"
result_page: "6"
---

# Nesterov Method for Asynchronous Pipeline Parallel Optimization

[ICML 2025](https://proceedings.mlr.press/v267/ajanthan25a.html) · [ICML 2025 proceedings PDF](https://raw.githubusercontent.com/mlresearch/v267/main/assets/ajanthan25a/ajanthan25a.pdf)

## Bottleneck

Synchronous pipeline training leaves devices idle at update barriers. Independent updates keep stages busy, but early stages can change weights several times before a microbatch’s backward pass. Saving forward weights preserves gradient correctness for that microbatch while leaving the eventual update stale.

## Mechanism

Equation 10 extrapolates the previous weight change by the momentum coefficient γ and evaluates the gradient at that look-ahead point. When the gradient arrives, the stage scales its contribution by 1 − γ. If update directions change slowly, the extrapolation anticipates part of the intervening weight movement. The implementation uses NAdam with β₁ = 0.99. A variant that avoids storing old weights increases momentum and temporarily reduces learning rates in earlier stages. [PDF page 3](https://raw.githubusercontent.com/mlresearch/v267/main/assets/ajanthan25a/ajanthan25a.pdf#page=3)

## Reported evidence

Table 1 reports OpenWebText validation perplexity after 50,000 iterations for an eight-stage, 134-million-parameter decoder on eight A10G GPUs. The method scored 62.86 with weight stashing, versus 65.17 for GPipe and 224.30 for PipeDream. Removing stashes raised perplexity to 108.20. [PDF page 6](https://raw.githubusercontent.com/mlresearch/v267/main/assets/ajanthan25a/ajanthan25a.pdf#page=6)

## Limits

GPipe made one update per four microbatches, leaving update counts unequal at matched data volume. Absolute runtimes were incomparable. Even under fixed delay, the bounds in Equations 30 and 33 leave a logarithmic factor in the claimed O(1/t) convergence rate.

## What to test

With matched optimizers and effective batch sizes, does asynchronous training reach a target perplexity sooner than GPipe under the same memory budget?
