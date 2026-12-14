---
id: "a87af379fbe7a3ac103bbfca"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3710848.3710852"
coverage: "paper"
venue: "PPoPP"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training | Collective Communication | GPU Kernel"
version: "Public repository copy"
evidence_url: "https://gregpauloski.com/publications/sun2025compso.pdf"
sha256: "26114be5816a3b645299e096fa78019893b114aeb9635326607d3abfc0af38b0"
pages: "13"
design_page: "7"
result_page: "10"
---

# COMPSO: Optimizing Gradient Compression for Distributed Training with Second-Order Optimizers

[PPoPP 2025](https://doi.org/10.1145/3710848.3710852) · [Public repository copy](https://gregpauloski.com/publications/sun2025compso.pdf)

## Bottleneck

Distributed KFAC assigns layers to different GPUs, then all-gathers their preconditioned gradients. These gradients have a wider value range and greater sensitivity to compression error than ordinary gradients. Aggressive quantization can impair convergence, while expensive compression can consume the communication savings.

## Mechanism

COMPSO zeros small gradients, records their positions in a losslessly compressed bitmap and stochastically rounds retained values under a separate error bound. Its staged policy allows stronger compression early in training and tighter bounds or rounding alone as the learning rate declines. Offline network measurements and warmup profiling guide encoder selection and layer aggregation. A fused GPU kernel reduces memory traffic. Padding keeps each thread block within one layer so aggregated layers retain independent normalization ranges. [PDF page 7](https://gregpauloski.com/publications/sun2025compso.pdf#page=7)

## Reported evidence

Section 5.4 reports that BERT-large pretraining on eight NVIDIA A100 40 GB GPUs averaged 36 hours with COMPSO versus 54 hours with uncompressed KFAC across the two clusters. The separate 14.15× communication speedup on 64 GPUs during aggressive compression excludes compression and decompression time. [PDF page 10](https://gregpauloski.com/publications/sun2025compso.pdf#page=10)

## Limits

The evaluation fixes iteration counts. Table 1 reports SQuAD F1 scores of 90.27 with COMPSO and 90.44 without compression, leaving the time required to reach identical quality unresolved.

## What to test

Across repeated BERT-large runs on each network, does COMPSO reduce wall time to the baseline SQuAD F1 of 90.44 after including profiling and compression costs?
