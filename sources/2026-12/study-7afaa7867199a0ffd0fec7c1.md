---
id: "7afaa7867199a0ffd0fec7c1"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3731569.3764815"
coverage: "paper"
venue: "SOSP"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | KV Cache"
version: "Public repository copy"
evidence_url: "https://ennanzhai.github.io/pub/sosp25-aegaeon.pdf"
sha256: "3be2ea58830af5b6098034613a520ab22158d368a1c1bec68a0b7ddb4badc165"
pages: "16"
design_page: "7"
result_page: "11"
---

# Aegaeon: Effective GPU Pooling for Concurrent LLM Serving on the Market

[SOSP 2025](https://doi.org/10.1145/3731569.3764815) · [Public repository copy](https://ennanzhai.github.io/pub/sosp25-aegaeon.pdf)

## Bottleneck

Sporadically requested models can occupy GPUs throughout long decoding sessions. Waiting for requests to finish before switching models delays first tokens, while frequent preemption introduces weight loading and KV cache transfer costs.

## Mechanism

Aegaeon separates prefill and decoding onto dedicated GPU pools. Prefill queues group up to eight requests for one model while retaining approximate arrival order. Decoding rotates among batches using time quotas derived from execution speed, token deadlines and switching costs. Generating tokens ahead of their delivery deadlines creates time for serving other models. Aegaeon reuses engine components and prefetches weights when memory permits. Transfer events prevent premature cache block reuse and let decoding begin for individual requests whose KV cache has arrived while other transfers continue. [PDF page 7](https://ennanzhai.github.io/pub/sosp25-aegaeon.pdf#page=7)

## Reported evidence

In Figure 11(a), with ShareGPT workloads averaging 0.1 requests per second per model, Aegaeon sustained twice ServerlessLLM’s goodput and supported up to 70 models on 16 H800 GPUs, six for prefill and ten for decoding. The threshold required 90% overall token deadline attainment with targets of 10 seconds for the first token and 100 ms between tokens. [PDF page 11](https://ennanzhai.github.io/pub/sosp25-aegaeon.pdf#page=11)

## Limits

At targets of 2 seconds and 20 ms, switching consumes enough available slack that Aegaeon loses its advantage over MuxServe.

## What to test

How many models can each system support during correlated bursts if every model must individually meet 90% of its token deadlines?
