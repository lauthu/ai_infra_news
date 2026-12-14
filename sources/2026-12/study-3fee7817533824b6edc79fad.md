---
id: "3fee7817533824b6edc79fad"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1109/ISCA66397.2026.00054"
coverage: "abstract"
venue: "ISCA"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | Other Systems"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W7172379742"
sha256: "cee9c6754931dc845bdc7b3ce30f805fc809ccd5622316c2275512ab86eedf24"
pages: "1"
design_page: "1"
result_page: "1"
---

# HybridSpec: Exploiting Hybrid-Bonding Memory to Accelerate LLM Serving Through Heterogeneous Architecture and Speculative Decoding

[ISCA 2026](https://doi.org/10.1109/ISCA66397.2026.00054) · [OpenAlex abstract](https://api.openalex.org/works/W7172379742)

## Bottleneck

Hybrid-bonded memory offers high bandwidth for token generation but limited capacity for large models and growing KV caches. Speculative decoding creates distinct memory requirements for drafting and verification.

## Mechanism

HybridSpec assigns bandwidth-intensive drafting to the hybrid-bonded stack and uses high-capacity LPDDR5X for target verification, which tolerates lower bandwidth. Communication occurs only at draft-verification boundaries. The scheduler batches asynchronously, adapts speculation to utilization and arbitrates between prefill and verification. [Abstract](https://api.openalex.org/works/W7172379742)

## Reported evidence

Against GPU baselines, the abstract reports improvements by factors of 3.02 in latency and 1.96 in energy use. HybridSpec supports 2.97× the request rate under identical service objectives. [Abstract](https://api.openalex.org/works/W7172379742)

## Limits

The abstract omits GPU models, workload characteristics, draft acceptance rates and whether evaluation used physical hardware or simulation.

## What to test

How low can draft token acceptance fall before HybridSpec loses its request-rate advantage at the same latency target?
