---
id: "932508e1bbd0ab0d6cf182f7"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.vldb.org/pvldb/vol18/p2790-zhong.pdf"
coverage: "paper"
venue: "VLDB"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training"
version: "PVLDB volume 18 PDF"
evidence_url: "https://www.vldb.org/pvldb/vol18/p2790-zhong.pdf"
sha256: "1f48f535618b499ea81ffd61f6072655f639c1a5903626c87e7dc6206feca6b0"
pages: "14"
design_page: "5"
result_page: "10"
---

# Heta: Distributed Training of Heterogeneous Graph Neural Networks

[VLDB 2025](https://www.vldb.org/pvldb/vol18/p2790-zhong.pdf) · [PVLDB volume 18 PDF](https://www.vldb.org/pvldb/vol18/p2790-zhong.pdf)

## Bottleneck

Edge-cut partitioning scatters sampled neighborhoods across machines during heterogeneous graph training. Fetching wide feature vectors consumes network bandwidth, while featureless nodes require trainable embeddings whose updates and optimizer states add host-to-GPU traffic.

## Mechanism

Heta builds a dependency tree rooted at the target node type and assigns its heaviest branches first to the least loaded workers. Replicating shared leaf features enables local aggregation and confines partition boundaries to target nodes. Because aggregation decomposes by relation and is order invariant, workers can aggregate neighbors locally before a designated worker combines partial embeddings and returns their gradients. GPU cache allocation weights each node type’s access count by its miss cost per unit of storage. Each cached learnable feature resides on one GPU to prevent inconsistent updates. [PDF page 5](https://www.vldb.org/pvldb/vol18/p2790-zhong.pdf#page=5)

## Reported evidence

Table 2 reports 80.16 GB of inter-machine traffic per epoch for Heta versus 4,874.39 GB for GraphLearn, a 98.36% reduction when training a two-layer R-GCN on IGB-HET. The experiment used two EC2 g4dn.metal machines with eight T4 GPUs each and a 100 Gbps network. Local data transfers limit the corresponding improvement in epoch time. [PDF page 10](https://www.vldb.org/pvldb/vol18/p2790-zhong.pdf#page=10)

## Limits

Locality increases storage requirements. Table 4 reports 198.15 GB of IGB-HET feature storage for two-hop meta-partitioning versus 105.59 GB for METIS. Individual relations fit on one machine in all benchmarks.

## What to test

Does Heta still shorten epochs versus DGL-Opt when one relation exceeds host memory and requires additional exchanges for split vertices?
