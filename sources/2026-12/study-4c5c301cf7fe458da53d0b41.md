---
id: "4c5c301cf7fe458da53d0b41"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1109/HPCA68181.2026.11408453"
coverage: "paper"
venue: "HPCA"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | Other Systems"
version: "arXiv:2607.27694v1 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2607.27694v1"
sha256: "ae80fac6a65e693e7c00da44edfbe648a3b5cc22fd7046eae9e404e7aee8b459"
pages: "15"
design_page: "5"
result_page: "12"
---

# GyRot: Leveraging Hidden Synergy Between Rotation and Fine-Grained Group Quantization for Low-Bit LLM Inference

[HPCA 2026](https://doi.org/10.1109/HPCA68181.2026.11408453) · [arXiv:2607.27694v1 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2607.27694v1)

## Bottleneck

Global rotation spreads outliers across channels that small quantization groups could otherwise isolate. For 4-bit language model inference, shrinking groups also increases the frequency of floating-point scale and zero-point corrections, eroding the hardware savings from integer arithmetic.

## Mechanism

GyRot rotates blocks of 1,024 channels and quantizes groups of 32. It folds a channel permutation into the weights so each selected outlier contributes with a constant sign within each group. This shifts the group distribution while keeping its range narrow. To prevent tiny scales from amplifying zero-points, GyRot computes the offset before scaling and rounds the negative group minimum upward, preventing lower-bound clipping. Each processing element corrects a 32-way integer dot product using a precomputed weight sum and 8-bit metadata, then accumulates in 32-bit integers. [PDF page 5](https://arxiv.org/pdf/2607.27694v1#page=5)

## Reported evidence

Table VI reports LLaMA-3-8B perplexity of 6.91 for GyRot versus 30.12 for LightRot with 32-channel groups and integer metadata. For WikiText-2 inference across LLaMA models, Figure 11 estimates a 3.40× geometric mean speedup and 3.64× energy efficiency improvement over 8-bit Tender using equal compute area and 28 nm synthesis targeting 1 GHz. [PDF page 12](https://arxiv.org/pdf/2607.27694v1#page=12)

## Limits

The Tender comparison changes operand precision alongside architecture. Hardware estimates rely on synthesis and modeled memory power. Fabricated-chip measurements and batch size are unavailable.

## What to test

At matched 4-bit accuracy and memory bandwidth, does GyRot-INT consume fewer joules per generated token than LightRot on long-context requests?
