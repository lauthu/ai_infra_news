---
id: "ae620c4c65be05abef840bfb"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3767295.3803590"
coverage: "paper"
venue: "EuroSys"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training | Collective Communication"
version: "Public repository copy"
evidence_url: "https://i.cs.hku.hk/~cwu/papers/gcqi-eurosys26.pdf"
sha256: "e10adca3556d78dba42b39f92afc59c725fea32fc5738a778b02dfc86d860a92"
pages: "21"
design_page: "9"
result_page: "12"
---

# HetAuto: Cross-Cluster Auto-Parallelism for Heterogeneous Distributed Training

[EuroSys 2026](https://doi.org/10.1145/3767295.3803590) · [Public repository copy](https://i.cs.hku.hk/~cwu/papers/gcqi-eurosys26.pdf)

## Bottleneck

Across heterogeneous clusters, optimizing transformer pipeline stages independently can impose expensive tensor redistribution on slow links. Uniform parallelism constrains stage size to the smallest cluster, while searching every combination of stage layouts becomes prohibitively expensive.

## Mechanism

HetAuto assigns consecutive stages of complete transformer layers to each cluster. Only pipeline parallelism crosses clusters. Monte Carlo tree search selects microbatch counts, cluster order, layer assignments and one data, context and tensor parallelism configuration per cluster. A random forest predicts layer latency from hardware profiles. Analytical models estimate communication costs and reject plans exceeding memory capacity. Virtual-1F1B schedules host copies and the intervening asynchronous network transfer as a virtual pipeline stage. Receivers synchronize when computation needs the tensor. For mismatched layouts, designated devices gather slices within shared batch partitions, transfer them and scatter them locally. [PDF page 9](https://i.cs.hku.hk/~cwu/papers/gcqi-eurosys26.pdf#page=9)

## Reported evidence

In Figure 7, experiment 3, HetAuto achieved up to 1.57× Uniform’s measured training throughput for a 96-layer Llama with 8,192-token sequences and global batch size 512 across 32 H20, 64 H800, 128 A100 and 512 Ascend A2 devices. Both systems shared the cost model, scheduling and resharding optimizations. HetAuto selected 18 pipeline stages versus Uniform’s 23. [PDF page 12](https://i.cs.hku.hk/~cwu/papers/gcqi-eurosys26.pdf#page=12)

## Limits

The planner assumes stable bandwidth measured once during profiling. Shared links could change the ranking of plans, and online adaptation remains unevaluated.

## What to test

Under fluctuating inter-cluster bandwidth, does HetAuto still outperform Uniform in sustained tokens per second after accounting for replanning time?
