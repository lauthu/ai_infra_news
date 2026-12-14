---
id: "5425a9b07d82a846acadd9a6"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://sc26.supercomputing.org/proceedings/papers/paper_pages/pap869.html"
coverage: "paper"
venue: "SC"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Collective Communication | GPU Kernel | Distributed Training"
version: "arXiv:2607.04676v3 preprint, title matched to SC 2026"
evidence_url: "https://arxiv.org/pdf/2607.04676v3"
sha256: "a220e9648315d6de125242b4ba92a82eb0faffc5189ef122daae727d5f96f788"
pages: "14"
design_page: "6"
result_page: "7"
---

# SpCCL: A Sparsity-Aware Collective Communication Library for GPU Platforms

[SC 2026](https://sc26.supercomputing.org/proceedings/papers/paper_pages/pap869.html) · [arXiv:2607.04676v3 preprint, title matched to SC 2026](https://arxiv.org/pdf/2607.04676v3)

## Bottleneck

Large gradient collectives waste bandwidth transmitting zeros, but compression consumes GPU resources. During reductions, different nonzero positions across ranks progressively fill the output, so a representation that saves time initially can become expensive midway through the collective.

## Mechanism

SpCCL divides each message into tiles of 4,096 elements. Its Pici format stores a bitvector, compacted nonzeros and one prefix count per tile. Warp-level population counts and prefix sums recover column offsets without storing a separate index for every value. All-gather forwards compressed contributions unchanged. Reduce-scatter accumulates received values into a dense buffer and decides whether to recompress before each send. Assuming independent nonzero positions across ranks, it multiplies the previous zero fraction by the initial zero fraction to predict remaining sparsity. Separate thresholds govern local and remote links. All-reduce reassesses compression when entering all-gather, even if reduction finished with dense messages. [PDF page 6](https://arxiv.org/pdf/2607.04676v3#page=6)

## Reported evidence

Figure 3 reports that on 16 Perlmutter A100 GPUs with 40 GB each and 2,048 MiB buffers, Pici all-reduce ran 1.19× faster than SpCCL with coordinate encoding at 99% sparsity and 1.33× faster at 95%. At 95%, coordinate encoding also lost to dense communication. [PDF page 7](https://arxiv.org/pdf/2607.04676v3#page=7)

## Limits

Correlated gradient positions can invalidate the sparsity forecast. The additional communication channels can also compete with concurrent training kernels.

## What to test

Does SpCCL still reduce iteration time against NCCL when real gradient distributions and overlapping backpropagation replace independent synthetic inputs?
