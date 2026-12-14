---
id: "72bdc5b9fe174ae9f247c73a"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/atc25/presentation/kong"
coverage: "paper"
venue: "USENIX ATC"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems"
version: "USENIX ATC 2025 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/atc25-kong.pdf"
sha256: "4da8a2b576761f429848d977136ff3e3dce2e585f8aecddcbaf5754543beacb8"
pages: "21"
design_page: "8"
result_page: "12"
---

# PPipe: Efficient Video Analytics Serving on Heterogeneous GPU Clusters via Pool-Based Pipeline Parallelism

[USENIX ATC 2025](https://www.usenix.org/conference/atc25/presentation/kong) · [USENIX ATC 2025 proceedings PDF](https://www.usenix.org/system/files/atc25-kong.pdf)

## Bottleneck

Older GPUs often miss video inference deadlines when running entire convolutional networks, although they execute some layers efficiently. Fixed GPU chains require closely matched stage latencies and leave surplus slower GPUs idle. Bursty arrivals further complicate batching and intermediate transfers.

## Mechanism

PPipe profiles consecutive layer blocks and uses mixed-integer optimization to choose partition boundaries, GPU pools and a common batch size per pipeline. Pool sizes can differ because the slowest pool’s aggregate throughput determines capacity. Virtual GPUs let faster devices process multiple equal-sized batches concurrently. At runtime, PPipe probes pipelines for resource waiting time, selects the shortest wait and progressively shrinks the batch until the oldest request can meet its deadline. It reserves GPU time and simultaneous sender and receiver bandwidth. If even one request cannot finish in time, it drops the oldest request. [PDF page 8](https://www.usenix.org/system/files/atc25-kong.pdf#page=8)

## Reported evidence

Figure 9 covers four Google Cloud clusters with four L4 or V100 GPUs and twelve P4 or T4 GPUs each. Across 18 vision models served individually with Poisson arrivals, PPipe achieved 42.6%–52.8% higher maximum load factors than No-Partitioning and 16.7%–34.1% higher than DART-r at 99% on-time completion. Both baselines used PPipe’s scheduler. [PDF page 12](https://www.usenix.org/system/files/atc25-kong.pdf#page=12)

## Limits

At twice the single-request L4 latency, PPipe gained nothing over No-Partitioning on HC1-S. Bursty multi-model results came from simulation.

## What to test

Does PPipe retain its advantage over DART-r on physical clusters when concurrent camera streams produce synchronized bursts?
