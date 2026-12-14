---
id: "e9d6d703cd359b7c61525bdd"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3695053.3731092"
coverage: "abstract"
venue: "ISCA"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | Other Systems"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W4411486062"
sha256: "11a0d220419f4e97194c705718e3aa76ec1020e87817962e06f5ea39425cfdff"
pages: "1"
design_page: "1"
result_page: "1"
---

# LIA: A Single-GPU LLM Inference Acceleration with Cooperative AMX-Enabled CPU-GPU Computation and CXL Offloading

[ISCA 2025](https://doi.org/10.1145/3695053.3731092) · [OpenAlex abstract](https://api.openalex.org/works/W4411486062)

## Bottleneck

Models exceeding single-GPU memory capacity require additional GPUs or repeated transfers over PCIe that constrain inference throughput.

## Mechanism

LIA assigns more computation to Xeon CPUs with Advanced Matrix Extensions, reducing transfers between CPU and GPU. For throughput-oriented workloads, it combines CXL memory with conventional DDR memory to support larger batches. The abstract omits the computation assignment rules. [Abstract](https://api.openalex.org/works/W4411486062)

## Reported evidence

With one H100, LIA reports up to 5.1× lower latency and 3.7× higher throughput on Sapphire Rapids against an unnamed single-GPU offloading framework. Corresponding gains on Granite Rapids reach 19× and 5.1×. Adding CXL delivers 1.5× the throughput of DDR-only LIA and raises maximum batch size from 900 to 1,600. [Abstract](https://api.openalex.org/works/W4411486062)

## Limits

Model sizes and request lengths are unavailable. The comparison does not isolate CXL performance at equal batch sizes.

## What to test

Does adding CXL still improve throughput when both configurations process identical batches under the same latency target?
