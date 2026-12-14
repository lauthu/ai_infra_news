---
id: "31f2c11efd699db5c2e5b716"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://sc26.supercomputing.org/proceedings/papers/paper_pages/pap858.html"
coverage: "paper"
venue: "SC"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | GPU Kernel"
version: "arXiv:2508.06753v3 preprint, title matched to SC 2026"
evidence_url: "https://arxiv.org/pdf/2508.06753v3"
sha256: "04be67fae05afd4ce38f54a6530fb7b2cf493e2ad364d7dc2c8aefe95520e92f"
pages: "14"
design_page: "4"
result_page: "9"
---

# Pushing the Envelope of LLM Inference with Ultra-Low-Bit Quantized Models

[SC 2026](https://sc26.supercomputing.org/proceedings/papers/paper_pages/pap858.html) · [arXiv:2508.06753v3 preprint, title matched to SC 2026](https://arxiv.org/pdf/2508.06753v3)

## Bottleneck

Small-batch decoding spends much of its time reading model weights. Two-bit storage reduces memory traffic, but unpacking weights on CPUs and launching separate activation conversion kernels on GPUs can consume much of the saving.

## Mechanism

The CPU implementation interleaves frozen weights offline so byte shuffles expand 128 packed values directly into four vectors ready for integer dot products. For Intel Xe2 GPUs, weights are prepacked before inference into VNNI16 groups of 16 two-bit values along the reduction dimension. The GPU kernel converts BF16 activations to eight-bit integers in registers and accumulates products in 32-bit integers. Rectangular tiles reuse each converted activation register eight times in the illustrated configuration. The kernel rescales accumulated results before storing BF16 outputs. For single vectors, it also computes activation scales internally. For larger batches, a separate reduction avoids repeating that work across workgroups. [PDF page 4](https://arxiv.org/pdf/2508.06753v3#page=4)

## Reported evidence

With batch size one and 128 output tokens, Figure 15 reports 33.5 tokens per second for two-bit Llama3-8B in vLLM on Intel Arc 140V, up to 6.7× the BF16 throughput. Figure 16 reports a 2.5× gain over BF16 for MobileLLM-1.5B on Arc B70. [PDF page 9](https://arxiv.org/pdf/2508.06753v3#page=9)

## Limits

Llama3-8B used dummy two-bit weights, so its timing establishes no accuracy trade-off. Launch overhead limited gains on MobileLLM’s smaller matrices. Prompt lengths are unspecified for these runs.

## What to test

How much inter-token latency does the trained two-bit MobileLLM save on the B70 across batch sizes while meeting the application’s accuracy threshold?
