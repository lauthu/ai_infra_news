---
id: "d384e7930ffbb0a7f83d244c"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.iclr.cc/paper_files/paper/2026/hash/94de1ef32f1b564b885720ab89fd95af-Abstract-Conference.html"
coverage: "paper"
venue: "ICLR"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving"
version: "ICLR 2026 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2026/file/94de1ef32f1b564b885720ab89fd95af-Paper-Conference.pdf"
sha256: "c3bdf74325433fd1d738afff9a632f675d42156dda13973bea8279fb8751d05e"
pages: "16"
design_page: "6"
result_page: "8"
---

# IceCache: Memory-Efficient KV-cache Management for Long-Sequence LLMs

[ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/hash/94de1ef32f1b564b885720ab89fd95af-Abstract-Conference.html) · [ICLR 2026 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2026/file/94de1ef32f1b564b885720ab89fd95af-Paper-Conference.pdf)

## Bottleneck

During long generation, pages organized by token position can scatter relevant historical keys across many CPU transfers. Fetching their irrelevant neighbors consumes scarce GPU cache capacity, while newly generated tokens continually change which history matters.

## Mechanism

From the third layer onward, IceCache builds a hierarchical index per attention head on the CPU. It transforms keys and queries so Euclidean proximity reflects query-key inner products. Keys sharing a parent occupy the same page. Each query searches promising branches for relevant keys, and query heads sharing keys combine their selected pages. IceCache packs missing pages into one transfer and computes attention over their entries. Initial and recent tokens remain resident. When tokens leave the recent window, IceCache inserts their keys into the index and allocates additional pages if a node overflows. [PDF page 6](https://proceedings.iclr.cc/paper_files/paper/2026/file/94de1ef32f1b564b885720ab89fd95af-Paper-Conference.pdf#page=6)

## Reported evidence

On a 40 GB A100 with 64 CPU threads, Llama-3.1-8B-Instruct averaged 49.0 LongBench points with IceCache versus 47.3 with PQCache at a 256-token budget and 49.5 with the full cache. Table 1 also reports 47.8 points for IceCache at just 64 tokens. [PDF page 8](https://proceedings.iclr.cc/paper_files/paper/2026/file/94de1ef32f1b564b885720ab89fd95af-Paper-Conference.pdf#page=8)

## Limits

At 36K tokens, index queries consumed 50 of 110 milliseconds per output token, compared with 15 milliseconds for transfers. Performance with fewer CPU threads remains unreported.

## What to test

Does IceCache retain its latency advantage over PQCache at matched LongBench accuracy when concurrent requests share the same 64 CPU threads?
