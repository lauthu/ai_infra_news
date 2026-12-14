---
id: "a22a0ffda706fd5266ed6377"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/osdi25/presentation/huang-songlin"
coverage: "paper"
venue: "OSDI"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel"
version: "OSDI 2025 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/osdi25-huang-songlin.pdf"
sha256: "a1b6041fafbb05bcad2171ed85cf677f9cf342ebe90ce81e81c2cf1f1f7ef0fc"
pages: "26"
design_page: "6"
result_page: "12"
---

# Neutrino: Fine-grained GPU Kernel Profiling via Programmable Probing

[OSDI 2025](https://www.usenix.org/conference/osdi25/presentation/huang-songlin) · [OSDI 2025 proceedings PDF](https://www.usenix.org/system/files/osdi25-huang-songlin.pdf)

## Bottleneck

Whole-kernel timings and sampled hardware counters cannot reconstruct which GPU threads accessed particular addresses at particular times. Capturing those events inside attention and matrix multiplication kernels risks changing the scheduling and memory behavior under investigation.

## Mechanism

Neutrino intercepts kernel launches, extracts parallel assembly, inserts probes at selected instructions and reassembles the kernel. Separate logical registers let probes in the same thread share intermediate values, such as a starting timestamp, without overwriting application registers. Thread and block indices assign each writer a private output segment, avoiding contention over trace storage. For timing events shared by a warp, only its leader writes a record. A preliminary counting pass can determine buffer capacity for pure kernels with unknown event counts. The resulting memory timeline groups accesses by page and physical time, using density to expose concurrent activity. [PDF page 6](https://www.usenix.org/system/files/osdi25-huang-songlin.pdf#page=6)

## Reported evidence

Table 3 reports PyTorch softmax latency of 1.0004× the uninstrumented kernel time with block scheduling probes and 13.1630× with memory tracing. Appendix A specifies an NVIDIA A100 for reproducing this benchmark. The softmax input shape is unspecified. These measurements exclude host setup and trace export. [PDF page 12](https://www.usenix.org/system/files/osdi25-huang-songlin.pdf#page=12)

## Limits

Even lightweight probes can change instruction ordering during reassembly. Matching numerical outputs cannot establish that the original execution schedule survived instrumentation.

## What to test

Does the Triton FlashAttention-2 configuration ranked fastest under lightweight profiling remain fastest when measured without probes on identical inputs?
