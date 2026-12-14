---
id: "adc48a60d6e85d08af9f7e71"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/a40ff56daab9f4808b1e18350c8a11ce-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving | GPU Kernel"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/a40ff56daab9f4808b1e18350c8a11ce-Paper-Conference.pdf"
sha256: "bbd424c400cc75d12cf4ccc16dbddfafa97a530ec666e3b389ff09ab8b466f5d"
pages: "37"
design_page: "5"
result_page: "8"
---

# Ada-KV: Optimizing KV Cache Eviction by Adaptive Budget Allocation for Efficient LLM Inference

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/a40ff56daab9f4808b1e18350c8a11ce-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/a40ff56daab9f4808b1e18350c8a11ce-Paper-Conference.pdf)

## Bottleneck

Long-context inference requires cache eviction to control memory use and decoding latency. Equal budgets waste entries on heads that concentrate attention narrowly while forcing heads with dispersed attention to discard useful context, especially when future questions are unknown.

## Mechanism

For a fixed query, the upper bound on the L1 change in a layer’s output is proportional to discarded attention mass. Ada-KV minimizes that bound by selecting the largest weights across the layer and counting selections per head. In Ada-SnapKV, the last 32 prompt tokens are protected. Their queries score older entries through max pooling followed by averaging. The allocator blends each head’s selection count with a uniform share to prevent extremely small allocations. Each head then retains its highest-scoring entries within that quota. A custom CUDA kernel updates flattened caches for variable-length FlashAttention. [PDF page 5](https://papers.nips.cc/paper_files/paper/2025/file/a40ff56daab9f4808b1e18350c8a11ce-Paper-Conference.pdf#page=5)

## Reported evidence

Table 1 reports that Llama-3.1-8B-Instruct scored 42.87 points on average across LongBench with Ada-SnapKV at a 20% cache budget, versus 41.29 with SnapKV and 49.20 with the full cache. Questions arrived after compression. The GPU model and batch size are unspecified. [PDF page 8](https://papers.nips.cc/paper_files/paper/2025/file/a40ff56daab9f4808b1e18350c8a11ce-Paper-Conference.pdf#page=8)

## Limits

The theoretical optimum concerns an upper bound for one query. At a 10% budget, Ada-SnapKV actually trails SnapKV on synthetic tasks, 34.88 to 36.50.

## What to test

When one compressed document serves many unseen questions, does adaptive allocation improve worst-case retrieval accuracy at equal cache size?
