---
id: "f7d0714a8be2a65f8e4cde06"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3712285.3759772"
coverage: "paper"
venue: "SC"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel"
version: "arXiv:2504.11681v1 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2504.11681v1"
sha256: "e45361dd57091fb717db348716284a12153bf42fb57866231e2b07c39eb7d865"
pages: "12"
design_page: "5"
result_page: "10"
---

# TurboFNO: High-Performance Fourier Neural Operator with Fused FFT-GEMM-iFFT on GPU

[SC 2025](https://doi.org/10.1145/3712285.3759772) · [arXiv:2504.11681v1 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2504.11681v1)

## Bottleneck

Fourier neural operators mix channels only at retained frequencies. Separate transform, filtering, matrix multiplication and padding kernels repeatedly move intermediates through global memory. Fusion is difficult because the transforms group spatial signals while matrix multiplication reduces across channels.

## Mechanism

TurboFNO skips butterfly operations that contribute only to discarded frequencies. In two dimensions, the first transform writes only retained frequencies to global memory, leaving fewer rows for the second. Each thread block batches eight signals across hidden channels to match the matrix multiplication’s reduction tile. It places retained coefficients directly in shared memory as the left operand of the complex matrix multiplication. Thread-dependent address offsets prevent bank conflicts at both handoffs. Once all channels have contributed, the inverse transform reads the result tile from shared memory and treats omitted frequencies as zeros. [PDF page 5](https://arxiv.org/pdf/2504.11681v1#page=5)

## Reported evidence

On one 40 GB NVIDIA A100 PCIe, Figure 18 reports a 50%–105% speedup for the fully fused single-precision 2D spectral pipeline over the PyTorch baseline reproduced in CUDA C with cuFFT and cuBLAS. Panels b–d show only 2%–3% additional improvement over optimized unfused and partially fused variants. [PDF page 10](https://arxiv.org/pdf/2504.11681v1#page=10)

## Limits

The first spatial transform still dominates 2D runtime. The evaluation gives no full-model training times or numerical error measurements.

## What to test

At the target grid size and channel count, does full fusion reduce whole-model latency versus separate pruned transforms while matching PyTorch outputs within tolerance?
