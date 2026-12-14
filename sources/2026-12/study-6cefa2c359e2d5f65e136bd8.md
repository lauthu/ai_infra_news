---
id: "6cefa2c359e2d5f65e136bd8"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/686433adca9a58adb84b9517ce12a511-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training | Collective Communication"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/686433adca9a58adb84b9517ce12a511-Paper-Conference.pdf"
sha256: "10761d17198dd4e35506656dffd9c743bfe79517754d8634d58d818d696402e4"
pages: "20"
design_page: "5"
result_page: "9"
---

# Mixtures of Subspaces for Bandwidth Efficient Context Parallel Training

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/686433adca9a58adb84b9517ce12a511-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/686433adca9a58adb84b9517ce12a511-Paper-Conference.pdf)

## Bottleneck

Context-parallel pretraining distributes sequence chunks across GPUs, but local queries require keys and values from every chunk at each attention layer. Exchanging full activations overwhelms low-bandwidth links, while fixed low-rank projections can discard directions needed by particular inputs.

## Mechanism

After uncompressed training on shorter sequences, each node caches a basis derived from principal components of its attention weights. A learned linear head predicts a rotation angle from each chunk’s mean activation. Using a shared generator and a second-order approximation for small angles, the sender rotates the basis and projects keys and values into it. Peers receive the compressed coordinates and angle, reconstruct the corresponding basis and recover approximate activations for local attention. Values receive less aggressive compression because their observed stable rank is higher. Attention weights are averaged every 200 steps. [PDF page 5](https://papers.nips.cc/paper_files/paper/2025/file/686433adca9a58adb84b9517ce12a511-Paper-Conference.pdf#page=5)

## Reported evidence

Table 2 reports 55,000 versus 2,700 tokens per second for compressed and uncompressed decentralized context parallelism at 300 Mbps, using eight A100 GPUs, an 800M-parameter model and 132K-token sequences. Centralized training at 100 Gbps reached 56,000 tokens per second. After 16B training tokens, FineWeb validation perplexity was 17.06 versus 17.18 centrally. [PDF page 9](https://papers.nips.cc/paper_files/paper/2025/file/686433adca9a58adb84b9517ce12a511-Paper-Conference.pdf#page=9)

## Limits

Uncompressed low-bandwidth training was never completed. Table 1 shows that increasing value compression from 95% to 98% raised FineWeb perplexity from 22.64 to 24.74 after 10,000 steps.

## What to test

Across multiple training seeds, does compression preserve retrieval accuracy when relevant evidence is separated by more than 100,000 tokens?
