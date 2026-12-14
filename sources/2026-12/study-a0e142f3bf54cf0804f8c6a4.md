---
id: "a0e142f3bf54cf0804f8c6a4"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/osdi25/presentation/he"
coverage: "paper"
venue: "OSDI"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | KV Cache | Collective Communication"
version: "OSDI 2025 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/osdi25-he.pdf"
sha256: "58e59c4280dfa90017a036dfd4c38d5ad15bbbbf81c1c41d82df61f8d2fc2ea6"
pages: "18"
design_page: "7"
result_page: "11"
---

# WaferLLM: Large Language Model Inference at Wafer Scale

[OSDI 2025](https://www.usenix.org/conference/osdi25/presentation/he) · [OSDI 2025 proceedings PDF](https://www.usenix.org/system/files/osdi25-he.pdf)

## Bottleneck

Autoregressive decoding repeatedly reads model weights, making per-request throughput sensitive to memory bandwidth. Wafer-scale accelerators offer substantial aggregate bandwidth, but distant memory accesses, limited routing paths and small local memories make distributing inference across hundreds of thousands of cores difficult.

## Mechanism

WaferLLM partitions prefill matrices along both mesh axes. MeshGEMM cyclically shifts aligned tiles so each core accumulates every required partial product. Interleaving the physical core order limits each shift to two hops. During decoding, WaferLLM replicates the single-token sequence dimension and partitions the weights. MeshGEMV combines local partial sums through grouped tree reductions, broadcasting results when subsequent operations require them. To prevent new cache entries from exhausting the last row of cores, neighboring rows shift their oldest entries upward in parallel when their local capacities match. [PDF page 7](https://www.usenix.org/system/files/osdi25-he.pdf#page=7)

## Reported evidence

Table 2 reports 764.4 generated tokens per second per request for LLaMA3-8B on one Cerebras WSE-2 with 2,048 input and 128 output tokens, compared with 117.2 for SGLang on eight A100 GPUs. Both measurements include prefill and decoding time. [PDF page 11](https://www.usenix.org/system/files/osdi25-he.pdf#page=11)

## Limits

The 48 KB available per core forces pipeline parallelism that leaves cores idle. CodeLLaMA-34B and QWen2-72B exceed single-wafer capacity, so their phase benchmarks extrapolate from selected layers.

## What to test

How does the throughput advantage change under concurrent requests with widely varying prompt and generation lengths?
