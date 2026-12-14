---
id: "686e6cd6ad7bc98553e03e9d"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3669940.3707220"
coverage: "paper"
venue: "ASPLOS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training"
version: "arXiv:2406.17145v2 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2406.17145v2"
sha256: "2c606cbad0a6088830e78139529098b0fa3472d5255ac46af7bc96982b466adb"
pages: "15"
design_page: "8"
result_page: "12"
---

# GraphPipe: Improving Performance and Scalability of DNN Training with Graph Pipeline Parallelism

[ASPLOS 2025](https://doi.org/10.1145/3669940.3707220) · [arXiv:2406.17145v2 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2406.17145v2)

## Bottleneck

Sequential pipeline training serializes independent branches in multimodal and recommendation models. The deeper pipeline extends warm-up and draining, forces early stages to retain more activations and restricts the micro-batch sizes available for efficient GPU execution.

## Mechanism

GraphPipe decomposes the computation graph into serial and parallel subgraphs. Binary search sets a target time per sample for the slowest stage, and dynamic programming tests partitions, device assignments and micro-batch sizes against that bound. Independent branches execute concurrently. The scheduler traverses stages backward because activation storage depends on when downstream stages return gradients. When branches impose different requirements on a shared source, it takes the larger in-flight micro-batch count. It schedules backward passes as early as dependencies permit and rejects schedules exceeding device memory. [PDF page 8](https://arxiv.org/pdf/2406.17145v2#page=8)

## Reported evidence

In Section 7.5, GraphPipe achieved 20% higher training throughput than sequential pipeline parallelism on a synthetic two-branch Transformer using eight Summit V100 GPUs. With identical model partitions, pipeline depth fell from eight to four and micro-batch size rose from two to four samples. Separately, Table 1 reports four-GPU multimodal Transformer planning times on an Apple M1 Max of 0.12 seconds for GraphPipe and 2.57 seconds for PipeDream. [PDF page 12](https://arxiv.org/pdf/2406.17145v2#page=12)

## Limits

Appendix A.3 shows little throughput advantage on a sequential Transformer. The synthetic case study omits absolute throughput figures.

## What to test

How much throughput advantage survives when one branch dominates computation and the remaining branches finish substantially earlier?
