---
id: "ef0575bed0a4142e8ae483c0"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3710848.3710863"
coverage: "paper"
venue: "PPoPP"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | GPU Kernel"
version: "arXiv:2407.13996v3 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2407.13996v3"
sha256: "420b8526b69383f34c3eacdf500d88b10134f449bea3c129ae7d6daffbf16877"
pages: "15"
design_page: "8"
result_page: "10"
---

# SGDRC: Software-Defined Dynamic Resource Control for Concurrent DNN Inference on NVIDIA GPUs

[PPoPP 2025](https://doi.org/10.1145/3710848.3710863) · [arXiv:2407.13996v3 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2407.13996v3)

## Bottleneck

Colocating latency-sensitive inference and best-effort batch jobs creates memory bandwidth contention even when GPU compute units are partitioned. Static allocations strand idle capacity, while conservative scheduling restricts background throughput as foreground demand increases.

## Mechanism

SGDRC profiles the minimum compute allocation needed for each foreground kernel to achieve its best latency. It reserves the largest requirement within a sliding window because a background kernel can outlast several foreground kernels. A shadow page table and rewritten kernel indices direct memory-intensive tensors to separate memory channels. Background tensors have two layouts, one spanning all channels and another using one third during colocation. When execution switches modes, intermediate inputs retain the layout determined by the last kernel that accessed them. [PDF page 8](https://arxiv.org/pdf/2407.13996v3#page=8)

## Reported evidence

Section 9.3 compares SGDRC with the authors’ reimplementation of Orion under original and half-rate Apollo traffic. Combined foreground goodput and background throughput reached up to 1.47× Orion’s on Tesla P40 and 1.32× on RTX A2000. Best-effort throughput alone reached up to 2.36× and 1.79×, respectively. Latency target attainment averaged 99.0%. [PDF page 10](https://arxiv.org/pdf/2407.13996v3#page=10)

## Limits

The text does not identify which load produced each maximum. The prototype requires kernels it can transform and cannot directly accommodate proprietary library binaries. The evaluation also scales latency targets with the number of concurrent services.

## What to test

With fixed per-model latency deadlines, does SGDRC still outperform Orion in background samples per second at equal deadline attainment?
