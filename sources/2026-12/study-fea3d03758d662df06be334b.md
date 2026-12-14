---
id: "fea3d03758d662df06be334b"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3779212.3790153"
coverage: "abstract"
venue: "ASPLOS"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | Other Systems"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W7134957064"
sha256: "5eedc8bdd5950bd14046540afe8137c7c26816872e584946f008397999bc377c"
pages: "1"
design_page: "1"
result_page: "1"
---

# DFVG: A Heterogeneous Architecture for Speculative Decoding with Draft-on-FPGA and Verify-on-GPU

[ASPLOS 2026](https://doi.org/10.1145/3779212.3790153) · [OpenAlex abstract](https://api.openalex.org/works/W7134957064)

## Bottleneck

Speculative decoding combines drafting and verification stages with different resource demands. Fixed draft trees generate many unusable candidates, while frequent stage transitions introduce idle time and rollback overhead.

## Mechanism

DFVG assigns drafting to FPGAs and verification to GPUs. Model confidence and hardware parallelism limits guide speculative branching and draft length. The scheduler allocates execution windows to each stage and combines cross-device alignment with rollback prediction to coordinate overlapping execution. [Abstract](https://api.openalex.org/works/W7134957064)

## Reported evidence

Evaluations covering OPT, LLaMA and Qwen report up to 3.26× speedup and a 5.8× improvement in energy efficiency over existing approaches. [Abstract](https://api.openalex.org/works/W7134957064)

## Limits

The abstract omits device models, named baselines, draft acceptance rates and how energy was measured across devices. It does not distinguish hardware measurements from simulation.

## What to test

At which draft acceptance rates does DFVG deliver more output tokens per joule than GPU-only speculative decoding when both devices are metered?
