---
id: "3cdf7bd48b2be115785bba0b"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1109/ISCA66397.2026.00138"
coverage: "abstract"
venue: "ISCA"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W7172423862"
sha256: "18c4699150b847c8b2937e230989e78c54d6ae071428291c575d4ac74dda98a9"
pages: "1"
design_page: "1"
result_page: "1"
---

# Unlocking Pipeline Parallelism for Bootstrapping: A Pipelined Multi-Chiplet TFHE Accelerator

[ISCA 2026](https://doi.org/10.1109/ISCA66397.2026.00138) · [OpenAlex abstract](https://api.openalex.org/works/W7172423862)

## Bottleneck

Sequential multiplexer iterations limit TFHE bootstrapping throughput. Pipelining them creates simultaneous demand for different large bootstrapping keys, while ciphertext dependencies introduce costly transfers between chiplets.

## Mechanism

The accelerator distributes all bootstrapping keys across on-chip static memory so concurrent stages can access their keys locally. It pipelines polynomial coefficients within and across chiplets. An offline dynamic program uses a cost model to group consecutive multiplexer operations and interleave groups across chiplets for each encryption parameter set. [Abstract](https://api.openalex.org/works/W7172423862)

## Reported evidence

Across TFHE applications, the accelerator reports 3.1–30.5× the performance per unit area of prior TFHE accelerators. The abstract supplies no named baseline, fabrication process or evaluation method. [Abstract](https://api.openalex.org/works/W7172423862)

## Limits

Eliminating off-chip key transfers requires the complete key set to fit in distributed on-chip memory. The available capacity and its area cost are unspecified.

## What to test

How does performance per unit area change as key storage approaches capacity when all distributed memory is included in the area calculation?
