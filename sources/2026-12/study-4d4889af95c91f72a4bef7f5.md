---
id: "4d4889af95c91f72a4bef7f5"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.mlr.press/v267/sudusinghe25a.html"
coverage: "paper"
venue: "ICML"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel | Other Systems"
version: "ICML 2025 proceedings PDF"
evidence_url: "https://raw.githubusercontent.com/mlresearch/v267/main/assets/sudusinghe25a/sudusinghe25a.pdf"
sha256: "5efffc9acaaa4f2434f12d46ee0ed156f54536fc874fd45b0529e59235e674cb"
pages: "18"
design_page: "5"
result_page: "8"
---

# COGNATE: Acceleration of Sparse Tensor Programs on Emerging Hardware using Transfer Learning

[ICML 2025](https://proceedings.mlr.press/v267/sudusinghe25a.html) · [ICML 2025 proceedings PDF](https://raw.githubusercontent.com/mlresearch/v267/main/assets/sudusinghe25a/sudusinghe25a.pdf)

## Bottleneck

The fastest sparse matrix kernel schedule depends on where nonzeros occur. Collecting runtime labels for emerging accelerators can require weeks of simulation per configuration, while differences in scheduling controls complicate transfer from inexpensive CPU measurements.

## Mechanism

COGNATE maps comparable scheduling decisions into shared features. For example, it approximates CPU loop splitting and ordering with SPADE tile sizes and synchronization barriers. When CPU and GPU loop nests differ, it inserts unit-length loop segments to align their representations. A separate autoencoder for each target and operation compresses hardware-specific settings into a fixed-size vector. Sparse convolutions extract features from the matrix pattern. A predictor combines these features with both configuration representations and learns to rank schedules by runtime. The main experiments pretrain on 100 CPU matrices and fine-tune on five target matrices, sampling 100 configurations per matrix. [PDF page 5](https://raw.githubusercontent.com/mlresearch/v267/main/assets/sudusinghe25a/sudusinghe25a.pdf#page=5)

## Reported evidence

Across 715 held-out SuiteSparse matrices, Section 4.3 reports a geometric mean speedup of 1.03× over default SparseTIR for sparse matrix–dense matrix multiplication on an NVIDIA A100. Timing five recommendations and selecting the fastest raised this to 1.17×. Section 4.2 reports corresponding speedups of 1.40× and 1.47× over default SPADE in simulation. [PDF page 8](https://raw.githubusercontent.com/mlresearch/v267/main/assets/sudusinghe25a/sudusinghe25a.pdf#page=8)

## Limits

The search covered approximately 300 GPU configurations and 256 SPADE configurations. The best-of-five results omit the total time spent evaluating candidates.

## What to test

How many repeated multiplications on a new matrix are needed to recover the cost of testing five schedules on the A100?
