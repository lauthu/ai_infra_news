---
id: "133fa2589180aa6e0f9eceaf"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3689031.3717460"
coverage: "abstract"
venue: "EuroSys"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W4408846943"
sha256: "fd5d31ee1f177bf059f410cd97fed7e155ea2bbb56c4d7f54934fd6d2c6ce082"
pages: "1"
design_page: "1"
result_page: "1"
---

# Groot: Graph-Centric Row Reordering with Tree for Sparse Matrix Multiplications on Tensor Cores

[EuroSys 2025](https://doi.org/10.1145/3689031.3717460) · [OpenAlex abstract](https://api.openalex.org/works/W4408846943)

## Bottleneck

Irregular sparse matrices limit computational intensity when Tensor Cores execute sparse matrix multiplication and sampled dense products. The authors establish that globally minimizing row differences is NP-hard.

## Mechanism

Groot represents rows as nodes in a nearest-neighbor graph that captures local similarities. It extracts a minimum spanning tree to incorporate the matrix’s broader structure, then traverses the tree to produce a row permutation that approximates the global objective. [Abstract](https://api.openalex.org/works/W4408846943)

## Reported evidence

On real-world datasets, Groot reports average Tensor Core speedups over existing reordering algorithms of 1.8× for sparse matrix–matrix multiplication and 2.0× for sampled dense–dense matrix multiplication. [Abstract](https://api.openalex.org/works/W4408846943)

## Limits

The abstract omits GPU models, named comparators and whether timings include graph construction and tree extraction. Preprocessing could dominate when a sparsity pattern sees little reuse.

## What to test

How many multiplications with the same sparsity pattern are needed for Groot to beat the fastest competing ordering in total elapsed time, including preprocessing?
