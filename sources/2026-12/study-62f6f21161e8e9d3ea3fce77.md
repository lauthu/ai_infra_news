---
id: "62f6f21161e8e9d3ea3fce77"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1109/ISCA66397.2026.00037"
coverage: "abstract"
venue: "ISCA"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems | KV Cache | LLM Serving"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W7172433722"
sha256: "0ad5eaa36ee84e36e56453ecc8cc1e512dbd8cf9eacd788749432f6d7084b567"
pages: "1"
design_page: "1"
result_page: "1"
---

# Omni-LUT: Energy-Efficient LUT-Based Accelerator with Hardware-Aware KV Cache Quantization

[ISCA 2026](https://doi.org/10.1109/ISCA66397.2026.00037) · [OpenAlex abstract](https://api.openalex.org/works/W7172433722)

## Bottleneck

Existing lookup-table accelerators handle matrix multiplication involving fixed weights but leave attention operations involving two activation matrices uncovered. These operations consume substantial energy during long-context inference.

## Mechanism

Omni-LUT combines offline calibration with online KV cache quantization to make attention compatible with lookup-table execution. It compensates for quantization during table construction to support a more accurate quantization direction. A systolic array adapts its dataflow between prefill and decoding. [Abstract](https://api.openalex.org/works/W7172433722)

## Reported evidence

With peak hardware throughput matched, Omni-LUT reports 1.25–1.91× the energy efficiency of an unnamed competing lookup-table accelerator across long-context workloads. The accuracy comparison with other KV quantization methods is qualitative. [Abstract](https://api.openalex.org/works/W7172433722)

## Limits

The abstract omits quantization bit widths, exact context lengths, numerical accuracy changes and hardware implementation status.

## What to test

At matched accuracy and throughput, does energy per token remain lower after accounting for online quantization and lookup-table construction?
