---
id: "fa0ca875cdc345edee605eae"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1109/HPCA68181.2026.11408457"
coverage: "paper"
venue: "HPCA"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training | Other Systems | Collective Communication"
version: "arXiv:2512.12279v1 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2512.12279v1"
sha256: "354b4a1d5601e80d44cd5445a05405b73be45b1e6e4b6e9e175ab618661c80c5"
pages: "22"
design_page: "7"
result_page: "11"
---

# WATOS: Efficient LLM Training Strategies and Architecture Co-Exploration for Wafer-Scale Chip

[HPCA 2026](https://doi.org/10.1109/HPCA68181.2026.11408457) · [arXiv:2512.12279v1 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2512.12279v1)

## Bottleneck

Wafer-scale training must divide limited silicon area and interfaces among compute, memory and interconnects. Early pipeline stages retain more activations than later stages, while large tensor-parallel groups leave mesh links underused. Recomputing activations locally can slow the busiest stage and stall the pipeline.

## Mechanism

WATOS enumerates feasible wafer designs and rejects parallel configurations whose aggregate memory cannot hold weights, gradients and optimizer states. It profiles operator costs and uses dynamic programming from the final pipeline stage backward to minimize the slowest stage’s execution time. When a stage still exceeds local capacity, it transfers checkpoints to dies with spare memory. Placement penalizes routes that overlap pipeline traffic. A genetic search then revisits recomputation choices, stage locations and memory assignments together. [PDF page 7](https://arxiv.org/pdf/2512.12279v1#page=7)

## Reported evidence

Figure 16 reports simulated training throughput across Llama2-30B, Llama3-70B, GShard-137B and GPT-175B on the 56-die Config 3 wafer. WATOS achieved up to 2.74× the floating-point throughput of Megatron-wafer and up to 1.53× that of Cerebras weight streaming. The abstract describes these figures as averages. The peak workloads, batch sizes and sequence lengths are unspecified. [PDF page 11](https://arxiv.org/pdf/2512.12279v1#page=11)

## Limits

Recomputation can inflate floating-point throughput. The simulated advantage also depends on hiding remote checkpoint transfers behind memory accesses.

## What to test

On a physical wafer training GPT-175B, does checkpoint redistribution reduce iteration time when transfers compete with tensor-parallel collectives?
