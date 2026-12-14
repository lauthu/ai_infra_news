---
id: "aef4deeda5e396f43d6e61ea"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.mlsys.org/paper_files/paper/2026/hash/71381211d0abef73ed1887b83c4547b1-Abstract-Conference.html"
coverage: "paper"
venue: "MLSys"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving"
version: "MLSys 2026 proceedings PDF"
evidence_url: "https://proceedings.mlsys.org/paper_files/paper/2026/file/71381211d0abef73ed1887b83c4547b1-Paper-Conference.pdf"
sha256: "9952a927bddacf84357322455344471af579f9daf821e77fb21b3260d7c7f8e6"
pages: "15"
design_page: "6"
result_page: "9"
---

# OPKV: A High-Throughput Plugin-Driven Framework for Recallable Sparsity in Paged KV Cache Systems

[MLSys 2026](https://proceedings.mlsys.org/paper_files/paper/2026/hash/71381211d0abef73ed1887b83c4547b1-Abstract-Conference.html) · [MLSys 2026 proceedings PDF](https://proceedings.mlsys.org/paper_files/paper/2026/file/71381211d0abef73ed1887b83c4547b1-Paper-Conference.pdf)

## Bottleneck

Long-context decoding can save GPU memory by offloading key-value pairs, but sparse attention selects individual tokens scattered across many pages. Fetching whole pages amplifies transfers as batches grow, while centralized block tables update too infrequently to support different selections at each layer.

## Mechanism

An OPKV plugin selects token indices for upcoming layers and submits asynchronous requests to a local block manager on each worker. The manager greedily reuses packed pages that contain enough still-needed tokens. Repeated selections across decoding steps allow hot pages to stay on the GPU. The manager gathers missing pairs from the original ordered blocks and packs them into new pages. Original blocks remain accessible until the request ends. Attention waits for outstanding transfers and masks duplicate entries so overlapping pages cannot count a token twice. [PDF page 6](https://proceedings.mlsys.org/paper_files/paper/2026/file/71381211d0abef73ed1887b83c4547b1-Paper-Conference.pdf#page=6)

## Reported evidence

On one 48 GB NVIDIA L40, OPKV increased OPT-6.7B decoding throughput over the InfiniGen prototype by 68.46% at batch size 8 on ShareGPT with 1,920 input and 128 output tokens (Figure 9a). Disabling hot page reuse reduced throughput by 14.25% relative to full OPKV at that batch size (Figure 15). [PDF page 9](https://proceedings.mlsys.org/paper_files/paper/2026/file/71381211d0abef73ed1887b83c4547b1-Paper-Conference.pdf#page=9)

## Limits

Page retrieval runs serially across requests and grows linearly with batch size. The evaluation also changes InfiniGen to layer-level selection without reporting accuracy comparisons.

## What to test

Does OPKV retain its throughput advantage at equal GPU memory budgets when successive decoding steps select largely disjoint tokens?
