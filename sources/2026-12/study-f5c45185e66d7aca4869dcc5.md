---
id: "f5c45185e66d7aca4869dcc5"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.iclr.cc/paper_files/paper/2026/hash/760fe89b5a5e5792b33f23a2db1b9fbf-Abstract-Conference.html"
coverage: "paper"
venue: "ICLR"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving"
version: "ICLR 2026 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2026/file/760fe89b5a5e5792b33f23a2db1b9fbf-Paper-Conference.pdf"
sha256: "017f34cdab68561b8b4a152eacff03ec8479f09a3d92d6c32610844605582645"
pages: "20"
design_page: "5"
result_page: "17"
---

# QuoKA: Query-Oriented KV Selection for Efficient LLM Prefill

[ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/hash/760fe89b5a5e5792b33f23a2db1b9fbf-Abstract-Conference.html) · [ICLR 2026 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2026/file/760fe89b5a5e5792b33f23a2db1b9fbf-Paper-Conference.pdf)

## Bottleneck

During chunked prefill, dense attention repeatedly processes an expanding history. Selecting cached entries for many queries simultaneously can reduce computation, but averaging relevance across queries can discard keys essential to individual tokens.

## Mechanism

QuoKA selects queries with the lowest cosine similarity to their head’s mean, retaining all queries when the chunk fits the selection budget. It normalizes queries and keys, then averages selected queries across heads sharing a key-value head. Linearity preserves the average cosine score while reducing dot products. Each key receives its maximum score across representative queries, preserving rare strong interactions. All current queries then attend through a dense causal kernel to the highest-ranked historical pairs and the current chunk. The full cache remains available for subsequent chunks. [PDF page 5](https://proceedings.iclr.cc/paper_files/paper/2026/file/760fe89b5a5e5792b33f23a2db1b9fbf-Paper-Conference.pdf#page=5)

## Reported evidence

For Qwen3-4B on an Nvidia A100 with 128-token chunks, Table 5 reports 87.68 RULER points at 32,768 tokens with a 4,096-pair budget, versus 88.54 for full attention and 74.83 with 1,024 pairs. Separately, Section 4 reports 5× faster standalone attention at 30,000 tokens and 3× faster time to first token at 50,000 against dense FlashAttention. [PDF page 17](https://proceedings.iclr.cc/paper_files/paper/2026/file/760fe89b5a5e5792b33f23a2db1b9fbf-Paper-Conference.pdf#page=17)

## Limits

The selection budget for those timings is unspecified. Scoring still scans historical keys each chunk, leaving quadratic total scoring work at fixed chunk size.

## What to test

Which budget halves first-token latency while keeping retrieval accuracy within one point of dense attention on 32,768-token application prompts?
