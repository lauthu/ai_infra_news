---
id: "7da9ba7186ee315ce7f0a570"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3712285.3759834"
coverage: "abstract"
venue: "SC"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W4416146691"
sha256: "0e0e4acf2abc8022c3d75662e7d3ea955b2c417bd6eeab99099c252111dfe845"
pages: "1"
design_page: "1"
result_page: "1"
---

# Towards Efficient LLM Inference via Collective and Adaptive Speculative Decoding

[SC 2025](https://doi.org/10.1145/3712285.3759834) · [OpenAlex abstract](https://api.openalex.org/works/W4416146691)

## Bottleneck

Low draft acceptance leaves the target model paying substantial verification costs while advancing by few tokens. Increasing speculation length can compound that expense.

## Mechanism

Smurfs combines predictions from multiple small models by majority vote across tasks. It pipelines drafting with target-model verification and adjusts speculation length at runtime to balance accepted tokens against verification cost. [Abstract](https://api.openalex.org/works/W4416146691)

## Reported evidence

The abstract reports higher inference throughput and lower latency than competing inference systems. It supplies no numerical gains, baseline names, model configurations, workloads or hardware. [Abstract](https://api.openalex.org/works/W4416146691)

## Limits

The abstract does not explain how voting disagreements or rejected predictions affect work already in the pipeline. The cost of running multiple draft models remains unquantified.

## What to test

Under an equal GPU budget and a mixed-task workload, does Smurfs beat the best single draft model on throughput at a fixed latency target?
