---
id: "c2ebffe2e6795de0129fe051"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1109/HPCA68181.2026.11408575"
coverage: "abstract"
venue: "HPCA"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W7133558207"
sha256: "c45e94910db0e2b6a432e8ef738856e1a43b315e79f1b912ede21cb3be5c9fad"
pages: "1"
design_page: "1"
result_page: "1"
---

# ORANGE: Exploring Ockham's Razor for Neural Rendering by Accelerating 3DGS on NPUs with GEMM-Friendly Blending and Balanced Workloads

[HPCA 2026](https://doi.org/10.1109/HPCA68181.2026.11408575) · [OpenAlex abstract](https://api.openalex.org/works/W7133558207)

## Bottleneck

Dedicated Gaussian splatting accelerators struggle with accompanying neural network workloads. Rendering on a neural processing unit requires efficient use of matrix hardware despite uneven execution times across image tiles.

## Mechanism

ORANGE reformulates Gaussian blending to use matrix multiplication units. It estimates tile execution latency through sampling and uses those predictions to batch tiles, reducing idle computation caused by uneven workloads. [Abstract](https://api.openalex.org/works/W7133558207)

## Reported evidence

For 3D Gaussian splatting, ORANGE reports speedups of up to 1.67× over specialized rendering accelerators and up to 15.5× over the NVIDIA Xavier NX GPU. [Abstract](https://api.openalex.org/works/W7133558207)

## Limits

The abstract omits the neural processor model, specialized baseline names, scenes and image quality measurements. Rendering speed alone leaves performance with concurrent neural workloads unresolved.

## What to test

When a pose estimator shares the processor, does predictive tile batching reduce 99th-percentile rendering time at matched image quality compared with fixed batching?
