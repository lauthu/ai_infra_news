---
id: "a5917fab40afef6674ebebe6"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/87b8bc2289d95bda4a8b620fc2232a9b-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/87b8bc2289d95bda4a8b620fc2232a9b-Paper-Conference.pdf"
sha256: "137a6476c71cac3d57af5d67bd3850b1d1e01214b25daa1e7f6c833c5f3d1ea0"
pages: "27"
design_page: "5"
result_page: "7"
---

# PrefixKV: Adaptive Prefix KV Cache is What Vision Instruction-Following Models Need for Efficient Generation

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/87b8bc2289d95bda4a8b620fc2232a9b-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/87b8bc2289d95bda4a8b620fc2232a9b-Paper-Conference.pdf)

## Bottleneck

Long multimodal prompts make the key-value cache expensive to store and read during generation. Equal cache allocations waste space in layers where attention concentrates on a few tokens and discard valuable context in layers where attention is dispersed.

## Mechanism

PrefixKV sums the attention each token receives during prefill, averages across heads and normalizes scores within each layer. It ranks entries by importance regardless of sequence position. Each layer takes the shortest ranked prefix reaching a shared cumulative attention threshold. Raising that threshold cannot reduce the required cache size, enabling binary search against the global budget. If discrete prefix lengths prevent an exact match, PrefixKV rescales the approximate allocation. It estimates layer ratios offline from ten random training examples and maintains them during decoding by pruning at a fixed distance from the newest token. [PDF page 5](https://papers.nips.cc/paper_files/paper/2025/file/87b8bc2289d95bda4a8b620fc2232a9b-Paper-Conference.pdf#page=5)

## Reported evidence

Table 3 reports 486.7 tokens/s with PrefixKV at 20% retention versus 266.6 tokens/s with the full cache for LLaVA-1.5-7B on an NVIDIA A100, using batch size 16, 1,024 prompt tokens and 512 generated tokens. Separately, Table 4 reports MM-Vet perplexity of 5.97 versus 26.6 for uniform allocation and 5.28 without compression. [PDF page 7](https://papers.nips.cc/paper_files/paper/2025/file/87b8bc2289d95bda4a8b620fc2232a9b-Paper-Conference.pdf#page=7)

## Limits

Averaging attention across heads can obscure visual details important to individual heads. Offline allocation also assumes that layer importance distributions remain stable across requests.

## What to test

At 20% retention, how accurately does PrefixKV recover small visual details needed only in later dialogue turns compared with full caching?
