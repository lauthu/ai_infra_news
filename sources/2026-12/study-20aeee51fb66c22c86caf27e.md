---
id: "20aeee51fb66c22c86caf27e"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/80b677bb4d17f77220be88e1d1fdebde-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/80b677bb4d17f77220be88e1d1fdebde-Paper-Conference.pdf"
sha256: "d2ca0f3355f564edd14d6e6516651f6486677e1f0ad03c07977e7a9e0acf1058"
pages: "25"
design_page: "6"
result_page: "24"
---

# Sim-LLM: Optimizing LLM Inference at the Edge through Inter-Task KV Reuse

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/80b677bb4d17f77220be88e1d1fdebde-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/80b677bb4d17f77220be88e1d1fdebde-Paper-Conference.pdf)

## Bottleneck

Edge servers handling similar requests repeatedly compute and store attention keys and values across model layers. This limits batch capacity, while exhaustive similarity searches and retaining previous requests can consume the resources that reuse would save.

## Mechanism

Sim-LLM stores previous request embeddings, hashes and top-layer keys and values. It compares embeddings directly for small batches and uses locality-sensitive hashing to narrow searches for larger batches, with a cosine similarity threshold of 0.8. A match substitutes the previous request’s top-layer state across layers to bypass prefill, assuming similar prompts produce sufficiently interchangeable representations. Unmatched requests retain keys and values from the first and last three layers. When more than half a batch matches, the scheduler defers unmatched requests to the next batch. Servers can also route requests to peers holding matching entries. [PDF page 6](https://papers.nips.cc/paper_files/paper/2025/file/80b677bb4d17f77220be88e1d1fdebde-Paper-Conference.pdf#page=6)

## Reported evidence

For Llama-7B with 2,048 input and 2,048 generated tokens on one 80 GB A100, Table 3 reports 421.02 tokens/s for Sim-LLM versus 141.10 tokens/s for standard Llama. Maximum batch sizes were 128 and 15 respectively. The row omits the match rate and throughput at equal batch size. [PDF page 24](https://papers.nips.cc/paper_files/paper/2025/file/80b677bb4d17f77220be88e1d1fdebde-Paper-Conference.pdf#page=24)

## Limits

Figure 9b reports that retaining 4,096 previous tasks pushes memory consumption above standard Llama-7B. Cross-server sharing also requires identical models.

## What to test

For prompts differing in one detail that changes the answer, can Sim-LLM outperform full prefill at matched accuracy and batch size?
