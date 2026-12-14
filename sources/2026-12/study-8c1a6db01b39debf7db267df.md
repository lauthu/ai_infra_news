---
id: "8c1a6db01b39debf7db267df"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.23919/ISC.2026.11520474"
coverage: "paper"
venue: "ISC High Performance"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel | Other Systems"
version: "arXiv:2603.09038v2 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2603.09038v2"
sha256: "f2c767b3168b4d04bcc7d1b936639a543f63596799842ac098d3d7ad6a94c170"
pages: "12"
design_page: "7"
result_page: "10"
---

# Accelerating High-Order Finite Element Simulations at Extreme Scale with FP64 Tensor Cores

[ISC High Performance 2026](https://doi.org/10.23919/ISC.2026.11520474) · [arXiv:2603.09038v2 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2603.09038v2)

## Bottleneck

In MFEM’s tsunami wave solver, the original partial assembly kernel assigns one output per thread. Repeated input loads consume 97% of shared memory bandwidth on GH200 while the FP64 pipeline is active only 14% of the time. The inverse problem requires double precision.

## Mechanism

The kernel factors each three-dimensional basis contraction into three small matrix products. Threads share input fragments within a warp so each operand element is loaded once per warp for a tensor core instruction. For a 25×4 by 4×5 product, four warps cover the rows and swap the mapping of columns 1 and 2 to avoid bank conflicts. Cyclically reordering intermediate tensors keeps the next contracted index contiguous. Fusing the two operator applications halves traffic for precomputed quadrature data. [PDF page 7](https://arxiv.org/pdf/2603.09038v2#page=7)

## Reported evidence

At 540 million degrees of freedom on one NVIDIA GH200, Table VI reports kernel throughput of 18.73 billion degrees of freedom per second for original partial assembly, 24.04 with fusion alone, 25.27 with tensor cores alone and 36.15 with both. Separately, solver strong scaling efficiency reached 86–91% across implementations from 144 to 9,216 GH200s. [PDF page 10](https://arxiv.org/pdf/2603.09038v2#page=10)

## Limits

Irregular dimensions waste arithmetic on partially occupied tensor core tiles. The paper gives no matched speedup for the complete offline tsunami precomputation.

## What to test

At a different polynomial order, does retuning the lane mappings still shorten complete timesteps at fixed solution accuracy?
