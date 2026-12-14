---
id: "e46fba5e38a917aa0c5c24f3"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3689031.3696098"
coverage: "paper"
venue: "EuroSys"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving"
version: "arXiv:2405.16444v3 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2405.16444v3"
sha256: "034b9f230930f20ed23fc7dc17bbdf3fee0a9ff11c928563904bce34ec2e98e6"
pages: "16"
design_page: "7"
result_page: "12"
---

# CacheBlend: Fast Large Language Model Serving for RAG with Cached Knowledge Fusion

[EuroSys 2025](https://doi.org/10.1145/3689031.3696098) · [arXiv:2405.16444v3 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2405.16444v3)

## Bottleneck

Retrieval-augmented prompts frequently combine familiar passages in new orders. Prefix caching saves little work beyond the first passage. Concatenating independently cached keys and values misses attention to preceding passages, potentially changing answers even when token positions are correct.

## Mechanism

CacheBlend adjusts cached keys for their new positions and recomputes every token in the first layer. It ranks tokens by the difference between newly computed and cached keys and values. Because these rankings tend to persist across adjacent layers, successive filtering steps retain the largest deviations among the remaining candidates. Selected queries still attend to all preceding tokens through a mixture of updated and cached entries. The system overlaps computation with loading the next layer and enforces an empirical minimum recomputation fraction when storage is too fast to hide the required computation. [PDF page 7](https://arxiv.org/pdf/2405.16444v3#page=7)

## Reported evidence

Figure 16 evaluates 8-bit Yi-34B on one NVIDIA A40 across 2WikiMQA, Musique, MultiNews and SAMSum. With recomputation ratios spanning 5%–18%, F1 or ROUGE-L declined by at most 0.002 versus full KV recomputation. Section 7.3 translates these ratios into a 4.1–6.6× reduction in time to first token. The broader three-model comparison in Figure 12 reports 2.2–3.3×. [PDF page 12](https://arxiv.org/pdf/2405.16444v3#page=12)

## Limits

Gradual filtering cannot recover a discarded token whose deviation becomes large in deeper layers. The text does not specify each dataset’s required recomputation ratio.

## What to test

Across different passage orders for multi-hop questions, can a fixed 15% recomputation budget keep F1 within 0.02 of full prefill while halving time to first token?
