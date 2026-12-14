---
id: "0b9f3ec7591dadacc499c8ad"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3695053.3731050"
coverage: "paper"
venue: "ISCA"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | KV Cache | Collective Communication"
version: "arXiv:2501.00210v2 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2501.00210v2"
sha256: "ccfb6b010358f36d4306b0a4ddaafe30c253187b2b6d3b702b80f4ffd7658203"
pages: "16"
design_page: "12"
result_page: "13"
---

# Debunking the CUDA Myth Towards GPU-based AI Systems: Evaluation of the Performance and Programmability of Intel's Gaudi NPU for AI Model Serving

[ISCA 2025](https://doi.org/10.1145/3695053.3731050) · [arXiv:2501.00210v2 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2501.00210v2)

## Bottleneck

Intel Gaudi-2 offers high matrix throughput, but mixed-length requests in its baseline vLLM implementation trigger unnecessary cache reads. Gathering every block before attention also leaves matrix engines waiting. Recommendation serving encounters a separate bottleneck when small batches provide too few independent embedding lookups.

## Mechanism

The authors combine embedding tables into one lookup kernel, preserving each table’s indexing through base offsets. For vLLM, Gaudi’s programmable vector cores cannot directly control its matrix engines, so the authors restructure attention in PyTorch. They concatenate valid key and value cache block indices into a single list and broadcast each query over its corresponding blocks. Exposing batched matrix products and softmax separately lets the graph compiler overlap cache gathering for one slice with matrix computation for another, even when requests need no padding. [PDF page 12](https://arxiv.org/pdf/2501.00210v2#page=12)

## Reported evidence

Figure 17b reports that Gaudi-2 PagedAttention achieved 21× the baseline Gaudi vLLM fork’s throughput on average and up to 55.7× at batch size 32, sequence length 4K and 10–90% padding. Across Figure 17c, optimized attention averaged 45% of NVIDIA A100 throughput. Single-device end-to-end serving throughput was nevertheless similar on Dynamic-Sonnet in Figure 17d. [PDF page 13](https://arxiv.org/pdf/2501.00210v2#page=13)

## Limits

Faster feedforward computation offsets slower attention on this workload. Longer contexts could change that balance. Figure 17 leaves the model size unspecified.

## What to test

At matched 99th-percentile time per output token, how does sustained Gaudi-2 throughput compare with A100 as prompt lengths increase?
