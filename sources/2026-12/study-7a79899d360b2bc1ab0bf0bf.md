---
id: "7a79899d360b2bc1ab0bf0bf"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3779212.3790246"
coverage: "abstract"
venue: "ASPLOS"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | GPU Kernel | KV Cache"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W7134898416"
sha256: "d64ca9cb6b5ca469a0a755bb97bbd44ac800a31c2fe1190a35ba15ab0a2527c1"
pages: "1"
design_page: "1"
result_page: "1"
---

# SwiftSpec: Disaggregated Speculative Decoding and Fused Kernels for Low-Latency LLM Inference

[ASPLOS 2026](https://doi.org/10.1145/3779212.3790246) · [OpenAlex abstract](https://api.openalex.org/works/W7134898416)

## Bottleneck

Single-request speculative decoding keeps draft generation on the latency-critical path. Small batches also make communication expensive relative to computation when inference spans multiple GPUs.

## Mechanism

SwiftSpec places draft and target models on separate GPUs of the same type within one node. It uses low-latency NCCL primitives in fused matrix multiplication and attention kernels. An evolving tree cache maintains consistency and enables reuse of cached keys and values across models. [Abstract](https://api.openalex.org/works/W7134898416)

## Reported evidence

SwiftSpec achieves 347 tokens/s for Llama-3-70B on eight H800 GPUs, 1.3× the rate of NVIDIA’s benchmark on eight H200 GPUs. Across five model families and six datasets, it reports an average 1.75× speedup over prior speculative decoding. The Llama-3-70B speedup over the best open-source baseline reaches 1.7× at the 95th percentile. [Abstract](https://api.openalex.org/works/W7134898416)

## Limits

The NVIDIA comparison changes hardware. The abstract neither names the open-source baseline nor separates the gains from model placement, cache reuse and kernel fusion.

## What to test

On the same eight H800 GPUs and 480 queries, how much does separating the models reduce tail latency with kernel implementations held fixed?
