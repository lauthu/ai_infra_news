---
id: "1bd68ddc709f195c72b71fb7"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1109/HPCA61900.2025.00075"
coverage: "paper"
venue: "HPCA"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel | Other Systems"
version: "Public repository copy"
evidence_url: "https://chenzhangsjtu.github.io/files/2025-HPCA.pdf"
sha256: "88710cdce4036fbf0d2eaa9a62c46baf727f5c5412a10e4a8be35543a8b59870"
pages: "14"
design_page: "8"
result_page: "10"
---

# TB-STC: Transposable Block-wise N: M Structured Sparse Tensor Core

[HPCA 2025](https://doi.org/10.1109/HPCA61900.2025.00075) · [Public repository copy](https://chenzhangsjtu.github.io/files/2025-HPCA.pdf)

## Bottleneck

Pruning along one dimension restricts which weights survive when training uses a matrix and its transpose. Allowing each block to choose its pruning direction and density improves flexibility but creates uneven row lengths, redundant memory accesses and idle multipliers during sparse matrix multiplication.

## Mechanism

The algorithm divides an unstructured pruning mask into 8 × 8 blocks and chooses a retention count for each. It constructs row-wise and column-wise masks and retains whichever disagrees with the reference at fewer positions. TB-STC records each block’s orientation, retention count and storage offset. Its codec passes row-compressed blocks through and queues column-compressed values by index to reconstruct rows. Because each block contains a multiple of eight nonzeros, the scheduler can pack short rows together while configurable reduction nodes keep their partial sums separate. [PDF page 8](https://chenzhangsjtu.github.io/files/2025-HPCA.pdf#page=8)

## Reported evidence

At matched accuracy across ResNet-50, BERT and OPT-6.7B, Figure 13 reports a 1.22× end-to-end inference speedup and a 1.62× improvement in energy-delay product over HighLight. The authors used cycle simulation and power modeling for 7 nm designs with equal peak compute, on-chip capacity and 64 GB/s off-chip bandwidth. [PDF page 10](https://chenzhangsjtu.github.io/files/2025-HPCA.pdf#page=10)

## Limits

Matching accuracy allows TB-STC to prune more weights, so the end-to-end comparison combines algorithmic and hardware gains. At very high sparsity, the specialized SGCN accelerator can outperform it.

## What to test

How much of the speedup over HighLight survives at identical per-layer sparsity and memory bandwidth on OPT-6.7B?
