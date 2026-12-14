---
id: "9ec703a02b4eeb638090cfb3"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3712285.3759867"
coverage: "paper"
venue: "SC"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving"
version: "Public repository copy"
evidence_url: "https://ut-sysml.ece.utexas.edu/publications/prints/sc2025_liakopoulos.pdf"
sha256: "afbfb92c7cc44ffd8c1accdc103783862247c488bd4e86ceb0b747880185377d"
pages: "21"
design_page: "6"
result_page: "9"
---

# MaverIQ: Fingerprint-Guided Extrapolation and Fragmentation-Aware Layering for Intent-Based LLM Serving

[SC 2025](https://doi.org/10.1145/3712285.3759867) · [Public repository copy](https://ut-sysml.ece.utexas.edu/publications/prints/sc2025_liakopoulos.pdf)

## Bottleneck

Serving multiple language models on shared GPUs requires choosing parallelism and compression to meet different latency, cost and accuracy targets. Profiling every configuration is expensive, and equal pipeline partitions can prevent deployment even when aggregate free memory is sufficient.

## Mechanism

MaverIQ profiles models with one and two hidden layers at two output lengths under three reference parallelism configurations. Varying output length separates first-token latency from subsequent token generation time. Varying depth isolates the contribution of repeated layers from fixed work. MaverIQ extrapolates memory and latency, accounts for replicated activations and communication overhead, then ranks configurations by the requested objective. When memory is fragmented, it assigns unequal numbers of layers to GPUs. Forward-only inference exhibited little latency sensitivity to these uneven partitions. [PDF page 6](https://ut-sysml.ece.utexas.edu/publications/prints/sc2025_liakopoulos.pdf#page=6)

## Reported evidence

Figure 11 reports 67–98% lower median latency and 26% higher cluster throughput on average against Accelerate, AlpaServe and its variant that cannot drop models. The experiment replayed Azure’s high-load code trace on eight 48 GB NVIDIA RTX A6000 GPUs with two instances each of Llama-2-13B, Llama-2-7B, Falcon-40B and GPT-J-6B. Absolute median latencies are unavailable in the supplied text. [PDF page 9](https://ut-sysml.ece.utexas.edu/publications/prints/sc2025_liakopoulos.pdf#page=9)

## Limits

For small models, extra fingerprint runs consumed slightly more time and GPU-hours than profiling the full model under selected configurations. Mixed GPU types remain untested.

## What to test

Under bursty arrivals, can uneven placement accommodate more models than equal partitioning while meeting the same 99th-percentile latency target?
