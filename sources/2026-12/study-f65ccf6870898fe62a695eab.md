---
id: "f65ccf6870898fe62a695eab"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.iclr.cc/paper_files/paper/2026/hash/475f7a3a807cee549684e367d1fa13a0-Abstract-Conference.html"
coverage: "paper"
venue: "ICLR"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | KV Cache"
version: "ICLR 2026 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2026/file/475f7a3a807cee549684e367d1fa13a0-Paper-Conference.pdf"
sha256: "6952c0afe9bf6af1f7d0e2f1998b73d9342d12041613efe21bf1cc3c4aba831f"
pages: "23"
design_page: "7"
result_page: "9"
---

# DualMap: Enabling Both Cache Affinity and Load Balancing for Distributed LLM Serving

[ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/hash/475f7a3a807cee549684e367d1fa13a0-Abstract-Conference.html) · [ICLR 2026 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2026/file/475f7a3a807cee549684e367d1fa13a0-Paper-Conference.pdf)

## Bottleneck

Routing repeated tool prompts to one inference replica saves prefill computation through local KV cache reuse but can overload its queue. Distributing requests across idle replicas can force repeated computation of the same prefix.

## Mechanism

DualMap tracks prefix popularity in a sliding window and lengthens the hash key for popular prefixes. Two independent hashes map each key to a pair of replicas. The scheduler favors the better cache match unless pending prefill tokens predict a missed first-token deadline. Equal cache hit rates or a predicted breach favor the less loaded replica. When both candidates are overloaded, DualMap examines queued requests and moves them only to their own alternate replicas, prioritizing predicted latency savings while requiring the destination to meet the deadline. [PDF page 7](https://proceedings.iclr.cc/paper_files/paper/2026/file/475f7a3a807cee549684e367d1fa13a0-Paper-Conference.pdf#page=7)

## Reported evidence

Figure 5 isolates routing on Conversation with Qwen2.5-14B on eight Ascend 910B3 processors. With rebalancing disabled, deadline-aware routing reduced median and 90th-percentile time to first token by 23.5% and 18.5% versus DualMap-min-ttft. Figure 3b reports up to a 125% relative increase in effective request capacity under the five-second deadline on Tool&Agent with Qwen2.5-7B versus the best baseline, unnamed at that point. [PDF page 9](https://proceedings.iclr.cc/paper_files/paper/2026/file/475f7a3a807cee549684e367d1fa13a0-Paper-Conference.pdf#page=9)

## Limits

The theoretical load bound assumes uniformly random choices. Repeated identical prompts can saturate both candidates despite prefix extension.

## What to test

If half the traffic shares one identical prompt, does DualMap outperform Min TTFT on five-second deadline attainment across eight replicas?
