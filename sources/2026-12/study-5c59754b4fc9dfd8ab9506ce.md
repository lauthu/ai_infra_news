---
id: "5c59754b4fc9dfd8ab9506ce"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.mlsys.org/paper_files/paper/2026/hash/37e44c4b5321605735be9761f9b758fc-Abstract-Conference.html"
coverage: "paper"
venue: "MLSys"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel | LLM Serving"
version: "MLSys 2026 proceedings PDF"
evidence_url: "https://proceedings.mlsys.org/paper_files/paper/2026/file/37e44c4b5321605735be9761f9b758fc-Paper-Conference.pdf"
sha256: "70ac15581ab5d6589cdcd5fad8b8d3a197429d8c53a971145b3caffa1e3fe7ae"
pages: "49"
design_page: "6"
result_page: "11"
---

# FlashInfer-Bench: Building the Virtuous Cycle for AI-driven LLM Systems

[MLSys 2026](https://proceedings.mlsys.org/paper_files/paper/2026/hash/37e44c4b5321605735be9761f9b758fc-Abstract-Conference.html) · [MLSys 2026 proceedings PDF](https://proceedings.mlsys.org/paper_files/paper/2026/file/37e44c4b5321605735be9761f9b758fc-Paper-Conference.pdf)

## Bottleneck

Generated GPU kernels can perform well on synthetic inputs yet lose their advantage on serving workloads with uneven sequence lengths and varying precision. Validating candidates and integrating them into inference engines adds substantial engineering work.

## Mechanism

FlashInfer Trace binds an operator’s reference semantics and tensor constraints to concrete workloads, implementations and evaluation records. The benchmark checks deterministic outputs elementwise, allows a specified fraction of low-precision outliers and tests sampling distributions against their expected probabilities. It also rejects samples outside the permitted mask. Before serving starts, the dispatcher filters candidates by numerical error and indexes the fastest qualifying implementation for each workload key. Runtime arguments select the implementation, with the original operator available as a fallback when no match exists. [PDF page 6](https://proceedings.mlsys.org/paper_files/paper/2026/file/37e44c4b5321605735be9761f9b758fc-Paper-Conference.pdf#page=6)

## Reported evidence

Figure 8 reports isolated fused add RMSNorm latency at batch 64 and hidden size 4,096 of 0.0112 ms for FlashInfer versus 0.0160 ms for Gemini-2.5-Pro Triton. Corresponding SGLang request latencies serving Llama-3.1-8B-Instruct were 934 and 939 ms. Kernel evaluation used an NVIDIA B200. The serving GPU and sequence lengths are unspecified. [PDF page 11](https://proceedings.mlsys.org/paper_files/paper/2026/file/37e44c4b5321605735be9761f9b758fc-Paper-Conference.pdf#page=11)

## Limits

The serving comparison averages only four requests after warmup. It provides little evidence about tail latency or changing traffic distributions.

## What to test

Does dynamic substitution reduce 99th-percentile request latency against native FlashInfer under previously unseen mixtures of sequence lengths and concurrency?
