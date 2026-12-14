---
id: "c4f7c9603f16a434afe363da"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.mlr.press/v267/hu25j.html"
coverage: "paper"
venue: "ICML"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving"
version: "ICML 2025 proceedings PDF"
evidence_url: "https://raw.githubusercontent.com/mlresearch/v267/main/assets/hu25j/hu25j.pdf"
sha256: "69acd593085802b05219901257dcf9c16dce2b64a7840abc0498fbcea7f1a1ae"
pages: "12"
design_page: "5"
result_page: "9"
---

# EPIC: Efficient Position-Independent Caching for Serving Large Language Models

[ICML 2025](https://proceedings.mlr.press/v267/hu25j.html) · [ICML 2025 proceedings PDF](https://raw.githubusercontent.com/mlresearch/v267/main/assets/hu25j/hu25j.pdf)

## Bottleneck

Exact prefix caching misses when documents recur after different instructions or in a different order. Joining independently cached documents makes their opening tokens attract disproportionate attention. CacheBlend dynamically selects tokens to recompute, but recomputing a fixed fraction retains quadratic attention costs.

## Mechanism

EPIC prefills each document independently from position zero and stores its keys and values under a cache identifier. At request time, LegoLink leaves the first chunk intact, recomputes the first k tokens of every later chunk and processes the new query. At each layer it combines updated and cached vectors in prompt order. A causal mask lets selected tokens attend to preceding context, weakening the misplaced attention sinks while preserving most cached vectors. [PDF page 5](https://raw.githubusercontent.com/mlresearch/v267/main/assets/hu25j/hu25j.pdf#page=5)

## Reported evidence

On one 80 GB A100 with synchronous requests and 512-token chunks, CacheBlend-15 exhausted memory at approximately 35,000 tokens and LegoLink-16 at 50,000 tokens (Figure 9). The model for this sweep is unspecified. With simulated 2WikiMQA traffic, LegoLink-16 achieved up to 7× the throughput of CacheBlend-15 (Figure 8). [PDF page 9](https://raw.githubusercontent.com/mlresearch/v267/main/assets/hu25j/hu25j.pdf#page=9)

## Limits

The simulated users repeated identical requests, and first-token latency averages excluded queued requests. Short documents also narrowed the latency advantage because both methods recomputed similar token counts.

## What to test

With fresh questions and shuffled documents, does LegoLink-16 reduce first-token latency including queueing while matching CacheBlend-15 on answer F1?
