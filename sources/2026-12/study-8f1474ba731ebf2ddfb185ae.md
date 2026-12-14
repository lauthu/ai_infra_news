---
id: "8f1474ba731ebf2ddfb185ae"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.iclr.cc/paper_files/paper/2026/hash/ca97c1a8c52889c49e16497912244c3b-Abstract-Conference.html"
coverage: "paper"
venue: "ICLR"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving"
version: "ICLR 2026 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2026/file/ca97c1a8c52889c49e16497912244c3b-Paper-Conference.pdf"
sha256: "bea71d45b3c6298f4e213640be443f39c898c7fc4d4e66a605b1f115ca049c27"
pages: "21"
design_page: "6"
result_page: "18"
---

# Mixing Importance with Diversity: Joint Optimization for KV Cache Compression in Large Vision-Language Models

[ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/hash/ca97c1a8c52889c49e16497912244c3b-Abstract-Conference.html) · [ICLR 2026 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2026/file/ca97c1a8c52889c49e16497912244c3b-Paper-Conference.pdf)

## Bottleneck

High-resolution visual inputs produce large KV caches containing repeated visual features. Importance-based eviction can spend a tight budget on similar entries, sacrificing information coverage, while redundancy varies substantially across attention heads.

## Mechanism

MixKV combines average attention from the final prompt window with rescaled value-vector norms to estimate importance. Within each head, it normalizes keys and scores diversity using their negative dot products with the mean normalized key. The squared norm of the summed keys gives the total pairwise similarity. Removing self-similarities yields an average redundancy score in linear time. This score determines the weight assigned to rescaled diversity, leaving importance dominant in low-redundancy heads. With SnapKV, the algorithm reserves the observation window and fills the remaining budget using the combined ranking. [PDF page 6](https://proceedings.iclr.cc/paper_files/paper/2026/file/ca97c1a8c52889c49e16497912244c3b-Paper-Conference.pdf#page=6)

## Reported evidence

Table 7 reports that adding MixKV to SnapKV raised Qwen3-VL-30B-A3B-Instruct’s OCRBench score from 55.2% to 68.8% at budget 64, a gain of 13.6 percentage points. The full cache scored 84.0%. The paper does not specify the GPU or batch size. [PDF page 18](https://proceedings.iclr.cc/paper_files/paper/2026/file/ca97c1a8c52889c49e16497912244c3b-Paper-Conference.pdf#page=18)

## Limits

Distance from the mean does not guarantee diversity among retained keys. Table 1 shows an OCRBench decline from 53.1% to 52.3% for InternVL3-8B with SnapKV at budget 64. Appendix A.7 also contradicts the larger-model evaluations.

## What to test

At a fixed cache budget, does adaptive mixing improve recognition of rare text among repeated visual elements compared with importance scoring alone?
