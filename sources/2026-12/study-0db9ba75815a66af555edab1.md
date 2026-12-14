---
id: "0db9ba75815a66af555edab1"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3779212.3790219"
coverage: "paper"
venue: "ASPLOS"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | KV Cache | Collective Communication"
version: "arXiv:2509.16495v2 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2509.16495v2"
sha256: "6824cdf3d6f8e955a25430d2a2b8cc05f9ab5d1c67d4b4734fe60b2b59bde060"
pages: "14"
design_page: "6"
result_page: "8"
---

# Shift Parallelism: Low-Latency, High-Throughput LLM Inference for Dynamic Workloads

[ASPLOS 2026](https://doi.org/10.1145/3779212.3790219) · [arXiv:2509.16495v2 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2509.16495v2)

## Bottleneck

Tensor parallelism speeds up individual decoding steps, but repeated all-reduces limit throughput during traffic bursts. Data parallelism handles concurrent requests efficiently, yet switching between these modes would require redistributing the key-value cache of active requests.

## Mechanism

Shift Parallelism counts batched tokens each iteration. Above a threshold it partitions sequences across GPUs, optionally combining sequence and tensor parallelism. Otherwise it uses full-node tensor parallelism. In sequence mode, an all-to-all exchange gives each attention head the complete sequence, and a second exchange restores the token partition. Mixed configurations can interleave head ownership. The implementation loads separate tensor-parallel weight shards in that same head order so both modes reuse the cache in place. When GPUs outnumber key-value heads, it replicates those heads in the exchange buffers. [PDF page 6](https://arxiv.org/pdf/2509.16495v2#page=6)

## Reported evidence

Table 5 reports that on eight H200 GPUs serving FP8 Llama-70B under synthetic bursts, Shift reduced median time to first token from 3,930 ms with vLLM tensor parallelism to 148 ms. Peak combined throughput rose from 51,162 to 69,147 tokens/s, below data parallelism’s 75,535 tokens/s. The switching threshold is unspecified. [PDF page 8](https://arxiv.org/pdf/2509.16495v2#page=8)

## Limits

Separate weights consume cache capacity. For Llama-17B-16E, eight-way sequence parallelism left insufficient room for long contexts, requiring a mixed configuration.

## What to test

Can one fixed threshold preserve tail latency and throughput as traffic shifts from long prompts to long generations?
