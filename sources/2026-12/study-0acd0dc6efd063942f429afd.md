---
id: "0acd0dc6efd063942f429afd"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://openreview.net/forum?id=8g9fs6mdEG"
coverage: "paper"
venue: "ICLR"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving"
version: "ICLR 2025 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2025/file/67a9b444cbcd647572c88194619f72d5-Paper-Conference.pdf"
sha256: "d869e5c0602c44a2ad991e2c82ae17f63ef99dec572aa3d32330bc2a02c353fe"
pages: "13"
design_page: "5"
result_page: "8"
---

# Streaming Video Question-Answering with In-context Video KV-Cache Retrieval

[ICLR 2025](https://openreview.net/forum?id=8g9fs6mdEG) · [ICLR 2025 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2025/file/67a9b444cbcd647572c88194619f72d5-Paper-Conference.pdf)

## Bottleneck

Answering repeated questions about a live video requires access to distant visual details. Reprocessing earlier frames adds latency, sparse sampling misses relevant events, and retaining every frame’s attention state on the GPU exhausts memory as the stream grows.

## Mechanism

Causal attention makes encoded video states independent of later questions. ReKV processes incoming chunks with a sliding attention window and offloads older keys and values to host memory or disk. For internal retrieval, each attention layer averages token keys within each frame and query vectors across question tokens. It ranks frames by cosine similarity and reloads the corresponding cache entries for the best 64 frames by default. Layers can select different evidence. Retrieved tokens receive consecutive positions to avoid unfamiliar positional distances between widely separated clips. [PDF page 5](https://proceedings.iclr.cc/paper_files/paper/2025/file/67a9b444cbcd647572c88194619f72d5-Paper-Conference.pdf#page=5)

## Reported evidence

Table 5 reports 63.7% RVS-Ego accuracy for LLaVA-OV-7B with internal retrieval, against 56.2% for uniform sampling and 62.4% for external retrieval. On 80 GB NVIDIA A100 hardware, the one-hour RVS-Ego timing test used 100 questions and fixed 128-token answers. Internal retrieval took 3.3 seconds from question submission to response completion, versus 2.9 seconds for uniform sampling and 5.8 seconds for external retrieval. [PDF page 8](https://proceedings.iclr.cc/paper_files/paper/2025/file/67a9b444cbcd647572c88194619f72d5-Paper-Conference.pdf#page=8)

## Limits

The 7B model offloads 18.8 GB per video hour at 0.5 frames per second. The timing results do not isolate disk retrieval costs.

## What to test

When a stream exceeds host memory, can disk-backed retrieval preserve response latency and accuracy on questions requiring several distant events?
