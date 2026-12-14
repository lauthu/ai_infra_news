---
id: "789ab9e3acbe746bf625d46f"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/fast26/presentation/hu-shipeng"
coverage: "paper"
venue: "FAST"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving"
version: "FAST 2026 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/fast26-hu-shipeng.pdf"
sha256: "5c38d2d41ba3b6f8d10eac497785c696324ac9d65d94910b3f6ad1923aa0b51b"
pages: "17"
design_page: "9"
result_page: "12"
---

# Bidaw: Enhancing Key-Value Caching for Interactive LLM Serving via Bidirectional Computation-Storage Awareness

[FAST 2026](https://www.usenix.org/conference/fast26/presentation/hu-shipeng) · [FAST 2026 proceedings PDF](https://www.usenix.org/system/files/fast26-hu-shipeng.pdf)

## Bottleneck

Intermittent multi-turn conversations accumulate more history than host memory can accommodate. A large SSD read can block requests whose histories are already in memory, while long pauses between turns weaken recency as a predictor of cache reuse.

## Mechanism

Bidaw separates requests ready for GPU execution from those awaiting SSD reads. It prioritizes reads by waiting time divided by history size, allowing large transfers to gain priority as they wait. Promoted requests retain their original arrival order. For eviction, the previous answer length predicts a lower bound on the volume of distinct other histories accessed before reuse. Bidaw removes implausibly short distances from each user’s historical distribution and renormalizes it. A background simulation of optimal eviction on past traces estimates hit rates for each distance range. Bidaw combines these estimates and evicts the history with the lowest predicted hit probability. [PDF page 9](https://www.usenix.org/system/files/fast26-hu-shipeng.pdf#page=9)

## Reported evidence

Section 5.1 reports 27.81 new users per minute for Bidaw versus 15.18 for the authors’ FlashGen reimplementation on the interactive OPT-13B workload with one 80 GB A800, 200 GB host memory and a 1.5 GB/s SSD array. Simulating 5 GB/s storage raised those rates to 30.35 and 20.23 respectively. [PDF page 12](https://www.usenix.org/system/files/fast26-hu-shipeng.pdf#page=12)

## Limits

Answer length no longer reduced host cache misses on ShareGPT with simulated timestamps, exposing the policy’s dependence on actual user behavior.

## What to test

With scheduling fixed, does answer-based eviction beat queue-enhanced eviction on tail latency across timestamped production conversations?
