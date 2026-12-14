---
id: "bff175319fbb0c05d1b83deb"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.mlsys.org/paper_files/paper/2026/hash/949c07bf8756d51642c40b541c7306a8-Abstract-Conference.html"
coverage: "paper"
venue: "MLSys"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training | Collective Communication"
version: "MLSys 2026 proceedings PDF"
evidence_url: "https://proceedings.mlsys.org/paper_files/paper/2026/file/949c07bf8756d51642c40b541c7306a8-Paper-Conference.pdf"
sha256: "760c8d438d9f4b1a868b609b3be83474b644d9d0db5c7dba0486d3842b7eb77f"
pages: "21"
design_page: "7"
result_page: "12"
---

# NEST: Network- and Memory-Aware Device Placement for Distributed Deep Learning

[MLSys 2026](https://proceedings.mlsys.org/paper_files/paper/2026/hash/949c07bf8756d51642c40b541c7306a8-Abstract-Conference.html) · [MLSys 2026 proceedings PDF](https://proceedings.mlsys.org/paper_files/paper/2026/file/949c07bf8756d51642c40b541c7306a8-Paper-Conference.pdf)

## Bottleneck

Pipeline stages with equal computation can have substantially different execution times when some cross oversubscribed network links. Checking device memory only after placement can force additional sharding and collective communication that further slow distributed transformer training.

## Mechanism

NEST profiles alternative tensor and expert partitions that preserve layer dependencies, then searches backward over pipeline boundaries, device allocations and replication. Because the producer of incoming activations remains unplaced, the solver stores a separate best bottleneck latency for each possible network locality level of that producer. When extending a partial pipeline, it selects the corresponding communication cost and minimizes the larger of the new stage latency and the existing bottleneck. The memory model accounts for activations retained by in-flight microbatches. If a stage exceeds capacity, the solver progressively increases ZeRO sharding and includes the resulting collective overhead. [PDF page 7](https://proceedings.mlsys.org/paper_files/paper/2026/file/949c07bf8756d51642c40b541c7306a8-Paper-Conference.pdf#page=7)

## Reported evidence

Section 5.4 reports measured training throughput of 1.8× Alpa-O’s on 16 V100 GPUs, two per node, using a 790-million-parameter Mixtral variant with microbatches of one. On eight V100 GPUs, throughput was within 7% of Alpa-O while optimization took five minutes versus one hour. [PDF page 12](https://proceedings.mlsys.org/paper_files/paper/2026/file/949c07bf8756d51642c40b541c7306a8-Paper-Conference.pdf#page=12)

## Limits

The 1,024-H100 evaluation combines profiled computation with simulated collectives. Grouping network paths into locality levels may conceal differences in congestion within each level.

## What to test

Does NEST still outperform Phaze in measured training throughput when nominally equivalent rack links carry substantially different background traffic?
