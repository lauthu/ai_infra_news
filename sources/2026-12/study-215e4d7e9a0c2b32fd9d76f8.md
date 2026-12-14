---
id: "215e4d7e9a0c2b32fd9d76f8"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/ce46df2baa9d8ef0513b2f03109e6fc8-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training | Collective Communication | LLM Serving"
version: "NeurIPS 2025 proceedings PDF. The PDF title uses Transformer Training where the proceedings list Parallel Training."
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/ce46df2baa9d8ef0513b2f03109e6fc8-Paper-Conference.pdf"
sha256: "5c9cf995605bc57054d04850da9d574c74db88e566eb2f3746353b2ee1ad8a84"
pages: "34"
design_page: "5"
result_page: "8"
---

# First Attentions Last: Better Exploiting First Attentions for Efficient Parallel Training

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/ce46df2baa9d8ef0513b2f03109e6fc8-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF. The PDF title uses Transformer Training where the proceedings list Parallel Training.](https://papers.nips.cc/paper_files/paper/2025/file/ce46df2baa9d8ef0513b2f03109e6fc8-Paper-Conference.pdf)

## Bottleneck

During tensor-parallel GPT training, each block must assemble partial attention outputs across GPUs before its feedforward network can start. Giving both branches the same input eliminates this synchronization but can worsen language modeling quality.

## Mechanism

First Attentions Last (FAL) normalizes the first block’s attention output once and reuses the activation already saved for backpropagation. Each subsequent feedforward network receives that signal plus its normalized block input, which carries earlier attention through the residual path. The feedforward network can therefore run concurrently with current attention on a separate CUDA stream. Each GPU adds both partial outputs locally before a shared all-reduce, preserving current attention information for the next block. FAL+ retains the direct dependency and adds a separately normalized first attention signal. [PDF page 5](https://papers.nips.cc/paper_files/paper/2025/file/ce46df2baa9d8ef0513b2f03109e6fc8-Paper-Conference.pdf#page=5)

## Reported evidence

Table 1 compares 774M-parameter models trained for one OpenWebText epoch on four RTX 3090 GPUs connected through PCIe, using two-way tensor and two-way data parallelism. GPT-2 took 13.2 days with validation perplexity of 17.75. FAL and Parallel both took 8.6 days, reaching 17.55 and 17.80 respectively. FAL+ reached 17.24 in 13.2 days. [PDF page 8](https://papers.nips.cc/paper_files/paper/2025/file/ce46df2baa9d8ef0513b2f03109e6fc8-Paper-Conference.pdf#page=8)

## Limits

Repeated training runs were unavailable to establish uncertainty in perplexity differences. On the smaller ViT-B architecture, FAL reduced ImageNet accuracy from 79.06% to 78.76%.

## What to test

Across repeated runs on NVLink-connected H200 GPUs, does FAL reach validation perplexity of 17.75 faster than both GPT-2 and Parallel?
