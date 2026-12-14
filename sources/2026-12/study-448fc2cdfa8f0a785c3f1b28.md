---
id: "448fc2cdfa8f0a785c3f1b28"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/c9ffae6711fb9c28121795c80ec77b70-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/c9ffae6711fb9c28121795c80ec77b70-Paper-Conference.pdf"
sha256: "124c39f25cd51ea266cc3a4d44eecfa547c27e4fc33f07842187a79277f900f9"
pages: "33"
design_page: "7"
result_page: "19"
---

# AttentionPredictor: Temporal Patterns Matter for KV Cache Compression

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/c9ffae6711fb9c28121795c80ec77b70-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/c9ffae6711fb9c28121795c80ec77b70-Paper-Conference.pdf)

## Bottleneck

Transferring the full KV cache from CPU memory can dominate long-context decoding. Selecting fewer tokens risks missing shifts in attention, while prefetching one layer ahead leaves little time for scoring and transfer.

## Mechanism

AttentionPredictor records the maximum attention score in each 16-token block over 64 recent steps. Similar consecutive queries and unchanged historical keys help explain why attention peaks recur or move predictably. A convolutional model shared across layers forecasts the next step’s block scores. After reserving 64 initial and 64 recent tokens, each compressed layer selects the highest-ranked blocks that fit the remaining budget. Their transfer overlaps computation in other layers. Every fifth step, dense attention refreshes the prediction history to limit accumulated errors while decoding retains its sparse budget. The first two layers remain uncompressed. [PDF page 7](https://papers.nips.cc/paper_files/paper/2025/file/c9ffae6711fb9c28121795c80ec77b70-Paper-Conference.pdf#page=7)

## Reported evidence

On NVIDIA A800 80 GB GPUs at batch size one, Table 7 reports 53.22% GSM8K accuracy for LLaMA-3.1-8B-Instruct with 16K-token prompts and a 1K cache budget, versus 37.22% for Quest and 54.13% with full cache. Separately, Section 4.4 reports a 5.6× decoding speedup over FlashAttention2 with full-cache offloading at 32K tokens. [PDF page 19](https://papers.nips.cc/paper_files/paper/2025/file/c9ffae6711fb9c28121795c80ec77b70-Paper-Conference.pdf#page=19)

## Limits

Abrupt attention shifts can invalidate forecasts between calibrations. The offloading evaluation omits host-to-GPU bandwidth and batched latency.

## What to test

Does the decoding speedup persist at matched answer accuracy when concurrent long-running requests compete for cache transfer bandwidth?
