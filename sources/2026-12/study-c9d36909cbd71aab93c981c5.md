---
id: "c9d36909cbd71aab93c981c5"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3712285.3759891"
coverage: "paper"
venue: "SC"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training"
version: "arXiv:2509.04084v1 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2509.04084v1"
sha256: "afe58414d3e3a15a98ceffa6c24f439442cb3c4717069c1b631f81fddb2c5255"
pages: "16"
design_page: "5"
result_page: "11"
---

# LowDiff: Efficient Frequent Checkpointing via Low-Cost Differential for High-Performance Distributed Training Systems

[SC 2025](https://doi.org/10.1145/3712285.3759891) · [arXiv:2509.04084v1 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2509.04084v1)

## Bottleneck

Dense distributed training can change every weight and both Adam moment tensors each iteration. Conventional differential checkpointing retains earlier model state, compresses changes and delays updates during snapshotting. Longer checkpoint intervals increase the work lost after failures.

## Mechanism

LowDiff queues GPU memory handles for synchronized compressed gradients in iteration order. The optimizer only reads these gradients, so another process can transfer them to host memory and batch writes while training proceeds. Recovery loads a full checkpoint and replays decompressed gradients through Adam. LowDiff jointly tunes the full checkpoint frequency and write batch size to balance steady-state overhead against recovery costs. Without compression, LowDiff+ transfers synchronized gradients layer by layer, updates a host replica and saves it asynchronously. [PDF page 5](https://arxiv.org/pdf/2509.04084v1#page=5)

## Reported evidence

Figure 10 reports 1,000 GPT2-L training iterations on WikiText-103 using NVIDIA A100 servers, Adam, a sparsification ratio of 0.01 and checkpointing every iteration. LowDiff reduced training time by 89.2% versus CheckFreq and 59.2% versus Gemini. Across seven tasks, its overhead relative to training without checkpointing was 2.4% to 3.1%. The experiment does not specify the total GPU count. [PDF page 11](https://arxiv.org/pdf/2509.04084v1#page=11)

## Limits

Algorithm 1 replays individual gradients, but the implementation permits tensor addition during batching and parallel merges during recovery. The paper does not establish that these operations preserve both Adam moments.

## What to test

After recovery at each tested batching size, do the weights, both Adam moments and the next optimizer update match an uninterrupted run?
