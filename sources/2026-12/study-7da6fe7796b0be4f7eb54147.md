---
id: "7da6fe7796b0be4f7eb54147"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/4e36d4049fb0fea195a8267c8dcd0824-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/4e36d4049fb0fea195a8267c8dcd0824-Paper-Conference.pdf"
sha256: "3e982343cc52397ec9cd3cdab260180d913389c2c2b72ffe1de26dcb71f8522b"
pages: "28"
design_page: "6"
result_page: "17"
---

# RetrievalAttention: Accelerating Long-Context LLM Inference via Vector Retrieval

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/4e36d4049fb0fea195a8267c8dcd0824-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/4e36d4049fb0fea195a8267c8dcd0824-Paper-Conference.pdf)

## Bottleneck

Repeated questions over a long document can reuse its cached prefix, but full attention still reads every cached entry during each decoding step. Offloading saturates the GPU interconnect, while different query and key distributions make conventional vector indexes inefficient at finding important tokens.

## Mechanism

RetrievalAttention builds an offline graph by finding each prefix query’s exact highest-scoring keys by inner product. It connects keys sharing a query, removes query nodes and adds edges for poorly connected keys. During decoding, the CPU searches the graph and computes attention over 100 retrieved entries by default. The GPU concurrently handles 128 initial tokens and a 512-token local window. Rescaling both partial outputs using their local score maxima and softmax denominators reproduces attention over the selected disjoint sets. [PDF page 6](https://papers.nips.cc/paper_files/paper/2025/file/4e36d4049fb0fea195a8267c8dcd0824-Paper-Conference.pdf#page=6)

## Reported evidence

For Llama-3-8B with a 128K context on one 24 GB RTX 4090 and an Intel i9-10900X, Table 9 reports 0.107 seconds per decoded token versus 0.300 for clustered IVF search and 0.848 for exhaustive Flat search. Retrieval alone took 0.051 seconds. [PDF page 17](https://papers.nips.cc/paper_files/paper/2025/file/4e36d4049fb0fea195a8267c8dcd0824-Paper-Conference.pdf#page=17)

## Limits

Table 2 reports 74.70% RULER accuracy at 128K versus 78.74% for full attention. Building the Llama-3-8B index for a separate 100K context took 788.2 seconds, making prefix reuse important.

## What to test

How many questions per document are needed to beat Flat search in total elapsed time including indexing and prefill at comparable answer accuracy?
