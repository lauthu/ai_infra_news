---
id: "f8ff2d13481a2aaaca2527db"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/cde43c5d698076ae17f3838a80f5a1bc-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Adjacent Research | GPU Kernel"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/cde43c5d698076ae17f3838a80f5a1bc-Paper-Conference.pdf"
sha256: "58b1611f4bccf07f5f66e851439ac7ee541043224bdb28d304587144c98c44da"
pages: "47"
design_page: "2"
result_page: "8"
---

# Reparameterized LLM Training via Orthogonal Equivalence Transformation

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/cde43c5d698076ae17f3838a80f5a1bc-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/cde43c5d698076ae17f3838a80f5a1bc-Paper-Conference.pdf)

## Bottleneck

Directly optimizing language model weights allows their singular values to drift during pretraining. Conventional spectral regularization adds computation to estimate the largest singular value while leaving the rest of the spectrum uncontrolled. Learning dense orthogonal transformations introduces its own memory and computational costs.

## Mechanism

POET starts with normalized Gaussian weights and learns transformations on both sides of each weight matrix. Exact orthogonal transformations change the singular vectors while preserving every singular value. The fully stochastic variant trains small blocks on randomly sampled coordinates. A CUDA kernel reconstructs skew-symmetric matrices from their stored upper triangles, and a truncated Neumann series approximates the inverse in the Cayley transform. Every 400 steps by default, POET folds the transformations into the weights, resets them to identity and resamples coordinates. Resetting limits approximation error as training progresses. [PDF page 2](https://papers.nips.cc/paper_files/paper/2025/file/cde43c5d698076ae17f3838a80f5a1bc-Paper-Conference.pdf#page=2)

## Reported evidence

For LLaMA-1.3B pretrained on 50 billion C4 tokens using eight 80 GB H100 GPUs, Table 2 reports validation perplexity of 13.70 with fully stochastic POET at half sampling versus 14.73 with direct AdamW training. Trainable parameter counts were 406.88 million and 1.21 billion respectively. [PDF page 8](https://papers.nips.cc/paper_files/paper/2025/file/cde43c5d698076ae17f3838a80f5a1bc-Paper-Conference.pdf#page=8)

## Limits

The approximation weakens exact spectrum preservation. Training diverged at Neumann order zero on LLaMA-130M. Table 11 measures a 3.8× speedup against native POET. Training time against AdamW remains unreported.

## What to test

Does POET reach validation perplexity of 14.73 in fewer GPU-hours than tuned AdamW when all transformation and merge costs are included?
