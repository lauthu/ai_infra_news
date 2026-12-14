---
id: "01f4aa94eeba10cbe4e6a472"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.mlsys.org/paper_files/paper/2026/hash/bfa6dd59c1d7f7c785909f9ff7cffe67-Abstract-Conference.html"
coverage: "paper"
venue: "MLSys"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training | Collective Communication"
version: "MLSys 2026 proceedings PDF"
evidence_url: "https://proceedings.mlsys.org/paper_files/paper/2026/file/bfa6dd59c1d7f7c785909f9ff7cffe67-Paper-Conference.pdf"
sha256: "40a0c2b8cdc035de98a6bb0d7208e7588468b805c85d76afd7dfa9afaf47a61d"
pages: "14"
design_page: "4"
result_page: "9"
---

# Zorse: Optimizing LLM Training Efficiency on Heterogeneous GPU Clusters

[MLSys 2026](https://proceedings.mlsys.org/paper_files/paper/2026/hash/bfa6dd59c1d7f7c785909f9ff7cffe67-Abstract-Conference.html) · [MLSys 2026 proceedings PDF](https://proceedings.mlsys.org/paper_files/paper/2026/file/bfa6dd59c1d7f7c785909f9ff7cffe67-Paper-Conference.pdf)

## Bottleneck

During pipeline training on heterogeneous GPUs, faster devices can lack the memory to hold their proportional share of model layers. ZeRO-2 replicates parameters, while ZeRO-3 repeatedly gathers parameter shards for every microbatch, increasing communication across bandwidth-constrained links.

## Mechanism

Zorse groups well-connected GPUs for data parallelism and assigns layers according to aggregate processing speed. It divides each group's layers into ministages and processes all microbatches through each ministage before advancing. Backpropagation traverses the ministages in reverse. Each layer therefore needs two AllGather operations per iteration regardless of microbatch count. Only the current and prefetched ministages need resident parameters. Zorse moves inactive parameters and checkpointed activations to host memory. Once all microbatches finish a ministage's backward pass, its optimizer can update weights and release gradients while computation continues elsewhere. [PDF page 4](https://proceedings.mlsys.org/paper_files/paper/2026/file/bfa6dd59c1d7f7c785909f9ff7cffe67-Paper-Conference.pdf#page=4)

## Reported evidence

Table 3 reports Llama 65B training on four H100s and sixteen A100s with 4,096-token sequences and a global batch of one million tokens. Zorse achieved 5,239.13 TFLOP/s versus 2,048.63 for HexiScale and 1,937.64 for Cephalo. TorchTitan-Het ran out of memory. [PDF page 9](https://proceedings.mlsys.org/paper_files/paper/2026/file/bfa6dd59c1d7f7c785909f9ff7cffe67-Paper-Conference.pdf#page=9)

## Limits

Offloading depends on sufficient host memory and transfer bandwidth. The standard planner cannot accommodate a layer whose computation exceeds one GPU's memory capacity.

## What to test

At what host-to-GPU bandwidth does Zorse lose its Llama 65B throughput advantage over HexiScale on this cluster?
