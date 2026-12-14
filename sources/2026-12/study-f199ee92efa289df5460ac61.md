---
id: "f199ee92efa289df5460ac61"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3767295.3769353"
coverage: "paper"
venue: "EuroSys"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | KV Cache"
version: "arXiv:2505.24095v2 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2505.24095v2"
sha256: "9fd7b3046f0f0a41e19871fd3a98e8c794fd705e965f5e0f4620a21b8dd04bb6"
pages: "16"
design_page: "7"
result_page: "11"
---

# SkyWalker: A Locality-Aware Cross-Region Load Balancer for LLM Inference

[EuroSys 2026](https://doi.org/10.1145/3767295.3769353) · [arXiv:2505.24095v2 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2505.24095v2)

## Bottleneck

Provisioning each inference region for its own daily peak wastes reserved GPU capacity. Redirecting requests can increase first-token latency and sacrifice cached prefix reuse, while unpredictable output lengths make request counts unreliable indicators of available memory.

## Mechanism

SkyWalker probes capacity every 100 ms. A replica becomes ineligible when a request is waiting to enter its continuous batch. The regional balancer prefers eligible local replicas, then considers remote balancers with spare replicas and short queues. Requests wait if no destination qualifies. Separate prefix trees track local replica assignments and prompts previously forwarded to each remote region. The balancer selects the longest matching prefix among eligible destinations. Search stops when a node has no eligible targets because every descendant contains a subset of those targets. [PDF page 7](https://arxiv.org/pdf/2505.24095v2#page=7)

## Reported evidence

Figure 8 reports 1.43–1.62× the throughput in tokens per second of GKE Gateway on ChatBot Arena and WildChat across three regions, with one L4 GPU per Llama 3.1 8B Instruct replica. Under the simulated regional imbalance in Figure 10, nine SkyWalker replicas matched approximately the throughput of twelve region-local replicas, implying 25% lower replica cost. [PDF page 11](https://arxiv.org/pdf/2505.24095v2#page=11)

## Limits

The gateway comparison spans different cloud providers. Remote snapshots also miss prefixes introduced elsewhere. Centralized consistent hashing achieved 2% higher throughput on uniform two-branch reasoning trees.

## What to test

Over a full daily traffic cycle, can nine SkyWalker replicas match twelve local replicas on throughput and regional 99th-percentile time to first token?
