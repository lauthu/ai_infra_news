---
id: "89e342eff3c23d6ada1c96c2"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3789240.3829178"
coverage: "abstract"
venue: "SIGCOMM"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Collective Communication | Distributed Training | Other Systems"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W7202208753"
sha256: "60775c43a1b18bde188f801de76864971576761b09ff5f5368ddcd57b0297c8d"
pages: "1"
design_page: "1"
result_page: "1"
---

# HyNA: Taming Tail Latency in MoE Training with Hybrid Switch Silicon

[SIGCOMM 2026](https://doi.org/10.1145/3789240.3829178) · [OpenAlex abstract](https://api.openalex.org/works/W7202208753)

## Bottleneck

Sparse, bursty mixture-of-experts gradients overwhelm parameter servers with simultaneous arrivals. Switch aggregators such as ATP incur long tail delays when collisions and overflows require host processing.

## Mechanism

HyNA eliminates dedicated parameter servers and combines line-rate match tables with embedded RISC-V cores. Aggregation exceptions, including hash collisions and floating-point differences, stay within the switch, avoiding additional network round trips. [Abstract](https://api.openalex.org/works/W7202208753)

## Reported evidence

The evaluation combines a 100 Gbps FPGA prototype and 7 nm chip synthesis. Reported silicon area overhead was below 3%. Aggregation throughput reached 7.35× that of BytePS and 1.4× that of ATP. Mixture-of-experts gradient synchronization achieved up to a 1.6× speedup over dynamic in-network aggregation baselines. [Abstract](https://api.openalex.org/works/W7202208753)

## Limits

The abstract omits burst intensity, collision rates and the names of the synchronization baselines. It does not explicitly assign each performance result to an evaluation platform.

## What to test

How does 99th-percentile gradient synchronization time compare with ATP as the frequency of collisions increases at fixed offered load?
