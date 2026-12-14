---
id: "b7f780fa4d4e03b135a53c1a"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1109/HPCA68181.2026.11408479"
coverage: "paper"
venue: "HPCA"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel"
version: "Public repository copy"
evidence_url: "https://ranger.uta.edu/~jiang/publication/Conferences/2026/HPCA26_camera_ready.pdf"
sha256: "2e8491c19dbc8fbda4b91d9a1db08c88e290d4a343e3bb66c8b76bd7bff5d481"
pages: "16"
design_page: "5"
result_page: "8"
---

# Swift: High-Performance Sparse-Dense Matrix Multiplication on GPUs

[HPCA 2026](https://doi.org/10.1109/HPCA68181.2026.11408479) · [Public repository copy](https://ranger.uta.edu/~jiang/publication/Conferences/2026/HPCA26_camera_ready.pdf)

## Bottleneck

GPU threads can load consecutive sparse coefficients yet fetch scattered dense operands because sparse column indices vary irregularly. Processing by column introduces uneven workloads and contention when several columns contribute to the same output entry.

## Mechanism

Swift sorts sparse matrix columns by increasing nonzero count and applies the same permutation to dense matrix rows, preserving the products being summed. It builds successive layers from columns with remaining entries and packs groups of 32 columns into regular blocks. Neighboring warp lanes then read consecutive sparse values and adjacent rows of the column-major dense matrix. Precomputed positions and segment boundaries group products by output row in shared memory, allowing one atomic addition per segment per output column. A separate kernel splits long residual columns into warp-sized pieces to balance work. [PDF page 5](https://ranger.uta.edu/~jiang/publication/Conferences/2026/HPCA26_camera_ready.pdf#page=5)

## Reported evidence

Table I reports geometric mean kernel speedups of 1.66× over ASpT, 51.87× over cuSPARSE 12.2, 3.72× over RoDe and 8.55× over Sputnik on an NVIDIA A100 using 2,757 SuiteSparse matrices and random FP32 dense matrices with 128 columns. Preprocessing is evaluated separately. [PDF page 8](https://ranger.uta.edu/~jiang/publication/Conferences/2026/HPCA26_camera_ready.pdf#page=8)

## Limits

Concentrated nonzeros increase atomic contention. Algorithms 2 and 3 also use column-major and row-major output indexing respectively, without explaining how the implementation reconciles these layouts.

## What to test

For a rectangular output where both kernels contribute to the same entries, does Swift match a reference product element by element within FP32 tolerance?
