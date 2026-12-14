---
id: "4a63d02886afd7fefc9c808e"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.vldb.org/pvldb/vol19/p1046-ma.pdf"
coverage: "paper"
venue: "VLDB"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving"
version: "PVLDB volume 19 PDF"
evidence_url: "https://www.vldb.org/pvldb/vol19/p1046-ma.pdf"
sha256: "964c86a5208e6da6c9566e3c00cd2b686d81df971dceeabe170691cf25d88300"
pages: "14"
design_page: "7"
result_page: "10"
---

# ORBITFLOW: SLO-Aware Long-Context LLM Serving with Fine-Grained KV Cache Reconfiguration

[VLDB 2026](https://www.vldb.org/pvldb/vol19/p1046-ma.pdf) · [PVLDB volume 19 PDF](https://www.vldb.org/pvldb/vol19/p1046-ma.pdf)

## Bottleneck

During long-context decoding, cache transfers grow faster than layer computation. A uniform offload schedule can exhaust GPU memory or leave an entire batch waiting for one long request, even when shorter requests could meet their token deadlines.

## Mechanism

OrbitFlow runs an integer optimization one decode step ahead, choosing a separate regular offload interval for each request. It reserves GPU space for the largest per-layer prefetch. Each layer requires both the preceding output and its own cached states, so the planner accounts for transfer time that computation cannot hide. It replans when its chosen window expires, the batch changes or measured latency diverges from predictions. If no placement satisfies memory and violation limits, OrbitFlow pauses the request with the largest combined count of cache blocks and buffered tokens. Previously generated tokens continue streaming at the target interval until the buffer empties. [PDF page 7](https://www.vldb.org/pvldb/vol19/p1046-ma.pdf#page=7)

## Reported evidence

Figure 8b reports that on LLaMA3-8B using one 24 GB RTX A5000 and synthetic ShareGPT traces, OrbitFlow reduced 95th-percentile time between tokens by 21.7% versus FlexGen and 68.6% versus DeepSpeed-Inference at latency target scale 1. The exact arrival rate for this comparison is unspecified. [PDF page 10](https://www.vldb.org/pvldb/vol19/p1046-ma.pdf#page=10)

## Limits

Pausing requests increased end-to-end latency by 12–21% relative to adaptive baselines. Buffering can conceal stalls only while deposited tokens remain.

## What to test

Under sustained overload, how often do paused long requests exhaust their buffers and miss completion deadlines?
