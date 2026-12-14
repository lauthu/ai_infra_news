---
id: "edf1a5c6501ebb47bd251e65"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3676641.3716267"
coverage: "paper"
venue: "ASPLOS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | Collective Communication"
version: "arXiv:2502.07578v3 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2502.07578v3"
sha256: "0d5ff8b88a0121597720fac24b1441ba639034adc29c8654c25097508cb2e8ed"
pages: "20"
design_page: "8"
result_page: "11"
---

# PIM Is All You Need: A CXL-Enabled GPU-Free System for Large Language Model Inference

[ASPLOS 2025](https://doi.org/10.1145/3676641.3716267) · [arXiv:2502.07578v3 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2502.07578v3)

## Bottleneck

Autoregressive decoding repeatedly reads large weight matrices with little reuse. Batching improves reuse, but each request needs its own key and value history. Long contexts therefore limit batch size and leave GPU compute capacity underused. Placing processors beside memory banks increases available bandwidth at the expense of storage density.

## Mechanism

CENT connects processing-in-memory devices through a CXL switch. Within each memory channel, 16 banks hold different matrix rows and receive identical input vector segments, allowing independent dot products. Nearby accelerators and programmable cores handle operations such as exponentiation and division. For throughput, CENT pipelines whole transformer blocks and transfers only the embedding between devices. For lower latency, it broadcasts the input across devices holding different rows of a dense layer and gathers their outputs. Attention stays on one device to avoid repeated collective reductions. [PDF page 8](https://arxiv.org/pdf/2502.07578v3#page=8)

## Reported evidence

Figure 13(b) reports that simulated CENT with 32 CXL devices and a batch of 80 achieved 1.2× the end-to-end throughput in tokens per second of vLLM at batch 128 on four 80 GB A100 GPUs for Llama 2 70B with 512 prompt and 3,584 generated tokens. [PDF page 11](https://arxiv.org/pdf/2502.07578v3#page=11)

## Limits

CENT hardware measurements are unavailable. The evaluation models switch communication analytically, and sequential prompt processing puts CENT at a disadvantage on prefill-heavy workloads.

## What to test

At comparable power and a fixed first-token latency target, how long can prompts become before vLLM overtakes CENT in throughput?
