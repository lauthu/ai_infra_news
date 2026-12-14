---
id: "bcfe6dbda94c8365e04245e4"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1109/HPCA68181.2026.11408526"
coverage: "abstract"
venue: "HPCA"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | Other Systems"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W7133508609"
sha256: "5747d72a0afd63972c53761b7fb4f44c57a50e40050a8bbe7d9c375704baccb3"
pages: "1"
design_page: "1"
result_page: "1"
---

# Characterizing Cloud-Native LLM Inference at Bytedance and Exposing Optimization Challenges and Opportunities for Future AI Accelerators

[HPCA 2026](https://doi.org/10.1109/HPCA68181.2026.11408526) · [OpenAlex abstract](https://api.openalex.org/works/W7133508609)

## Bottleneck

Selecting cost-effective inference accelerators is difficult when production workload characteristics and accelerator behavior are poorly understood. Hardware designers consequently have limited evidence about which constraints matter for cloud inference.

## Mechanism

ByteDance characterizes workloads from its Doubao application and proposes XPU-Perf to evaluate accelerators at instruction, operator and model levels. These levels provide a way to examine whether differences in individual operations carry through to complete model execution. [Abstract](https://api.openalex.org/works/W7133508609)

## Reported evidence

The study compares four accelerators and identifies opportunities for architectural and scheduling improvements. The abstract provides no device names, numerical comparisons, workload breakdown or performance ranking. [Abstract](https://api.openalex.org/works/W7133508609)

## Limits

The relationship between production traffic and benchmark inputs remains unspecified, limiting conclusions about serving cost. The framework’s public release is described as planned.

## What to test

Does the accelerator ranking from XPU-Perf predict cost per generated token under a fixed tail latency target on held-out Doubao traffic?
