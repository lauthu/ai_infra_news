---
id: "060d3c2d8ad4a62fae9dfa96"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/nsdi25/presentation/wan-borui"
coverage: "paper"
venue: "NSDI"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training | Other Systems | Collective Communication"
version: "NSDI 2025 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/nsdi25-wan-borui.pdf"
sha256: "4879f9bfb147e15ed30f4e2c4696f84c780424b6c32c6320f525935cc7422fd9"
pages: "21"
design_page: "7"
result_page: "12"
---

# ByteCheckpoint: A Unified Checkpointing System for Large Foundation Model Development

[NSDI 2025](https://www.usenix.org/conference/nsdi25/presentation/wan-borui) · [NSDI 2025 proceedings PDF](https://www.usenix.org/system/files/nsdi25-wan-borui.pdf)

## Bottleneck

Changes in GPU allocation or parallelism force training and evaluation jobs to redistribute checkpoint state. Offline conversion delays restart and duplicates stored data. Gathering flattened optimizer shards before saving also introduces communication and synchronization stalls.

## Mechanism

ByteCheckpoint indexes each tensor shard by its global tensor name, multidimensional offsets and lengths, then maps those coordinates to stored byte ranges. When a flattened optimizer shard crosses dimensional boundaries, the planner represents it as several regular regions without gathering the complete tensor. During loading, each worker intersects its required regions with saved regions. A coordinator eliminates duplicate reads across data replicas, and workers overlap storage reads with transfers to peers. When data parallelism changes, the loader splits or merges buffered tokens to preserve unconsumed samples. [PDF page 7](https://www.usenix.org/system/files/nsdi25-wan-borui.pdf#page=7)

## Reported evidence

Table 4 reports that resharding tGPT 70B model and optimizer states from 2,400 to 4,800 H800 GPUs using HDFS took 62.10 seconds with ByteCheckpoint versus 126.30 seconds with Megatron Distributed Checkpoint, a 2.03× speedup. At 2,400 GPUs, saving blocked training for 0.39 versus 4.73 seconds, while complete saves took 13.11 versus 28.97 seconds. [PDF page 12](https://www.usenix.org/system/files/nsdi25-wan-borui.pdf#page=12)

## Limits

Including CPU states raised resharding time to 401.21 seconds. Workers holding dataloader buffers can become stragglers. The baseline lacks equivalent dataloader support.

## What to test

After repeated changes in data parallelism, can full-state recovery meet the restart budget without dropping or replaying buffered samples?
