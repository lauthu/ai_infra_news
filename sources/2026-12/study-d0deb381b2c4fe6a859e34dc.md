---
id: "d0deb381b2c4fe6a859e34dc"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3779212.3790176"
coverage: "paper"
venue: "ASPLOS"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel"
version: "arXiv:2510.17505v1 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2510.17505v1"
sha256: "8bc5a97f0678ccc17b66b249c4d84e30c7f792e3a74affcd66b8733b34f83d99"
pages: "13"
design_page: "8"
result_page: "11"
---

# Insum: Sparse GPU Kernels Simplified and Optimized with Indirect Einsums

[ASPLOS 2026](https://doi.org/10.1145/3779212.3790176) · [arXiv:2510.17505v1 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2510.17505v1)

## Bottleneck

Sparse point cloud convolution gathers features at irregular coordinates, performs dense channel mixing and scatters contributions to output voxels. Standard TorchInductor matrix multiplication templates prevent fusion with the surrounding accesses, increasing intermediate storage and memory traffic.

## Mechanism

Insum represents sparse values and coordinates as dense arrays accessed through indirect Einsums. For convolution, GroupCOO groups entries by kernel offset so they share a weight matrix. Padding incomplete groups keeps loop bounds fixed. The compiler translates indexed reads, contractions and indexed writes into gathers, dense arithmetic and scatter-adds. Contributions targeting the same output accumulate through addition. A modified TorchInductor recognizes multiplication followed by summation, tiles both output dimensions and emits a Triton dot operation inside the fused kernel. Delaying index broadcasting until each load produces the operand layouts required by Tensor Cores without extra transposes. [PDF page 8](https://arxiv.org/pdf/2510.17505v1#page=8)

## Reported evidence

Table 3 reports a kernel runtime of 0.47 ms for Insum, 1.05 ms for SparseTIR and 253.53 ms for TACO on the conferenceRoom point cloud convolution with 128 channels and FP16 inputs on a 24 GB RTX 3090. [PDF page 11](https://arxiv.org/pdf/2510.17505v1#page=11)

## Limits

Insum spent 9.9 seconds compiling and 4.9 seconds autotuning. Its 0.55 ms format conversion alone exceeds one kernel execution, making reuse important for dynamic inputs.

## What to test

Does Insum retain its latency advantage over hand-written TorchSparse when each incoming point cloud requires fresh format conversion?
