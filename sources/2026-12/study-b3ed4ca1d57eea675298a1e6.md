---
id: "b3ed4ca1d57eea675298a1e6"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3712285.3759880"
coverage: "paper"
venue: "SC"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training"
version: "arXiv:2507.11683v3 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2507.11683v3"
sha256: "59372825bf3f3440a15e9b3d0a13892fae4346dba46b1bb7f5a16e4a7768d584"
pages: "13"
design_page: "6"
result_page: "9"
---

# PGT-I: Scaling Spatiotemporal GNNs with Memory-Efficient Distributed Training

[SC 2025](https://doi.org/10.1145/3712285.3759880) · [arXiv:2507.11683v3 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2507.11683v3)

## Bottleneck

For traffic forecasting on the full PeMS graph, storing overlapping input and target windows expands 8.71 GB of data to 419.46 GB in double precision. Standard preprocessing exhausts a 512 GB host, while distributing the windows makes global shuffling expensive.

## Mechanism

PGT-I stores one standardized time series and an array of valid start indices per worker. The fixed forecast horizon determines both window lengths and the target offset, so each index reconstructs two adjacent slices on demand. Valid starts exclude positions without a complete target. With the dataset resident on each GPU, workers divide shuffled indices each epoch and retrieve examples locally while keeping the graph intact. They still average gradients through all-reduce. When replication is infeasible, a separate variant partitions the data and shuffles whole batches locally. [PDF page 6](https://arxiv.org/pdf/2507.11683v3#page=6)

## Reported evidence

Section 5.3.2 reports that the 30-epoch PGT-DCRNN workflow on full PeMS, including preprocessing, ran 2.16× faster on four Polaris A100 GPUs and 11.78× faster on 128 than the Dask-based distributed data parallel baseline at matching GPU counts. At 32 workers, peak memory was 90.18 GB versus 53.3 GB for the baseline. [PDF page 9](https://arxiv.org/pdf/2507.11683v3#page=9)

## Limits

Global batch size increased with GPU count. Best validation mean absolute error rose from 1.66 on one GPU to 2.23 on 128, leaving time to equal accuracy unresolved.

## What to test

With global batch size fixed, which method reaches a prespecified PeMS validation error first on 128 GPUs?
