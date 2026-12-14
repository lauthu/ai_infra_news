---
id: "ebecfc64d4dd0a7fe22b13fe"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3712285.3759820"
coverage: "paper"
venue: "SC"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel"
version: "arXiv:2506.22969v1 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2506.22969v1"
sha256: "529806f168e5e0f9521fe9b02aba9907f214be6297ecb6a90ae9c7581112ae53"
pages: "13"
design_page: "5"
result_page: "10"
---

# SparStencil: Retargeting Sparse Tensor Cores to Scientific Stencil Computations via Structured Sparsity Transformation

[SC 2025](https://doi.org/10.1145/3712285.3759820) · [arXiv:2506.22969v1 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2506.22969v1)

## Bottleneck

Overlapping scientific stencil neighborhoods duplicate input data when mapped to matrix multiplication. Their clustered nonzeros also violate sparse tensor cores’ requirement for two selected positions in every group of four, leaving dense implementations to process substantial padding.

## Mechanism

SparStencil flattens neighborhoods into columns, merges repeated input elements and submatrices, and expands the weights into a staircase pattern. A conflict graph connects weight columns sharing a nonzero row. The compiler pairs compatible columns across blocks and then within unmatched blocks, pairing leftovers with zero columns. Combining two pairs gives at most two nonzeros per four positions. Applying the same permutation to weight columns and input rows preserves the matrix product. The compiler searches layouts using estimated compute and memory costs, then generates kernels that overlap indexed loads with sparse multiplication. [PDF page 5](https://arxiv.org/pdf/2506.22969v1#page=5)

## Reported evidence

Figure 10 reports average FP16 throughput gains of 3.1× over ConvStencil and 6.3× over cuDNN across 79 stencil kernels on NVIDIA A100 without three-step temporal fusion. Separately, Table 3 reports 67.28 GFLOP/s for FP64 Box-2D49P versus 63.93 GFLOP/s for ConvStencil using dense tensor cores. [PDF page 10](https://arxiv.org/pdf/2506.22969v1#page=10)

## Limits

In Figure 7, sparse conversion reduced Box-2D49P performance to 0.79× and 0.90× of the preceding dense stage at problem sizes 256 and 768 because permutation overhead outweighed compute savings.

## What to test

At what grid size does sparse execution outperform the equivalent dense layout over a complete solver run including preprocessing and matching numerical tolerances?
