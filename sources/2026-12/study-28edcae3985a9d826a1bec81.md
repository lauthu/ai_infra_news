---
id: "28edcae3985a9d826a1bec81"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1109/HPCA61900.2025.00112"
coverage: "paper"
venue: "HPCA"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel | KV Cache | LLM Serving"
version: "arXiv:2503.02236v2 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2503.02236v2"
sha256: "e8cc9b94537f5d1aabcd7970ef09d24eff77bfafb7b03fe6dc0d8dd62b1767b1"
pages: "14"
design_page: "8"
result_page: "12"
---

# VQ-LLM: High-performance Code Generation for Vector Quantization Augmented LLM Inference

[HPCA 2025](https://doi.org/10.1109/HPCA61900.2025.00112) · [arXiv:2503.02236v2 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2503.02236v2)

## Bottleneck

Vector quantization shrinks weights and the key-value cache, but reconstructing vectors can erase the bandwidth savings. Token-parallel attention repeatedly loads identical codebooks across blocks, while caching entire codebooks in shared memory reduces concurrency and creates bank conflicts.

## Mechanism

VQ-LLM ranks codebook entries by access frequency offline and remaps indices to preserve the represented vectors. It places the hottest entries in registers, others in shared memory and the remainder in global memory, using resource budgets that preserve occupancy. For CQ-2 attention, assigning four channels per block lets each block load one codebook. Splitting the query-key dot product this way requires summing partial scores before softmax. Warp shuffles rearrange reconstructed values for computation, with shared memory as a fallback when permutations become expensive. [PDF page 8](https://arxiv.org/pdf/2503.02236v2#page=8)

## Reported evidence

On an RTX 4090 at batch size 8 and sequence length 4,096, Figure 18 reports 66.4% lower CQ-4 decode attention latency and 75% less memory use than the fastest FP16 variant of FlashAttention or Flash Decoding, including paged versions. The winning variant is unspecified. Figure 17 reports approximately 2.2× end-to-end speedup over FP16 for both 4-bit VQ-LLM and qServe. [PDF page 12](https://arxiv.org/pdf/2503.02236v2#page=12)

## Limits

Global reductions can outweigh codebook savings for large matrix products. The optimized prefill matrix multiplication still trails CUTLASS FP16.

## What to test

At what prompt length, if any, does slower prefill erase the decoding advantage over FP16 when generating 256 tokens?
