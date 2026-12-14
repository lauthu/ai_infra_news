---
id: "d7f0d1e3bd0cbd7b0b6d4055"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3769778"
coverage: "abstract"
venue: "SIGMOD"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W7108957961"
sha256: "32af3d96f7a0c4af80461de2ae40def53a07684de9a09c1af7e3489c54a4544a"
pages: "1"
design_page: "1"
result_page: "1"
---

# DepCache: A KV Cache Management Framework for GraphRAG with Dependency Attention

[SIGMOD 2026](https://doi.org/10.1145/3769778) · [OpenAlex abstract](https://api.openalex.org/works/W7108957961)

## Bottleneck

Serializing retrieved graphs into prompts creates redundant attention computation along shared paths. Changes in prompt context complicate reuse of cached keys and values across graph queries.

## Mechanism

Dependency attention restricts token interactions to structural dependencies in the retrieved subgraph. DepCache aligns cached states across prompts using graph structure and uses spatial and temporal access patterns to select entries for replacement. [Abstract](https://api.openalex.org/works/W7108957961)

## Reported evidence

Across the evaluated models and datasets, DepCache reports 1.5× to 5.0× higher inference throughput and up to a 3.2× reduction in time to first token without a reported loss of generation accuracy. [Abstract](https://api.openalex.org/works/W7108957961)

## Limits

The abstract omits hardware, model names, comparison systems and the validity rule for cached paths whose surrounding graph dependencies change.

## What to test

When a new edge changes dependencies along a cached path, do reused states match those obtained by recomputing dependency attention?
