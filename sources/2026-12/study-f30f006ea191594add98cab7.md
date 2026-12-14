---
id: "f30f006ea191594add98cab7"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.mlr.press/v267/narayan25b.html"
coverage: "paper"
venue: "ICML"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training | GPU Kernel"
version: "ICML 2025 proceedings PDF"
evidence_url: "https://raw.githubusercontent.com/mlresearch/v267/main/assets/narayan25b/narayan25b.pdf"
sha256: "8127cbc336cb9c620e8a91c1c1bb921ce2e673d42e6213d3bb2229a4be48e2d6"
pages: "17"
design_page: "3"
result_page: "9"
---

# µnit Scaling: Simple and Scalable FP8 LLM Training

[ICML 2025](https://proceedings.mlr.press/v267/narayan25b.html) · [ICML 2025 proceedings PDF](https://raw.githubusercontent.com/mlresearch/v267/main/assets/narayan25b/narayan25b.pdf)

## Bottleneck

FP8 transformer training must accommodate attention outputs whose variance changes with token position and residual streams whose variance grows with depth. Dynamic scaling adds reductions or scale-history management for individual tensors during distributed training.

## Mechanism

µnit Scaling initializes linear weights with unit variance and scales hidden matrix products by the inverse square root of fan-in in both passes. Correlated value tokens undermine variance corrections derived under independence, so the method moves normalization to the end of each residual branch. Fixed skip and branch coefficients have squares summing to one. A fused Triton kernel clips, casts and transposes tensors for the H100’s FP8 layout. Embeddings and the output head remain in BF16. Only hidden-layer learning rates change with width, following an inverse square-root rule. [PDF page 3](https://raw.githubusercontent.com/mlresearch/v267/main/assets/narayan25b/narayan25b.pdf#page=3)

## Reported evidence

Figure 8 reports 25–33% higher training throughput than BF16 and 1–6% higher than FP8 TransformerEngine across 1B, 3B, 7B and 13B configurations on 64 NVIDIA H100 GPUs with 4,096-token sequences. Table 5 reports final 13B training loss of 2.119 for FP8 µnit Scaling versus 2.112 for standard BF16. Standard FP8 failed to converge properly at that scale. [PDF page 9](https://raw.githubusercontent.com/mlresearch/v267/main/assets/narayan25b/narayan25b.pdf#page=9)

## Limits

The benchmark disabled TransformerEngine’s fused LayerNorm modules, which could affect the relatively small throughput advantage over that baseline.

## What to test

With TransformerEngine’s fused modules enabled, which method reaches a fixed validation loss first on the 7B workload using 64 H100s?
