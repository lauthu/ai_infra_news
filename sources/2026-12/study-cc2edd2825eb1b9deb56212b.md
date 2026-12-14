---
id: "cc2edd2825eb1b9deb56212b"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.iclr.cc/paper_files/paper/2026/hash/d65c4ce22241138c1784ff753d4c746c-Abstract-Conference.html"
coverage: "paper"
venue: "ICLR"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training | GPU Kernel | Collective Communication"
version: "ICLR 2026 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2026/file/d65c4ce22241138c1784ff753d4c746c-Paper-Conference.pdf"
sha256: "34e1636498ab859c18a9fb09c6d571be0adac596ff98927928be5d761bf324ff"
pages: "19"
design_page: "6"
result_page: "9"
---

# Unlocking Full Efficiency of Token Filtering in Large Language Model Training

[ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/hash/d65c4ce22241138c1784ff753d4c746c-Abstract-Conference.html) · [ICLR 2026 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2026/file/d65c4ce22241138c1784ff753d4c746c-Paper-Conference.pdf)

## Bottleneck

Masking token losses during language model fine-tuning saves little backward computation because attention propagates gradients to filtered positions. At typical filtering rates of 30–50%, the tested PyTorch sparse matrix operations are slower than dense multiplication.

## Mechanism

CENTRIFUGE retains the full forward context and ranks tokens by target loss minus reference loss. FlashAttention computes key and value gradients for retained positions. Retained queries still depend on filtered keys and values, so a separate cuDNN computation adds their contribution to query gradients. Subsequent tokenwise operations preserve the resulting sparsity pattern. A synthetic run marks batch and sequence dimensions to identify which graph attributes need updating. Before backpropagation, the system compacts saved tensors and gradients along the sequence dimension, enabling smaller dense matrix products and reducing tensor-parallel input-gradient all-reduce traffic. [PDF page 6](https://proceedings.iclr.cc/paper_files/paper/2026/file/d65c4ce22241138c1784ff753d4c746c-Paper-Conference.pdf#page=6)

## Reported evidence

Table 2 reports Qwen3-32B training with 4K contexts and eight-way tensor parallelism on eight NVLink-connected H20 GPUs with 96 GB each. Filtering 50% of tokens reduced backward time per million tokens from 191.7 to 117.49 seconds versus regular training, a 38.7% reduction. Total time fell from 287.16 to 222.81 seconds, or 22.4%, including 9.83 seconds for graph updates. [PDF page 9](https://proceedings.iclr.cc/paper_files/paper/2026/file/d65c4ce22241138c1784ff753d4c746c-Paper-Conference.pdf#page=9)

## Limits

The measured backward reduction falls below the caption’s stated 40.0% minimum. Cached graph edits assume stable node layouts, and the nine-task quality comparison covers TinyLlama-1.1B only.

## What to test

With identical token masks, does Qwen3-32B reach the same held-out math score faster than loss-only filtering when reference scoring and graph updates are included?
