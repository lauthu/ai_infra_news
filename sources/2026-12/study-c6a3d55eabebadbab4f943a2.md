---
id: "c6a3d55eabebadbab4f943a2"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/4e32ca54ae8a3a0ea4c1fd3663f73b0f-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | KV Cache"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/4e32ca54ae8a3a0ea4c1fd3663f73b0f-Paper-Conference.pdf"
sha256: "2b87b32acf7ae8ac7405ba9eb1a0a38635a7e5a4fb3fe620c3de42dc972a4c9f"
pages: "24"
design_page: "6"
result_page: "8"
---

# Speculate Deep and Accurate: Lossless and Training-Free Acceleration for Offloaded LLMs via Substitute Speculative Decoding

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/4e32ca54ae8a3a0ea4c1fd3663f73b0f-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/4e32ca54ae8a3a0ea4c1fd3663f73b0f-Paper-Conference.pdf)

## Bottleneck

At batch size one, offloaded language models repeatedly stream weights over PCIe. A fast but poorly aligned draft accepts too few tokens to amortize these transfers, while training a better draft adds deployment costs for customized models.

## Mechanism

SubSpec builds a GPU-resident draft without training by quantizing offloaded layers to four bits and sharing resident target weights. The draft extends the target’s key-value cache after prefill. It expands six candidate paths per step to depth 48, ranking extensions by cumulative probability. For greedy decoding, sharpening draft probabilities reduces the chance that initially unlikely branches displace the correct path. The target verifies the flattened tree in one pass and overwrites speculative cache entries to preserve its own contextual history. [PDF page 6](https://papers.nips.cc/paper_files/paper/2025/file/4e32ca54ae8a3a0ea4c1fd3663f73b0f-Paper-Conference.pdf#page=6)

## Reported evidence

In Table 1, greedy Qwen2.5 32B generation at batch size one on an RTX 4090 with a 24 GB memory limit averaged 6.50 tokens/s across five benchmarks versus 0.52 for ordinary offloading, a 12.50× speedup. On HumanEval, however, SubSpec reached 7.58 tokens/s versus 8.22 with a Qwen2.5 1.5B draft despite accepting more tokens per iteration. [PDF page 8](https://papers.nips.cc/paper_files/paper/2025/file/4e32ca54ae8a3a0ea4c1fd3663f73b0f-Paper-Conference.pdf#page=8)

## Limits

The full draft must fit in GPU memory. Speculative methods used 20 samples per dataset, while ordinary offloading used only five.

## What to test

At what PCIe bandwidth does a smaller draft outperform SubSpec on identical prompts while preserving greedy target outputs?
