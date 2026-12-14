---
id: "4bc212cdf60c094307c5bdf7"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3712285.3759826"
coverage: "abstract"
venue: "SC"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W4416199122"
sha256: "68919543248fa913d2eac435d25ea2014797e70d31af617237374058efbf53c9"
pages: "1"
design_page: "1"
result_page: "1"
---

# StraGCN: GPU-Accelerated Strassen's Sparse-Dense Matrix Multiplication for Graph Convolutional Network Training

[SC 2025](https://doi.org/10.1145/3712285.3759826) · [OpenAlex abstract](https://api.openalex.org/works/W4416199122)

## Bottleneck

Sparse-dense matrix multiplication makes graph convolutional network training expensive. A GPU implementation of Strassen’s algorithm must address shared-memory locality, repeated submatrix computations and uneven work from irregularly distributed nonzeros.

## Mechanism

StraGCN horizontally fuses GPU kernels to improve shared-memory locality compared with execution across multiple CUDA streams. Because the graph adjacency matrix remains unchanged, it reuses intermediate results derived from its submatrices. Two-stage matrix partitioning addresses load imbalance when nonzeros cluster unevenly. [Abstract](https://api.openalex.org/works/W4416199122)

## Reported evidence

Across an evaluation covering 15 benchmark datasets, StraGCN reports speedups of 2.1× over GNNA, 2.6× over PyG and 3.3× over DGL. The abstract omits the GPU model, aggregation method and whether timings cover multiplication alone or full training. [Abstract](https://api.openalex.org/works/W4416199122)

## Limits

Reusing intermediate results depends on a fixed adjacency matrix. Changing graph structure could require recomputation and reduce the benefit.

## What to test

How much end-to-end training speedup remains when graph updates require rebuilding adjacency-dependent intermediates at different frequencies?
