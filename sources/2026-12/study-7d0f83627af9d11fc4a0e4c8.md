---
id: "7d0f83627af9d11fc4a0e4c8"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3695053.3730999"
coverage: "abstract"
venue: "ISCA"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W4411486537"
sha256: "554296bc0e3619d947e24bd5c60502a018a8800f9e6ed816a36bb0c283ab564f"
pages: "1"
design_page: "1"
result_page: "1"
---

# WindServe: Efficient Phase-Disaggregated LLM Serving with Stream-based Dynamic Scheduling

[ISCA 2025](https://doi.org/10.1145/3695053.3730999) · [OpenAlex abstract](https://api.openalex.org/works/W4411486537)

## Bottleneck

Batching compute-bound prefill with I/O-bound decoding creates interference and restricts placement. Separating the phases can still leave prefill overloaded and decoding idle when scheduling is static.

## Mechanism

The title identifies dynamic scheduling based on streams. The supplied abstract explains the limitations of static phase scheduling but does not define streams or describe how WindServe reallocates resources. [Abstract](https://api.openalex.org/works/W4411486537)

## Reported evidence

The excerpt illustrates a possible imbalance between inference phases but supplies no measured utilization, latency or throughput results for WindServe. [Abstract](https://api.openalex.org/works/W4411486537)

## Limits

The hardware, workload, comparison system and cost of changing resource allocations are unavailable.

## What to test

When the ratio of prompt length to output length changes, does WindServe sustain more requests per second than static phase scheduling at identical latency targets?
