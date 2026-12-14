---
id: "6daf27b0a9ca34c299e3709a"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.mlsys.org/paper_files/paper/2026/hash/73ba81c7b25134a559c8a9c39ec1a4c3-Abstract-Conference.html"
coverage: "paper"
venue: "MLSys"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Collective Communication | GPU Kernel | LLM Serving"
version: "MLSys 2026 proceedings PDF"
evidence_url: "https://proceedings.mlsys.org/paper_files/paper/2026/file/73ba81c7b25134a559c8a9c39ec1a4c3-Paper-Conference.pdf"
sha256: "510dae087a5bad6dabdb4752334927190cf833bb9e73ca59ac37d61d072c96d3"
pages: "21"
design_page: "8"
result_page: "2"
---

# TokenWeave: Efficient Compute-Communication Overlap for Distributed LLM Inference

[MLSys 2026](https://proceedings.mlsys.org/paper_files/paper/2026/hash/73ba81c7b25134a559c8a9c39ec1a4c3-Abstract-Conference.html) · [MLSys 2026 proceedings PDF](https://proceedings.mlsys.org/paper_files/paper/2026/file/73ba81c7b25134a559c8a9c39ec1a4c3-Paper-Conference.pdf)

## Bottleneck

Tensor-parallel inference places two AllReduce operations per transformer block on the critical path and repeats normalization on every GPU. Splitting small interactive batches to hide communication can introduce partially occupied GPU execution waves that erase the savings.

## Mechanism

TokenWeave partitions ReduceScatter at token boundaries so each GPU receives complete embeddings for its assigned tokens. A fused kernel uses NVSHARP for reduction, adds the residual, computes RMSNorm from the reduced values and multicasts normalized vectors through Multimem for AllGather. Offline profiling selects a two-way token split to avoid extra execution waves. Separate streams overlap one split’s collective with the other’s computation. Prefix attention runs before dependent suffix attention. Small batches retain fusion without splitting. [PDF page 8](https://proceedings.mlsys.org/paper_files/paper/2026/file/73ba81c7b25134a559c8a9c39ec1a4c3-Paper-Conference.pdf#page=8)

## Reported evidence

On an eight-H100 DGX, Table 1 reports 75.71 µs for the fused kernel at 1,024 bfloat16 tokens and hidden size 8,192, versus 104.67 µs for sequential AllReduce and RMSNorm, a 1.38× speedup. For Llama-3.3-70B prefill at 1,024 tokens on the same hardware, Figure 2 reports a 1.2× latency speedup over vLLM-Multimem. [PDF page 2](https://proceedings.mlsys.org/paper_files/paper/2026/file/73ba81c7b25134a559c8a9c39ec1a4c3-Paper-Conference.pdf#page=2)

## Limits

Full overlap slowed Mixtral-8x22B at 1K and 2K tokens because expert routing left smaller, memory-bound computations. The implementation supports only bfloat16.

## What to test

For mixed prefill and decode traffic, at what token count does overlap outperform fusion alone without increasing 99th-percentile inter-token latency?
