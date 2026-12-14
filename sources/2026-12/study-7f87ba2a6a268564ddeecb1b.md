---
id: "7f87ba2a6a268564ddeecb1b"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/nsdi26/presentation/bhardwaj"
coverage: "paper"
venue: "NSDI"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training | Collective Communication"
version: "NSDI 2026 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/nsdi26-bhardwaj.pdf"
sha256: "2eb4d563a0104445a5024dabca7cb2388b77e15742255ebc94c11a6f56ac33de"
pages: "21"
design_page: "6"
result_page: "10"
---

# Checkmate: Zero Performance Overhead Model Checkpointing via Network Gradient Replication

[NSDI 2026](https://www.usenix.org/conference/nsdi26/presentation/bhardwaj) · [NSDI 2026 proceedings PDF](https://www.usenix.org/system/files/nsdi26-bhardwaj.pdf)

## Bottleneck

Frequent checkpoints reduce repeated training after failures. Even asynchronous checkpointing competes with GPU computation during state copying, and storage writes must finish before the next checkpoint to bound memory consumption.

## Mechanism

Checkmate reconstructs each update from the previous model and optimizer states plus the fully reduced gradients. During the AllGather phase of ring AllReduce, the first rank tags only its first chunk and the last rank tags every chunk it sends. This selects each reduced chunk exactly once across rounds. A programmable switch multicasts tagged packets to training and CPU shadow nodes. Two network adapters per shadow node accommodate the round when both ranks transmit simultaneously. Shadow nodes reconstruct gradient buckets using deterministic channel ordering and apply the same optimizer independently to their parameter shards. [PDF page 6](https://www.usenix.org/system/files/nsdi26-bhardwaj.pdf#page=6)

## Reported evidence

In Figure 6, over 1,000 iterations of LLaMA2-13B training on C4 across 12 A100 80 GB training nodes, Checkmate delivered 1.1× CheckFreq’s throughput and checkpointed 34.5× as frequently. The authors derived a 97.1% reduction in repeated work per failure from checkpoint frequency. [PDF page 10](https://www.usenix.org/system/files/nsdi26-bhardwaj.pdf#page=10)

## Limits

Correctness requires lossless gradient replication. The comparison used different network stacks and in-memory storage. Recovery validation covered ResNet152, leaving language-model recovery unverified.

## What to test

After a mid-iteration failure during LLaMA2-13B training, do restored weights and AdamW moments match an uninterrupted run at the last completed step?
