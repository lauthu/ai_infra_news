---
id: "c0551e9be2c874d59af7cd92"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://openreview.net/forum?id=ax6j4R24FI"
coverage: "paper"
venue: "MLSys"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving"
version: "MLSys 2025 proceedings PDF"
evidence_url: "https://proceedings.mlsys.org/paper_files/paper/2025/file/afd6374c7f2839cba22f537f15f4f760-Paper-Conference.pdf"
sha256: "586f0603448d2ad5298589ce1dfd533555e60dd6f68f8b7f09e2a7758175dc94"
pages: "13"
design_page: "6"
result_page: "9"
---

# Efficient LLM Inference using Dynamic Input Pruning and Cache-Aware Masking

[MLSys 2025](https://openreview.net/forum?id=ax6j4R24FI) · [MLSys 2025 proceedings PDF](https://proceedings.mlsys.org/paper_files/paper/2025/file/afd6374c7f2839cba22f537f15f4f760-Paper-Conference.pdf)

## Bottleneck

Mobile devices with insufficient DRAM to hold a language model must repeatedly fetch weights from flash during token generation. SwiGLU produces few exact zeros, and predicting which small activations to discard risks removing important contributions. Increasing sparsity to reduce flash traffic can therefore damage accuracy.

## Mechanism

Dynamic Input Pruning (DIP) ranks input magnitudes for each token and selects corresponding columns of both the up and gate projections. It then ranks the resulting approximate gated activations to select down-projection columns. Discarded inputs contribute zero to the masked multiplication, so their weight columns can be skipped. The cache-aware variant, DIP-CA, discounts activation scores for columns absent from the DRAM weight cache before selection. Strong uncached activations can still qualify. Missing columns are fetched from flash, with least frequently used weights evicted when necessary. [PDF page 6](https://proceedings.mlsys.org/paper_files/paper/2025/file/afd6374c7f2839cba22f537f15f4f760-Paper-Conference.pdf#page=6)

## Reported evidence

Table 2 evaluates four-bit Phi-3-Medium, a 7.4 GB model, with 4.0 GB of DRAM in an Apple A18 simulation assuming 60 GB/s DRAM bandwidth and 1 GB/s flash reads. At a WikiText-2 perplexity increase of 0.2 over dense inference, maximum throughput was 0.45 tokens/s for DIP-CA versus 0.43 for DIP and Up Pruning. Dense streaming reached 0.29 tokens/s. [PDF page 9](https://proceedings.mlsys.org/paper_files/paper/2025/file/afd6374c7f2839cba22f537f15f4f760-Paper-Conference.pdf#page=9)

## Limits

The simulator excludes accelerator computation time. The modest throughput advantage over ordinary DIP could disappear once masking and sparse execution costs are included.

## What to test

Does DIP-CA still outperform DIP at matched perplexity and memory limits when timing complete token generation on a physical phone?
