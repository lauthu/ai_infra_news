---
id: "6ff21d5332dbf38f2efdef20"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3830418.3843908"
coverage: "paper"
venue: "SOSP"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel | LLM Serving"
version: "arXiv:2603.24595v2 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2603.24595v2"
sha256: "661ed8abca4b158ca22192455ec94f420042d07aca1aad6c51a8774cd5e05281"
pages: "16"
design_page: "6"
result_page: "11"
---

# M2K: Making the Model-Kernel Interface Explicit for Reliable CUDA Kernel Verification

[SOSP 2026](https://doi.org/10.1145/3830418.3843908) · [arXiv:2603.24595v2 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2603.24595v2)

## Bottleneck

In batched language model inference, model architecture fixes some tensor dimensions while requests determine others. Checking CUDA kernels in isolation admits shapes that models never produce, while small runtime tests cover too few launch configurations to establish memory safety.

## Mechanism

HFProbe substitutes tracing stubs for GPU operations while preserving tensor shapes and types. It groups invocations by call stack so that different uses of one kernel retain separate constraints. Across runs it identifies fixed dimensions, equalities and relationships to token count. cuKLEE carries these constraints through the launch wrapper, represents tensors as separate memory regions and models thread identifiers symbolically. M2K then checks whether the framework accepts the workload and estimates whether it fits GPU memory. [PDF page 6](https://arxiv.org/pdf/2603.24595v2#page=6)

## Reported evidence

Table 6 evaluates cuKLEE alone because most historical reports lacked model information. On simplified vLLM kernels, cuKLEE identified 19 of 20 known bugs, versus 5 for GKLEE, 3 for ESBMC-GPU and 0 for Honeycomb. On original kernels it identified 15 of 20. The baselines could not run directly on those kernels. Most experiments used a Xeon Silver 4110 server, with no separate hardware specification for this comparison. [PDF page 11](https://arxiv.org/pdf/2603.24595v2#page=11)

## Limits

Zero-filled substitute tensors lose information between kernel calls, accounting for six of nine false positives in the full evaluation.

## What to test

What fraction of valid calls from held-out inference runs with real weights satisfy the inferred constraints at each call site?
