---
id: "2ca5138d207d8af1ed2ac74d"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3760250.3762231"
coverage: "paper"
venue: "ASPLOS"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems"
version: "arXiv:2509.11134v1 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2509.11134v1"
sha256: "d87bf5a1bbe87eb671c56661b502ec00170359006908851444b0c4d9e7cde8dc"
pages: "15"
design_page: "9"
result_page: "11"
---

# GFS: A Preemption-aware Scheduling Framework for GPU Clusters with Predictive Spot Instance Management

[ASPLOS 2026](https://doi.org/10.1145/3760250.3762231) · [arXiv:2509.11134v1 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2509.11134v1)

## Bottleneck

Shared GPU clusters must accommodate nonpreemptible high-priority jobs while lending spare capacity to spot workloads. Static quotas can overcommit GPUs during demand peaks, causing repeated evictions and lost computation, yet conservative reservations leave capacity idle and delay gang-scheduled jobs.

## Mechanism

GFS separates each organization's demand history into trend and cyclical components, then incorporates calendar and business features to predict a demand distribution. The allocator combines upper-quantile demand peaks across organizations and adjusts spot quotas using observed evictions and waiting times. Placement first favors tightly packed nodes hosting similar workloads. If a high-priority job cannot obtain idle GPUs, the scheduler considers evicting spot jobs. It estimates unsaved work from GPU count and elapsed time since the last checkpoint, preserves expensive jobs where possible and selects a node by balancing eviction frequency against lost GPU time. [PDF page 9](https://arxiv.org/pdf/2509.11134v1#page=9)

## Reported evidence

In Table 5b, trace-driven simulation of 2,296 A100 GPUs at twice the original spot submission rate gives GFS an average spot queue time of 575.4 seconds versus 5,016.8 seconds for Lyra. Spot eviction rates were 1.21% and 1.78%, respectively. High-priority queue times averaged 27.7 versus 113.7 seconds. [PDF page 11](https://arxiv.org/pdf/2509.11134v1#page=11)

## Limits

Equation 9 as printed subtracts at least the full cluster capacity from capacity, preventing positive spot inventory even under light demand. The implemented correction is unspecified, complicating reproduction of the quota policy.

## What to test

Under synchronized tenant demand spikes, does the deployed quota controller maintain its target eviction rate while preserving the high-priority queue-time advantage over Lyra?
