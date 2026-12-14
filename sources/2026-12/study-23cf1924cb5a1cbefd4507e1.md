---
id: "23cf1924cb5a1cbefd4507e1"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/14550b451b65682b09f9080026d00a7e-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/14550b451b65682b09f9080026d00a7e-Paper-Conference.pdf"
sha256: "bf2a31cac7ccfb90b758419b3df9a26d496df87a812e922bf4f5b93c2b36b934"
pages: "26"
design_page: "5"
result_page: "7"
---

# Memory-Efficient Visual Autoregressive Modeling with Scale-Aware KV Cache Compression

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/14550b451b65682b09f9080026d00a7e-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/14550b451b65682b09f9080026d00a7e-Paper-Conference.pdf)

## Bottleneck

Coarse-to-fine image generation accumulates keys and values from every preceding token map. Uniform cache budgets can discard global context in layers that still consult earlier scales while wasting capacity on layers focused on local detail.

## Mechanism

ScaleKV uses ten calibration prompts to measure each layer’s attention to the current map and the concentration of attention on its strongest historical keys. It multiplies these measures and standardizes scores within each scale before ranking layer-scale pairs. A layer can consequently change roles as resolution increases. Low-scoring drafters receive the capacity freed by linearly shrinking refiner budgets, preserving the total allocation. During generation, patch centers provide spatially distributed queries. ScaleKV pools the attention they assign to other tokens and retains the highest-scoring tokens alongside the observation centers. [PDF page 5](https://papers.nips.cc/paper_files/paper/2025/file/14550b451b65682b09f9080026d00a7e-Paper-Conference.pdf#page=5)

## Reported evidence

Table 1 compares Infinity-8B generations against full-cache outputs on MS-COCO 2017. At a 10% budget of 8,531 MB with batch size eight, ScaleKV achieved a Fréchet Inception Distance of 2.12 versus 4.69 for PyramidKV. Hardware for this comparison is unspecified. Figure 7 separately reports up to 1.25× inference speedup on one NVIDIA H20. [PDF page 7](https://papers.nips.cc/paper_files/paper/2025/file/14550b451b65682b09f9080026d00a7e-Paper-Conference.pdf#page=7)

## Limits

Evaluation covers only Infinity models up to 8B parameters. Agreement with full-cache outputs can preserve errors in the original generation.

## What to test

Does the same calibration preserve small objects and spatial relationships at 4K resolution against full-cache generation?
