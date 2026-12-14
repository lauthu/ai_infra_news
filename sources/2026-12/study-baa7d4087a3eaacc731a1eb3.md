---
id: "baa7d4087a3eaacc731a1eb3"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1109/ISCA66397.2026.00057"
coverage: "abstract"
venue: "ISCA"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | Other Systems"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W7172432354"
sha256: "e7529e440a34e535b7f5108360eb07ad321184ad41e0ef71f90533a42ac3ba88"
pages: "1"
design_page: "1"
result_page: "1"
---

# SMOOTH: Hardware-Assisted Fine-Grained On-Chip Memory Management for Efficient On-Device LLM Inference

[ISCA 2026](https://doi.org/10.1109/ISCA66397.2026.00057) · [OpenAlex abstract](https://api.openalex.org/works/W7172432354)

## Bottleneck

Alternating computation and data transfers during mobile language model decoding create bursty memory traffic and fragmented scratchpad space. Static tiling and lifetime-based allocation leave opportunities to preload data unused.

## Mechanism

SMOOTH allocates scratchpad memory in small blocks and preloads data during periods of spare bandwidth. Hardware observes buffer-level signals and releases unused blocks early, making space available for subsequent transfers. [Abstract](https://api.openalex.org/works/W7172432354)

## Reported evidence

In cycle-accurate LLMCompass simulations of memory-constrained mobile chips, SMOOTH reduced time to first token by up to 59.2% and time to last token by up to 73.0% against prior approaches. Average energy reductions reached 51.2%. [Abstract](https://api.openalex.org/works/W7172432354)

## Limits

The abstract omits baseline names, model configurations and scratchpad capacities. The reported results come from simulation, with no physical chip measurements supplied.

## What to test

How much latency does early reclamation save beyond block allocation and preloading alone as scratchpad capacity decreases?
