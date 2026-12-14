---
id: "7dccb0a6b083d333d75ae400"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.mlsys.org/paper_files/paper/2026/hash/dbc8ce0fdfcd55172d73fb05dbae07fc-Abstract-Conference.html"
coverage: "paper"
venue: "MLSys"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems | Distributed Training | LLM Serving"
version: "MLSys 2026 proceedings PDF"
evidence_url: "https://proceedings.mlsys.org/paper_files/paper/2026/file/dbc8ce0fdfcd55172d73fb05dbae07fc-Paper-Conference.pdf"
sha256: "03c394d3801fba1507c77217f7c8fb1b93142c42c48ec019b93fd0339ef310a3"
pages: "14"
design_page: "5"
result_page: "11"
---

# Charon: A Unified and Fine-Grained Simulator for Large-Scale LLM Training and Inference

[MLSys 2026](https://proceedings.mlsys.org/paper_files/paper/2026/hash/dbc8ce0fdfcd55172d73fb05dbae07fc-Abstract-Conference.html) · [MLSys 2026 proceedings PDF](https://proceedings.mlsys.org/paper_files/paper/2026/file/dbc8ce0fdfcd55172d73fb05dbae07fc-Paper-Conference.pdf)

## Bottleneck

Profiling every combination of hardware, parallelism and scheduling for language model training and serving consumes substantial GPU time. Coarse simulation can miss dependencies that determine whether computation hides communication or simultaneous transfers compete for bandwidth.

## Mechanism

Charon traces native PyTorch models and derives backward graphs for training. Graph passes reshape sharded tensors, insert collectives and connect pipeline stages with explicit transfer dependencies. Symmetric models can reuse one simulated block, while asymmetric models and pipeline schedules receive separate layer graphs. The backend selects measured operator profiles, learned latency predictions or analytical estimates according to availability. The scheduler respects dependencies and applies slowdown factors only to overlapping intervals. An optional communication model calculates bandwidth contention separately at each interconnect level. [PDF page 5](https://proceedings.mlsys.org/paper_files/paper/2026/file/dbc8ce0fdfcd55172d73fb05dbae07fc-Paper-Conference.pdf#page=5)

## Reported evidence

Section 4.4 reports 2.22% mean absolute error for unseen FlashAttention-3 shapes using the predictor versus 31.84% using the roofline model. The ablation does not specify the GPU model. In Section 5.1, Charon’s per-request sequence partitioning reduced prefill attention block latency by 15% on average versus static zigzag attention for LLaMA-3 70B on eight NVIDIA Ada Lovelace inference GPUs. [PDF page 11](https://proceedings.mlsys.org/paper_files/paper/2026/file/dbc8ce0fdfcd55172d73fb05dbae07fc-Paper-Conference.pdf#page=11)

## Limits

The attention comparison omits the sequence length distribution and establishes only a component gain. Network jitter and data-dependent kernel timing remain sources of prediction error.

## What to test

Does Charon’s highest-ranked configuration maximize measured throughput per GPU under a fixed tail-latency target on a congested cluster?
