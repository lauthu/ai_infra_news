---
id: "5f3452838ffbfdefac1e6af2"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/osdi26/presentation/yu-shan"
coverage: "paper"
venue: "OSDI"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | KV Cache"
version: "OSDI 2026 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/osdi26-yu-shan.pdf"
sha256: "b2af6f908a07adbb037c0dc14ccebfa51b7635c2ec614f1a0d39d8eea4017347"
pages: "20"
design_page: "8"
result_page: "14"
---

# Prism: Cost-Efficient Multi-LLM Serving via GPU Memory Ballooning

[OSDI 2026](https://www.usenix.org/conference/osdi26/presentation/yu-shan) · [OSDI 2026 proceedings PDF](https://www.usenix.org/system/files/osdi26-yu-shan.pdf)

## Bottleneck

Multi-model inference traffic shifts between groups of active models. Static memory partitions strand cache capacity on idle models, while repeated weight swapping during interleaved bursts creates queues that undermine first-token deadlines.

## Mechanism

Prism’s kvcached driver reserves contiguous virtual space for each engine and maps 2 MB physical pages on demand. Cache blocks from different models occupy separate pages, allowing incompatible tensor layouts to reuse physical capacity over time. Evicting idle weights frees memory for growing caches. Reactivation shrinks other engines’ allocation limits and reuses an initialized engine. The global scheduler places models according to latency-weighted cache growth relative to available capacity. Each GPU orders prefills by deadline and removes the longest estimated prefill from the tentative schedule whenever a deadline would be missed. [PDF page 8](https://www.usenix.org/system/files/osdi26-yu-shan.pdf#page=8)

## Reported evidence

Figure 9a reports that Prism met first-token deadlines for nearly 99% of requests across 58 models drawn from Arena-Chat and Hyperbolic on 16 H100 80 GB GPUs. MuxServe++ needed 32 GPUs for similar attainment. Both used kvcached, so the comparison includes placement and scheduling effects. The absolute arrival rate is unspecified. [PDF page 14](https://www.usenix.org/system/files/osdi26-yu-shan.pdf#page=14)

## Limits

Short eviction thresholds cause repeated reloads during brief idle intervals. Long thresholds leave memory unavailable to active models. The approximately 45-second optimum depends on the evaluated traffic patterns.

## What to test

Does Prism retain its GPU savings at matched first-token and output-token deadlines when several large models receive synchronized bursts?
