---
id: "c0c7c0df3d8f9770c4b28ac5"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1109/HPCA68181.2026.11408594"
coverage: "paper"
venue: "HPCA"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Collective Communication | LLM Serving | Other Systems"
version: "arXiv:2510.25258v1 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2510.25258v1"
sha256: "3a41f3b7e62b3c7797540616d42ec9a191bffb01166a901abe295d58071ba0eb"
pages: "14"
design_page: "7"
result_page: "11"
---

# MoEntwine: Unleashing the Potential of Wafer-Scale Chips for Large-Scale Expert Parallel Inference

[HPCA 2026](https://doi.org/10.1109/HPCA68181.2026.11408594) · [arXiv:2510.25258v1 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2510.25258v1)

## Bottleneck

Distributing experts across a wafer reduces weight access per device but sends token dispatch and combination traffic across multiple mesh hops. Central links become congested, and replicating popular experts competes for those links because the wafer lacks local disks.

## Mechanism

MoEntwine retains attention all-gather so every member of a tensor-parallel group holds its group’s tokens. It interleaves groups into disjoint neighborhoods containing one member from every group, allowing experts to obtain all required tokens locally. Across wafers, an intra-wafer reduce-scatter precedes a cross-wafer all-gather, keeping subsequent expert exchanges within each wafer. The balancer replicates heavily loaded experts to nearby eligible devices. It transfers weights within neighborhoods during attention all-reduce and between neighborhoods during expert all-to-all. Replication stops when no suitable spare slot remains. [PDF page 7](https://arxiv.org/pdf/2510.25258v1#page=7)

## Reported evidence

Figure 17 reports simulations using NVIDIA B200 profiling data. Across Qwen3 and DeepSeek-V3, four 8×8 wafers containing 256 B200-equivalent devices delivered 39% higher average per-device expert-layer performance than simulated NVL72. Hierarchical mapping reduced all-to-all latency by 71% against baseline wafer mapping. [PDF page 11](https://arxiv.org/pdf/2510.25258v1#page=11)

## Limits

The NVL72 comparison changes device count and expert parallelism. For models such as Mixtral that activate only two experts, longer attention reductions can consume the routing savings. Physical wafer measurements are unavailable.

## What to test

On a physical mesh, can staged expert migration preserve 99th-percentile decoding latency when the request mix changes abruptly and attention provides little communication overlap?
