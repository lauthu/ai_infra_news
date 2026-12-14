---
id: "b787ed4b07b6327fc18f20dc"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3718958.3750506"
coverage: "paper"
venue: "SIGCOMM"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | Collective Communication"
version: "Public repository copy"
evidence_url: "https://chaojin0310.github.io/files/papers/SIGCOMM25-MegaScale-Infer.pdf"
sha256: "210556a46abfc87dd6386f081ecce8d64e191bb05fb5d0d7ce87862d829e314e"
pages: "17"
design_page: "5"
result_page: "10"
---

# MegaScale-Infer: Efficient Mixture-of-Experts Model Serving with Disaggregated Expert Parallelism

[SIGCOMM 2025](https://doi.org/10.1145/3718958.3750506) · [Public repository copy](https://chaojin0310.github.io/files/papers/SIGCOMM25-MegaScale-Infer.pdf)

## Bottleneck

Sparse expert routing leaves each expert with too few decoding tokens to reuse its weights efficiently. GPU memory and response latency constrain batch growth, while separating attention from experts introduces two network transfers per layer and additional idle time.

## Mechanism

MegaScale-Infer replicates attention across nodes and distributes experts across a separate GPU pool. Each expert aggregates tokens from multiple attention replicas. A pipeline alternates micro-batches between the two pools, respecting each micro-batch’s dependency on returned expert outputs before its next attention layer. A performance model balances stage times and selects batch sizes under memory and latency constraints. When one-way communication exceeds half the slower stage’s computation time but remains shorter than that stage, the model requires four micro-batches to hide communication. A custom library coordinates direct transfers between registered GPU buffers through the CPU. [PDF page 5](https://chaojin0310.github.io/files/papers/SIGCOMM25-MegaScale-Infer.pdf#page=5)

## Reported evidence

Figure 8(a) reports that on 80 GB NVIDIA Ampere GPUs, the 317-billion-parameter Scaled-MoE achieved 1.90× the decoding tokens per second per GPU of TensorRT-LLM and 7.11× those of vLLM under a 150 ms inter-token target. Including prefill, the maximum throughput gain across models was 1.18×. [PDF page 10](https://chaojin0310.github.io/files/papers/SIGCOMM25-MegaScale-Infer.pdf#page=10)

## Limits

Pipeline overlap improves aggregate throughput without shortening an individual micro-batch’s dependency chain. Reported mean token intervals leave tail latency compliance unresolved.

## What to test

Does the throughput advantage survive rapidly changing expert popularity while keeping the 99th-percentile token interval below 150 ms?
