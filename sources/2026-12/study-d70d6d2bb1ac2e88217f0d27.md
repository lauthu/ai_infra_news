---
id: "d70d6d2bb1ac2e88217f0d27"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/nsdi25/presentation/warraich"
coverage: "paper"
venue: "NSDI"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Collective Communication | Distributed Training"
version: "NSDI 2025 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/nsdi25-warraich.pdf"
sha256: "d13c110817ca83e5b86308d665f733347ad6f8dbeef5f9aafa228666827b70fe"
pages: "20"
design_page: "7"
result_page: "11"
---

# OptiReduce: Resilient and Tail-Optimal AllReduce for Distributed Deep Learning in the Cloud

[NSDI 2025](https://www.usenix.org/conference/nsdi25/presentation/warraich) · [NSDI 2025 proceedings PDF](https://www.usenix.org/system/files/nsdi25-warraich.pdf)

## Bottleneck

In synchronous data-parallel training, a slow worker or network retransmission can stall every GPU during gradient aggregation. Shortening the wait risks repeatedly losing particular gradient entries and delaying convergence.

## Mechanism

Transpose AllReduce splits each gradient bucket into one shard per worker. Workers send shards directly to rotating owners, which average available contributions and broadcast the results. Direct delivery limits the propagation of losses through intermediate workers. OptiReduce sets communication deadlines from the 95th percentile of reliable warmup timings. Once packets from the final 1% of every sender’s transmission have arrived and the receive buffer empties, a shorter waiting period adapts to recent losses. Above 2% loss, randomized Hadamard encoding spreads the effect of missing entries across the decoded bucket. [PDF page 7](https://www.usenix.org/system/files/nsdi25-warraich.pdf#page=7)

## Reported evidence

Table 1 reports that GPT-2 on SST-2 reached 98% accuracy in 97 minutes with OptiReduce versus 135 minutes with NCCL Tree. The local cluster used eight V100 GPUs and 25 Gbps networking, with background workloads producing a 99th-percentile latency three times the median. OptiReduce dropped 0.18% of gradient entries. [PDF page 11](https://www.usenix.org/system/files/nsdi25-warraich.pdf#page=11)

## Limits

The deadlines cover communication while gradient averaging still runs on CPUs. The 72-worker and 144-worker experiments simulated synthetic collectives, leaving training convergence at those scales unmeasured.

## What to test

If one worker consistently lags while processing a distinct data distribution, does OptiReduce still reach matched validation accuracy sooner than NCCL Tree?
