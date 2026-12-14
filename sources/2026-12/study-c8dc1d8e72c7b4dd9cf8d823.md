---
id: "c8dc1d8e72c7b4dd9cf8d823"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/fast26/presentation/liu-yang"
coverage: "paper"
venue: "FAST"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving"
version: "FAST 2026 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/fast26-liu-yang.pdf"
sha256: "45d679439d68a9ec133dfe386467fe091bbce3330b641a6b03ebe3e8fbaee927"
pages: "18"
design_page: "9"
result_page: "13"
---

# CacheSlide: Unlocking Cross Position-Aware KV Cache Reuse for Accelerating LLM Serving

[FAST 2026](https://www.usenix.org/conference/fast26/presentation/liu-yang) · [FAST 2026 proceedings PDF](https://www.usenix.org/system/files/fast26-liu-yang.pdf)

## Bottleneck

Variable-length updates shift otherwise unchanged sections of agent prompts. Prefix caching forces repeated prefill after the first edit, while reusing displaced keys and values can distort attention. Selective recomputation also creates write stalls when cache loading and updates share storage pages.

## Mechanism

CacheSlide assumes reusable segments retain their relative order. It learns typical positional encoding ranges for each task template and retrieves cached segments by content. It recomputes the entire first layer and ranks tokens by squared key deviation. Subsequent layers recompute attention to updated segments for selected tokens and blend the resulting keys and values with cached representations. Every four layers, a cosine similarity test revises the selection. If recomputation finishes before loading, the cache manager redirects writes to fresh pages. Under storage pressure it evicts clean pages first to reduce fragmented disk writes. [PDF page 9](https://www.usenix.org/system/files/fast26-liu-yang.pdf#page=9)

## Reported evidence

Figure 13 reports 49.6% higher throughput than CacheBlend and 45.2% higher than EPIC for Mistral-7B running Reflexion on HotpotQA at batch size eight. The stated hardware configuration for smaller models uses one 80 GB A100. Absolute throughput values are unavailable in the supplied text. [PDF page 13](https://www.usenix.org/system/files/fast26-liu-yang.pdf#page=13)

## Limits

Only CacheSlide enabled adapters for contextual position encoding, complicating attribution of the gains. Algorithm 2 also treats low cosine similarity as convergence despite the stated goal of increasing similarity.

## What to test

Does CacheSlide still improve correct answers per second over CacheBlend with identical positional adapters and update lengths outside the training distribution?
