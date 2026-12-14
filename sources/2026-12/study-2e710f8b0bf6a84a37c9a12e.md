---
id: "2e710f8b0bf6a84a37c9a12e"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1109/CGO68049.2026.11395213"
coverage: "paper"
venue: "CGO"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems"
version: "CGO 2026 author-hosted PDF"
evidence_url: "https://ant-research.github.io/ace-compiler/assets/FHEFusion_paper.pdf"
sha256: "415e2acfe8e7505263b369bf3b550a190612e48e8e92d66a321c0d8098a24a7e"
pages: "14"
design_page: "6"
result_page: "10"
---

# FHEFusion: Enabling Operator Fusion in FHE Compilers for Depth-Efficient DNN Inference

[CGO 2026](https://doi.org/10.1109/CGO68049.2026.11395213) · [CGO 2026 author-hosted PDF](https://ant-research.github.io/ace-compiler/assets/FHEFusion_paper.pdf)

## Bottleneck

In neural inference under CKKS encryption, each multiplication followed by rescaling consumes a ciphertext level. Redundant masking can therefore trigger expensive bootstrapping. Standard neural network graphs hide ciphertext layout operations, while lowering to rotations and additions obscures the distinction between packing values and summing them.

## Mechanism

FHEFusion represents masking and compaction alongside neural network operators. It searches through compatible neighboring operations for algebraically equivalent fusions. For a quadratic activation, squaring a binary mask leaves it unchanged. The compiler can therefore absorb the mask into the quadratic and linear coefficients while preserving the constant term, saving one multiplication level. When delaying compaction, it updates downstream operators to account for gaps between valid slots. It rejects propagation through convolutions or matrix-vector products when retaining stride-induced gaps would increase the ciphertext polynomial degree. [PDF page 6](https://ant-research.github.io/ace-compiler/assets/FHEFusion_paper.pdf#page=6)

## Reported evidence

On one Intel Xeon Platinum 8369B core, FHEFusion averaged 1.40× inference speedup and reached 3.02× across 13 variants of seven networks against NGRAPH’s folding patterns reimplemented in ANT-ACE (Figures 9 and 10). For LeNet-L on CIFAR-10, multiplicative depth fell from 27 to 13 levels and bootstraps from one to zero (Tables IV and V). [PDF page 10](https://ant-research.github.io/ace-compiler/assets/FHEFusion_paper.pdf#page=10)

## Limits

ResNet20-H still required 18 bootstraps despite reducing depth from 259 to 233 levels. Multicore and GPU timings are unavailable.

## What to test

Does delaying compaction across successive strided convolutions reduce inference latency at matched polynomial degree and classification accuracy?
