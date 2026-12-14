---
id: "e9ceb8cd1c7c6a396d4f6ade"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.mlr.press/v267/li25du.html"
coverage: "paper"
venue: "ICML"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving | GPU Kernel"
version: "ICML 2025 proceedings PDF"
evidence_url: "https://raw.githubusercontent.com/mlresearch/v267/main/assets/li25du/li25du.pdf"
sha256: "3fdf596214fff2b0bd073165cbaedb821f458bef9c36f81622722fcb99b0fd19"
pages: "15"
design_page: "5"
result_page: "9"
---

# CommVQ: Commutative Vector Quantization for KV Cache Compression

[ICML 2025](https://proceedings.mlr.press/v267/li25du.html) · [ICML 2025 proceedings PDF](https://raw.githubusercontent.com/mlresearch/v267/main/assets/li25du/li25du.pdf)

## Bottleneck

Long-context decoding repeatedly reads a growing key-value cache. Aggressive scalar quantization can damage retrieval accuracy, while reconstructing every cached vector from an additive codebook incurs substantial computation for each generated token.

## Mechanism

CommVQ groups adjacent pairs of key coordinates and shares code indices within each group. Successive codebooks approximate residual errors. Training starts with soft cluster assignments and gradually sharpens them to prevent unused clusters. Each 2×2 key codebook block commutes with its rotary position matrix. The decoder can therefore multiply the rotated query by transposed codebook blocks once per step and reuse those products across key positions while accounting for each position’s rotation. A learned encoder maps values to binary codes. Attention weights combine these codes before a single multiplication by the value codebook. [PDF page 5](https://raw.githubusercontent.com/mlresearch/v267/main/assets/li25du/li25du.pdf#page=5)

## Reported evidence

Figure 3a reports 20 GB of decoding memory for CommVQ-1 versus 60 GB for FP16 with Llama-3.1-8B-Instruct at 120K tokens and batch size one on an 80 GB H100. At 128K tokens, Table 5 reports 3.8 versus 36.6 ms per layer per token against naive CommVQ. The timing table omits hardware and batch size. [PDF page 9](https://raw.githubusercontent.com/mlresearch/v267/main/assets/li25du/li25du.pdf#page=9)

## Limits

On InfiniteBench key-value retrieval, Table 2 reports a score of 0.00 for CommVQ-1 at 1.03 bits per scalar versus 55.20 for FP16.

## What to test

Does CommVQ improve end-to-end generation throughput over FP16 when both configurations must meet the same long-context retrieval accuracy threshold?
