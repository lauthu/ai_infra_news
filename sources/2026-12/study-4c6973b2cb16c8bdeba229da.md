---
id: "4c6973b2cb16c8bdeba229da"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3696443.3708953"
coverage: "abstract"
venue: "CGO"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | Other Systems"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W4407857898"
sha256: "f9c8b0fad61d16ebef1c8cada33c717d3c9c0a28207444b90cd69c8e5677049c"
pages: "1"
design_page: "1"
result_page: "1"
---

# Accelerating LLMs using an Efficient GEMM Library and Target-Aware Optimizations on Real-World PIM Devices

[CGO 2025](https://doi.org/10.1145/3696443.3708953) · [OpenAlex abstract](https://api.openalex.org/works/W4407857898)

## Bottleneck

Processing-in-memory devices offer high internal bandwidth for language model matrix multiplication, but transfers between host and device memory can consume the resulting performance gains.

## Mechanism

PGEMMlib tiles matrix products according to device characteristics to reduce transfers and expose parallelism. Tile-Selector uses an analytical model to choose parameters for each matrix shape and resource budget. PIM-LLM integrates the library into TVM, adjusts memory layouts at build time, pools device resources, coordinates CPU and device execution and fuses query, key and value generation. [Abstract](https://api.openalex.org/works/W4407857898)

## Reported evidence

Across several language models evaluated on real processing-in-memory devices, PIM-LLM reports a maximum speedup of 45.75× over the TVM baseline. [Abstract](https://api.openalex.org/works/W4407857898)

## Limits

The abstract omits device models, model names, workload shapes and timing boundaries. It is unclear how much of the peak gain survives host transfers in a complete serving workload.

## What to test

With all host transfers included, how does per-token latency compare with TVM as batch size and sequence length change?
