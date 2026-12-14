---
id: "a9ef81eaf80e7fcde899521c"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3696443.3708967"
coverage: "abstract"
venue: "CGO"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W4407857403"
sha256: "c4f801aa91f1f8228bc1b7024f08731f901e6f50ecbe461c90d99ff751ee9644"
pages: "1"
design_page: "1"
result_page: "1"
---

# IntelliGen: Instruction-Level Auto-tuning for Tensor Program with Monotonic Memory Optimization

[CGO 2025](https://doi.org/10.1145/3696443.3708967) · [OpenAlex abstract](https://api.openalex.org/works/W4407857403)

## Bottleneck

Coarse tensor compiler representations hide potential memory optimizations, while instruction-level representations create search spaces large enough to make conventional automatic tuning impractical.

## Mechanism

IntelliGen represents tensor programs as instruction-level graphs and makes memory performance the tuning objective. The authors use a monotonic optimization method to make fine-grained search tractable. The abstract leaves the precise memory metric and update rule unspecified. [Abstract](https://api.openalex.org/works/W4407857403)

## Reported evidence

Against the most efficient existing frameworks considered, average speedups were 1.46× on NVIDIA GPUs, 1.85× on AMD GPUs and 2.30× on Cambricon MLUs. The respective maxima were 3.13×, 3.55× and 16.9×. [Abstract](https://api.openalex.org/works/W4407857403)

## Limits

The abstract names no workloads, device models or baseline frameworks. It provides no tuning times to establish whether the search itself becomes more efficient.

## What to test

Under equal tuning budgets, does monotonic memory optimization produce faster kernels than unrestricted search over the same instruction graphs?
