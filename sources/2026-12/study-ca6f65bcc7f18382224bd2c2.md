---
id: "ca6f65bcc7f18382224bd2c2"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://sc26.supercomputing.org/proceedings/papers/paper_pages/pap345.html"
coverage: "paper"
venue: "SC"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training | GPU Kernel"
version: "SC 2026 author-hosted paper PDF"
evidence_url: "https://jhc.sjtu.edu.cn/~bjiang/papers/Fan_SC2026_REAL.pdf"
sha256: "5d7c2dc0c70f946bfb79eb8042bc134980ec1bb7bc91a2311f26e989832cd3f2"
pages: "17"
design_page: "6"
result_page: "8"
---

# REAL: Efficient Distributed Training of Dynamic GNNs with Reuse-Aware Load Balancing Scheduling

[SC 2026](https://sc26.supercomputing.org/proceedings/papers/paper_pages/pap345.html) · [SC 2026 author-hosted paper PDF](https://jhc.sjtu.edu.cn/~bjiang/papers/Fan_SC2026_REAL.pdf)

## Bottleneck

Distributed training of dynamic graph neural networks must preserve temporal dependencies while balancing GPU workloads. Splitting snapshots across devices incurs hidden-state transfers and synchronization stalls. Keeping groups local avoids these transfers, but differences in graph size and reusable structure leave some GPUs waiting for others.

## Mechanism

REAL keeps each four-snapshot group on one GPU and synchronizes gradients across devices. With time-invariant input features, IncreConv updates cached first-layer aggregates from added and removed edges. Dense changes trigger full convolution. Separate GPU streams overlap transfers, aggregation and feature projection. Because parameters stay fixed within an iteration, colocated groups can reuse shared snapshots. REAL-L uses integer programming to minimize estimated epoch time after subtracting pairwise reuse savings, with at most two groups per GPU per iteration. REAL-G greedily matches group costs when the solver times out. [PDF page 6](https://jhc.sjtu.edu.cn/~bjiang/papers/Fan_SC2026_REAL.pdf#page=6)

## Reported evidence

Across six datasets and four models on one server with eight H200 GPUs, Figure 7 reports one-layer training speedups over BLAD of 1.11×–3.26× for REAL-L and 1.10×–3.16× for REAL-G, averaging 1.83× and 1.77×. Two-layer averages fell to 1.39× and 1.36× because only the first layer supports reuse. [PDF page 8](https://jhc.sjtu.edu.cn/~bjiang/papers/Fan_SC2026_REAL.pdf#page=8)

## Limits

The graph convolution update omits renormalization of unchanged edges after degree changes. The artifact also constructs temporal network snapshots by sampling edges without using their timestamps.

## What to test

On timestamp-ordered snapshots with abrupt degree changes, does REAL beat BLAD in total time to matched validation accuracy, including profiling and scheduling?
