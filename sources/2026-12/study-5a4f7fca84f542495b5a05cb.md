---
id: "5a4f7fca84f542495b5a05cb"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/40223e204a9e18dd8b01d7d11ea97939-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Adjacent Research"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/40223e204a9e18dd8b01d7d11ea97939-Paper-Conference.pdf"
sha256: "bcc2c6c79eb4dba65a1141859b33cd69b2f537cb7434473ecd94589b0fecc15f"
pages: "31"
design_page: "22"
result_page: "24"
---

# SpatialLM: Training Large Language Models for Structured Indoor Modeling

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/40223e204a9e18dd8b01d7d11ea97939-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/40223e204a9e18dd8b01d7d11ea97939-Paper-Conference.pdf)

## Bottleneck

Indoor reconstruction requires precise coordinates and relationships among architectural elements and objects. Feeding hundreds of thousands of point features directly into a language model is impractical, while aggressive downsampling can discard essential geometry. Real scans with both layout and object annotations are scarce.

## Mechanism

SpatialLM uses a five-level Sonata encoder to pool colored 3D points into a variable-length token sequence. A two-layer projector maps these features into Qwen2.5-0.5B. The pipeline shifts points and annotations together to eliminate negative coordinates, then quantizes coordinates into 1,280 bins spaced 2.5 cm apart. The model generates Python-style descriptions in which doors and windows reference previously generated walls. An inverse transformation restores the original coordinates. All components train jointly on synthetic interiors before downstream fine-tuning. [PDF page 22](https://papers.nips.cc/paper_files/paper/2025/file/40223e204a9e18dd8b01d7d11ea97939-Paper-Conference.pdf#page=22)

## Reported evidence

Table 9 reports 93.5% average layout F1 for SpatialLM versus 89.2% for SceneScript on Structured3D at a projected 2D intersection-over-union threshold of 0.5. Training SpatialLM on Structured3D alone yielded 18.1%. Initial synthetic training took approximately one day on 32 NVIDIA H20 GPUs. Inference hardware and latency are unspecified. [PDF page 24](https://papers.nips.cc/paper_files/paper/2025/file/40223e204a9e18dd8b01d7d11ea97939-Paper-Conference.pdf#page=24)

## Limits

The video evaluation used 107 virtual tours with camera trajectories aligned to ground truth. Accuracy on uncalibrated real video remains uncertain.

## What to test

How often does SpatialLM invent openings behind occlusions when reconstructing real phone videos against independently measured floor plans?
