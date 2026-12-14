---
id: "7a7db584d78e7bdbb8065f99"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/00a0ebcad584c59dbc439c2af8793638-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | GPU Kernel | LLM Serving"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/00a0ebcad584c59dbc439c2af8793638-Paper-Conference.pdf"
sha256: "8b2c1e3a7f0f4c9643c5239cd67a6e933dab2af2279240dee052c6cc18000007"
pages: "20"
design_page: "5"
result_page: "10"
---

# SALS: Sparse Attention in Latent Space for KV Cache Compression

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/00a0ebcad584c59dbc439c2af8793638-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/00a0ebcad584c59dbc439c2af8793638-Paper-Conference.pdf)

## Bottleneck

Long-context decoding consumes substantial memory bandwidth reading cached keys and values. Rotary position embeddings increase the effective rank of keys, weakening low-rank compression. Compressing keys before rotation preserves more structure but makes reconstructing the entire history increasingly expensive.

## Mechanism

SALS calibrates a shared projection across attention heads using leading eigenvectors of the covariance matrix of unrotated keys. It stores projected keys and quantizes values separately. During decoding, the query and cached keys interact through the leading half of their latent coordinates to rank candidate positions. A fused Triton kernel selects important tokens, reconstructs their keys and applies rotary embeddings before sparse attention. This relies on unrotated scores preserving much of the attention mass in middle layers. The implementation skips sparsification in layers 0, 1 and 31 and retains recent tokens at higher precision. [PDF page 5](https://papers.nips.cc/paper_files/paper/2025/file/00a0ebcad584c59dbc439c2af8793638-Paper-Conference.pdf#page=5)

## Reported evidence

On one Ampere GPU, Table 6 reports attention latency of 0.565 ± 0.013 ms for SALS-12.5% versus 3.230 ms for FlashAttention2 at batch size 16 and 4K tokens. Separately, Table 7 reports 89.47 versus 19.8 tokens per second for GPT-Fast at batch size eight and 32K tokens. The exact GPU and timing model are unspecified. [PDF page 10](https://papers.nips.cc/paper_files/paper/2025/file/00a0ebcad584c59dbc439c2af8793638-Paper-Conference.pdf#page=10)

## Limits

At batch size eight and 1K tokens, SALS-12.5% takes 0.357 ms versus 0.230 ms for FlashAttention2. Selection and reconstruction overhead outweigh the savings.

## What to test

At what context length does SALS improve end-to-end throughput while preserving multi-key retrieval accuracy on the deployment model?
