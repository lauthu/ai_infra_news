---
id: "90343c3edf1ee16ad3acb5c5"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3808267"
coverage: "abstract"
venue: "PLDI"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel | LLM Serving"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W7163936526"
sha256: "51524b5e0b5519ef8362b82641d316bf5421be13f20ef72c4d4a163d717b9991"
pages: "1"
design_page: "1"
result_page: "1"
---

# Compiling Strassen-like Matrix Multiplication Algorithms to Fast CUDA Kernels

[PLDI 2026](https://doi.org/10.1145/3808267) · [OpenAlex abstract](https://api.openalex.org/works/W7163936526)

## Bottleneck

Recursive Strassen-like multiplication reduces arithmetic complexity, but excessive memory accesses and poor overlap between loads and computation can prevent efficient GPU execution.

## Mechanism

SubCuber constructs the algorithm’s dependency graph, selects kernel schedules and chooses fusion strategies according to recursion depth, matrix dimensions and GPU. Two CUDA kernels reduce input loads and overlap remaining loads with computation. The abstract does not specify the schedule selection criteria. [Abstract](https://api.openalex.org/works/W7163936526)

## Reported evidence

For single- and half-precision matrix multiplication on NVIDIA A100 and H200 GPUs, SubCuber reports gains over Cutlass and cuBLAS of up to 12% with one recursion level and 22% with two. Inference workloads from Phi-4 14B, Qwen-3 32B and LLaMA-3 405B show up to 16% faster matrix multiplication. [Abstract](https://api.openalex.org/works/W7163936526)

## Limits

The abstract omits winning matrix dimensions and per-device results. The language model comparison establishes no end-to-end inference speedup.

## What to test

Does replacing conventional multiplication with SubCuber reduce request latency across the actual distribution of matrix shapes in the target model?
