---
id: "ad43ef191c8e8646cc62c39a"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/b7971d31a7d5eb0f1eed2f8f6f368195-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/b7971d31a7d5eb0f1eed2f8f6f368195-Paper-Conference.pdf"
sha256: "81e68b20aa7d8d1c57cad9ffe8a8906474407c0d079fc37d9560ef149f890650"
pages: "20"
design_page: "4"
result_page: "8"
---

# KVFlow: Efficient Prefix Caching for Accelerating LLM-Based Multi-Agent Workflows

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/b7971d31a7d5eb0f1eed2f8f6f368195-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/b7971d31a7d5eb0f1eed2f8f6f368195-Paper-Conference.pdf)

## Bottleneck

In repeated multi-agent workflows, the next agent’s fixed prompt can be the least recently used prefix. Under GPU memory pressure, recency-based eviction can discard it while retaining a task-specific suffix, forcing recomputation or a transfer from host memory.

## Mechanism

KVFlow estimates each agent’s earliest execution step from workflow dependencies. It adds one to the latest prerequisite step at a synchronization barrier or the earliest when any predecessor suffices. It propagates these estimates from fixed prompt endpoints toward the cache tree root. Shared nodes take the minimum, protecting the agent with the earliest reuse. Eviction starts at leaves, discarding variable suffixes first and then prefixes needed furthest in the future. During execution, KVFlow prefetches possible successors’ prefixes from host memory subject to a concurrency limit. The scheduler prioritizes ready requests while others await transfers. [PDF page 4](https://papers.nips.cc/paper_files/paper/2025/file/b7971d31a7d5eb0f1eed2f8f6f368195-Paper-Conference.pdf#page=4)

## Reported evidence

Figure 4a reports end-to-end speedups of 1.24× over SGLang with HiCache and 1.42× over GPU-only SGLang for Qwen2.5-32B on one 80 GB H100. The warmed-up, deterministic ten-stage workflow used batch size one and 4,096 fixed, 32 dynamic and 32 output tokens per agent. Absolute latencies are unavailable. [PDF page 8](https://papers.nips.cc/paper_files/paper/2025/file/b7971d31a7d5eb0f1eed2f8f6f368195-Paper-Conference.pdf#page=8)

## Limits

Unpredictable routing forces equal eviction priorities and disables prefetching. Short stages can expose transfer delays when no other request is ready.

## What to test

At what branching factor does prefetching cease to improve 95th-percentile workflow latency over workflow-aware eviction alone at fixed memory and concurrency?
