---
id: "5cc3c1e1cffac4c7d9ccc5b8"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3802009"
coverage: "paper"
venue: "SIGMOD"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | KV Cache"
version: "arXiv:2605.23389v1 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2605.23389v1"
sha256: "ba9329899ff509711bbf5dc81bdf176200691f66462ddbd6abc2e6399b75048f"
pages: "25"
design_page: "10"
result_page: "18"
---

# AlignedServe: Orchestrating Prefix-aware Batching to Build a High-throughput and Computing-efficient LLM Serving System

[SIGMOD 2026](https://doi.org/10.1145/3802009) · [arXiv:2605.23389v1 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2605.23389v1)

## Bottleneck

In batched decoding, attention reads more cached keys and values for longer prefixes. Even a few long requests can delay every shorter request in the same iteration. Grouping similar lengths reduces this imbalance but requires a large waiting pool and can delay uncommon requests.

## Mechanism

AlignedServe offloads prefill caches to host memory and indexes requests by current prefix length in a quadtree. Each node tracks request count and cache occupancy. If a subtree exceeds the GPU memory budget, the search descends into its most populated child. If too few requests remain, it searches neighboring ranges. Surviving requests each gain one token per iteration, preserving their length differences. Prefill GPUs asynchronously stage the next batch and forward it over NVLink. When matching replacements run out, the scheduler temporarily mixes batches to maintain utilization. [PDF page 10](https://arxiv.org/pdf/2605.23389v1#page=10)

## Reported evidence

For FP16 OPT-2.7B on a server with eight H100 GPUs, Figure 7(a) reports decoding throughput in tokens per second at 1.32× vLLM, 1.35× DistServe and 1.85× FastGen with 95% short requests and 5% long requests. The GPU allocation between stages is unspecified. [PDF page 18](https://arxiv.org/pdf/2605.23389v1#page=18)

## Limits

With starvation prevention disabled, maximum time to first token reached about 30 seconds. Faster decoding can therefore coexist with substantial admission delays.

## What to test

At low arrival rates, does AlignedServe retain its throughput advantage over DistServe when both must meet the same first-token deadline for 99% of requests?
