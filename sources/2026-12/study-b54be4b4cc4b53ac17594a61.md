---
id: "b54be4b4cc4b53ac17594a61"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3789240.3829204"
coverage: "paper"
venue: "SIGCOMM"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Collective Communication | GPU Kernel | Distributed Training"
version: "arXiv:2604.27844v1 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2604.27844v1"
sha256: "2b6e922e8b308e0d19a72f668ab8fcfde6fe8f65a1a9e7a9583ff16adae62923"
pages: "14"
design_page: "6"
result_page: "10"
---

# ZipCCL: Efficient Lossless Data Compression of Communication Collectives for Accelerating LLM Training

[SIGCOMM 2026](https://doi.org/10.1145/3789240.3829204) · [arXiv:2604.27844v1 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2604.27844v1)

## Bottleneck

Lossless compression can reduce communication volume during distributed language model training, but compression kernels, data rearrangement and synchronization can consume more time than transmission saves. Uneven expert workloads further delay collective transfers.

## Mechanism

ZipCCL estimates a seven-exponent window from the tensor standard deviation under a Gaussian assumption, avoiding histogram construction. GPU kernels preserve BF16 sign and mantissa bits and encode common exponents in three bits. Code zero identifies exceptions whose original eight-bit exponents are stored separately and located through warp-level prefix sums. This preserves exact reconstruction. Aligned worker chunks and separate exponent bit arrays support vectorized accesses. For imbalanced expert workloads, workers exchange fixed-size data before negotiating variable exception sizes, allowing early workers to communicate while others compute. A cost model selects native Reduce-Scatter when compressed All-to-All followed by local reduction would be slower. [PDF page 6](https://arxiv.org/pdf/2604.27844v1#page=6)

## Reported evidence

Section 6.2 reports 1.13× end-to-end training speedups on 16 H800 GPUs with 400 Gb/s networking for both 16-layer Qwen3-MoE over Megatron-LM and Llama3-8B over TorchTitan, using NCCL baselines. In the separate RTX A6000 experiments, Llama3-8B achieved 1.35× faster All-Gather and 1.18× faster training in Figures 10 and 9. [PDF page 10](https://arxiv.org/pdf/2604.27844v1#page=10)

## Limits

Broader exponent distributions increase exception traffic. The normality study samples only one Llama3-8B layer. The main testbed description also conflicts over GPU count, specifying 64 GPUs across four eight-GPU nodes.

## What to test

At what exception rate does ZipCCL cease to improve Llama3-8B training step time over NCCL on the 16 H800 GPUs?
