---
id: "f7ce62de6ed1cc390e7b2cc2"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3830418.3843913"
coverage: "abstract"
venue: "SOSP"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W7214592545"
sha256: "8a105039b255a14b0c3f4a2a7a0a8089b184fbce309cefb7f9e44908913660eb"
pages: "1"
design_page: "1"
result_page: "1"
---

# Beyond Utilization: Energy-Conscious GPU Sharing for Inference Serving

[SOSP 2026](https://doi.org/10.1145/3830418.3843913) · [OpenAlex abstract](https://api.openalex.org/works/W7214592545)

## Bottleneck

GPU sharing can increase energy consumption even as utilization rises. Profiling every combination of GPU allocation, frequency and batch size also consumes substantial energy, especially across many colocated inference models.

## Mechanism

EnerTune analytically estimates individual model performance and power, then estimates the combined power draw of models sharing a GPU. An energy-aware bin-packing algorithm uses these estimates to choose placement and execution configurations jointly under performance targets. [Abstract](https://api.openalex.org/works/W7214592545)

## Reported evidence

EnerTune reports 1.4× to 2.3× lower energy consumption and 1.3× to 2.6× lower power draw than existing baselines while meeting performance targets. [Abstract](https://api.openalex.org/works/W7214592545)

## Limits

The abstract omits baseline names, GPU types, model workloads, target values and prediction errors under changing demand.

## What to test

During traffic fluctuations, does EnerTune reduce energy per completed request compared with utilization-based placement after accounting for profiling costs and enforcing identical latency targets?
