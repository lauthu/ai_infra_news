---
id: "122853cbddf000a88c49ed2f"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.vldb.org/pvldb/vol19/p2950-kim.pdf"
coverage: "paper"
venue: "VLDB"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel | LLM Serving"
version: "PVLDB volume 19 PDF"
evidence_url: "https://www.vldb.org/pvldb/vol19/p2950-kim.pdf"
sha256: "55ea918459c7c8c29ed96bea7f372abf1665706ee65c7c1238b82835527796ed"
pages: "14"
design_page: "7"
result_page: "10"
---

# Unified Static-Dynamic Pruning for Efficient LLM Inference

[VLDB 2026](https://www.vldb.org/pvldb/vol19/p2950-kim.pdf) · [PVLDB volume 19 PDF](https://www.vldb.org/pvldb/vol19/p2950-kim.pdf)

## Bottleneck

Small-batch decoding spends much of its time moving weights. Static pruning leaves unequal numbers of weights per column, making it difficult to skip inactive columns for each token while preserving contiguous reads. Prefill still needs regular tiles for efficient Tensor Core execution.

## Mechanism

SPDP packs surviving weights by column within each tile and records their positions in bitmaps alongside column offsets and nonzero counts. The decode kernel loads activations and metadata first, then fetches only columns that pass the activation threshold. Each thread counts preceding set bits to locate its packed weight, inserts zero for a clear bit and reuses the count for the paired half-precision value. CUDA cores accumulate the products. Prefill disables dynamic pruning and rearranges the same compressed weights through padded shared memory for Tensor Cores. [PDF page 7](https://www.vldb.org/pvldb/vol19/p2950-kim.pdf#page=7)

## Reported evidence

Figure 8 reports decode kernel throughput on an NVIDIA A10G across projection and feed-forward matrix shapes with static and dynamic pruning rates each in the 30–50% range. SPDP averaged 1.24× SpInfer’s throughput, reaching 1.70×, and 1.88× dense cuBLAS throughput, reaching 3.32×. [PDF page 10](https://www.vldb.org/pvldb/vol19/p2950-kim.pdf#page=10)

## Limits

Attention and normalization limit whole-model gains. At large prompt widths, sparse prefill can lose to dense cuBLAS. Batched dynamic pruning remains untested.

## What to test

At matched perplexity and fixed output length, how does prompt length affect total request latency versus SpInfer on an A10G?
