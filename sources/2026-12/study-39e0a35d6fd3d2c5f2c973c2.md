---
id: "39e0a35d6fd3d2c5f2c973c2"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3786655"
coverage: "paper"
venue: "SIGMOD"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving | GPU Kernel"
version: "arXiv:2601.12904v1 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2601.12904v1"
sha256: "e165836960d804b3db6dca7ccccaadd5ff0592749db845d95107a63630265514"
pages: "28"
design_page: "12"
result_page: "19"
---

# From Prefix Cache to Fusion RAG Cache: Accelerating LLM Inference in Retrieval-Augmented Generation

[SIGMOD 2026](https://doi.org/10.1145/3786655) · [arXiv:2601.12904v1 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2601.12904v1)

## Bottleneck

Long retrieved passages make prefill dominate inference latency in question answering. Changing passage order limits exact prefix matches. Reusing independently computed keys and values saves computation but loses cross-passage attention, degrading answer quality.

## Mechanism

FusionRAG retrieves similar chunks for each document chunk offline, then recomputes its keys and values with those neighbors as a prefix. This approximates the context of chunks likely to appear together. Online, it computes final-layer attention from the question to retrieved tokens, sums attention weights across question tokens and recomputes the highest-scoring tokens alongside the question. A sparse attention kernel masks stale entries by position and reads replacements from private pages, allowing concurrent requests to refresh different tokens without corrupting shared state. [PDF page 12](https://arxiv.org/pdf/2601.12904v1#page=12)

## Reported evidence

For single Musique questions with 27K-token contexts on NVIDIA L20 GPUs, Figure 14a reports a 2.66–3.94× speedup over Full Attention in time to first token at 15% recomputation. The 9.39× peak required zero recomputation. Separately, Table 2 reports Musique faithfulness scores for GLM4-32B at 15% recomputation of 0.5369 for FusionRAG, 0.4954 for Cache-Craft and 0.3930 for CacheBlend. [PDF page 19](https://arxiv.org/pdf/2601.12904v1#page=19)

## Limits

Frequent corpus updates can prevent preprocessing costs from being amortized. The study provides no break-even reuse frequency for changing corpora.

## What to test

How often must each updated chunk be reused before FusionRAG saves total GPU time while keeping exact-match accuracy within 0.03 of Full Attention?
