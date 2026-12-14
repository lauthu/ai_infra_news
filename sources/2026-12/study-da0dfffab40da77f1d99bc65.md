---
id: "da0dfffab40da77f1d99bc65"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3709703"
coverage: "paper"
venue: "SIGMOD"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training"
version: "arXiv:2407.12117v3 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2407.12117v3"
sha256: "31e3c6abf81b7f4d2d241ed292b6cded984dc0a252b1edc2af712721d66acdd0"
pages: "28"
design_page: "13"
result_page: "19"
---

# MEMO: Fine-grained Tensor Management For Ultra-long Context LLM Training

[SIGMOD 2025](https://doi.org/10.1145/3709703) · [arXiv:2407.12117v3 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2407.12117v3)

## Bottleneck

Training GPT-7B on a single million-token sequence would require 4,096 GB just to retain half-precision activations for backpropagation. Recomputing attention is expensive, offloading everything exceeds the test server’s 2 TB of host memory, and temporary allocations fragment GPU memory.

## Mechanism

Attention computation grows quadratically with sequence length while FlashAttention keeps activation storage linear. Memo alternates two GPU buffers so transfers overlap computation in the next layer. It offloads each layer’s input and FlashAttention output, except for the final two layers, whose activations remain resident. For other required tensors, it selects the largest token fraction that fits host memory and can transfer within one layer’s forward pass. Before backpropagation, it prefetches that fraction and recomputes the remainder. A two-level integer program assigns temporary storage by tensor lifetime within one layer, then reuses that layout across identical layers when planning the entire model. [PDF page 13](https://arxiv.org/pdf/2407.12117v3#page=13)

## Reported evidence

In Table 3, GPT-7B training at 128K tokens on eight 80 GB A800 GPUs reached 1,111.99 tokens per GPU per second with Memo, 526.62 with Megatron-LM and 555.51 with DeepSpeed-Ulysses. [PDF page 19](https://arxiv.org/pdf/2407.12117v3#page=19)

## Limits

The systems used separately tuned parallelism configurations, whose exact settings for this comparison are unavailable. Static memory planning also depends on allocation patterns repeating across iterations.

## What to test

With parallelism fixed, does Memo still outperform full recomputation with memory planning when competing transfers reduce available host bandwidth?
