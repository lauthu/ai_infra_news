---
id: "cb32fd798dffb738be90f119"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/442d8241f5ed92011e9ddaaea59c0ce2-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Adjacent Research"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/442d8241f5ed92011e9ddaaea59c0ce2-Paper-Conference.pdf"
sha256: "9ae1fea29065485b857a50698f620c65c2d37472ebcc424c97dc0fe7a2837e8e"
pages: "42"
design_page: "6"
result_page: "8"
---

# Rao-Blackwell Gradient Estimators for Equivariant Denoising Diffusion

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/442d8241f5ed92011e9ddaaea59c0ce2-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/442d8241f5ed92011e9ddaaea59c0ce2-Paper-Conference.pdf)

## Bottleneck

Training diffusion models on symmetry-related data with a single randomly transformed target produces noisy gradients. Larger batches reduce variance at the cost of additional network evaluations, while ordinary augmentation offers little benefit to an already equivariant denoiser.

## Mechanism

At a fixed noisy input and time, the denoiser prediction is independent of which clean target generated the observation. Replacing that target with its exact conditional mean preserves the expected gradient and reduces variance unless the conditional target is deterministic. Orbit Diffusion approximates this averaging using symmetry transformations of the originating example. It includes the identity, samples nearby transformations at low noise and broadens the proposal as noise rises. It normalizes weights computed from the forward likelihood divided by the proposal density. The resulting target requires one forward and backward pass per example. [PDF page 6](https://papers.nips.cc/paper_files/paper/2025/file/442d8241f5ed92011e9ddaaea59c0ce2-Paper-Conference.pdf#page=6)

## Reported evidence

Table 3 reports median crystal structure match rates for TGDMat trained on a single RTX 4090 for 1,500 epochs. With short descriptions on Perov-5, wrapped normal sampling improved the baseline from 59.39% to 65.57%. On MP-20 it improved 59.90% to 61.29%, while uniform sampling fell to 56.50%. [PDF page 8](https://papers.nips.cc/paper_files/paper/2025/file/442d8241f5ed92011e9ddaaea59c0ce2-Paper-Conference.pdf#page=8)

## Limits

The unbiasedness proof assumes exact orbit integration and an equivariant forward process. It leaves finite-sample bias unresolved. The reported evaluation repetitions also leave training-run variability unknown.

## What to test

At equal training time across independent runs, does wrapped normal sampling reliably improve MP-20 match rate over standard TGDMat?
