---
id: "f679a37e5e2a6f0a0f3fb541"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3830418.3843911"
coverage: "abstract"
venue: "SOSP"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W7214584675"
sha256: "ab45f6b5ce9355c2cda6c54f897e1c7509507edfa9818dc89a8966fccfc9857b"
pages: "1"
design_page: "1"
result_page: "1"
---

# Sandhi: Fine-Grained Merging for Memory Efficient Multi-Model Serving

[SOSP 2026](https://doi.org/10.1145/3830418.3843911) · [OpenAlex abstract](https://api.openalex.org/works/W7214584675)

## Bottleneck

GPU memory limits how many fine-tuned autoregressive models can run concurrently. Merging entire models to save memory can produce unacceptable losses in task accuracy.

## Mechanism

Sandhi selects individual model components to merge across colocated models. It adapts these decisions to the user’s accuracy requirements, allowing finer control over the trade-off between memory savings and model quality. [Abstract](https://api.openalex.org/works/W7214584675)

## Reported evidence

Across 12 models from three families and nine benchmarks, Sandhi reports up to 49.8% less GPU memory use, up to 2.93× higher throughput and 2× lower cost. [Abstract](https://api.openalex.org/works/W7214584675)

## Limits

The abstract does not identify eligible components, explain how accuracy constraints are validated, name the baseline or hardware, or define the cost metric. The reported gains may come from different configurations.

## What to test

With each model meeting its accuracy requirement, how many additional models can one GPU host while maintaining the same tail latency as separate model copies?
