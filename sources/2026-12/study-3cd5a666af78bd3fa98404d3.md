---
id: "3cd5a666af78bd3fa98404d3"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3712285.3759809"
coverage: "abstract"
venue: "SC"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W4416203937"
sha256: "2a0ddf5379a8f31d41fc38e3e8197585ae7f37a860053202926b1b3e78d06a53"
pages: "1"
design_page: "1"
result_page: "1"
---

# MXBLAS: Accelerating 8-bit Deep Learning with a Unified Micro-Scaled GEMM Library

[SC 2025](https://doi.org/10.1145/3712285.3759809) · [OpenAlex abstract](https://api.openalex.org/works/W4416203937)

## Bottleneck

Eight-bit microscaled matrix multiplication uses diverse scaling patterns and granularities. Model-specific implementations tie individual problems to particular kernels, handle promotion inefficiently and can overlook quantization costs.

## Mechanism

MXBLAS represents different promotion patterns through templates. At runtime it matches templates, prunes candidate configurations and tunes the remaining kernels. It then incorporates quantization into the matrix multiplication epilogue so computation and output storage can be optimized together. [Abstract](https://api.openalex.org/works/W4416203937)

## Reported evidence

MXBLAS reports an average performance improvement of 33% over existing microscaled matrix multiplication libraries. The abstract provides no baseline names, GPU models, matrix dimensions, format breakdown or averaging procedure. [Abstract](https://api.openalex.org/works/W4416203937)

## Limits

The average leaves variation across scaling formats unresolved. Runtime generation and tuning costs could affect workloads that encounter many distinct shapes with little reuse.

## What to test

When compilation, tuning and quantization are included, how many repeated calls per shape are needed for MXBLAS to outperform the strongest baseline?
