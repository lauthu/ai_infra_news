---
id: "48fcd4dfed0b9544fa924e92"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3789240.3829172"
coverage: "abstract"
venue: "SIGCOMM"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems | GPU Kernel"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W7202172499"
sha256: "287003951cf7958a7e6f5d6dfca2eb7edea35b28ba1cf40ea7c05533585b119c"
pages: "1"
design_page: "1"
result_page: "1"
---

# FabricPerf: Measuring NIC-less Scale-Up Network through GPU Communication Kernel Profiling

[SIGCOMM 2026](https://doi.org/10.1145/3789240.3829172) · [OpenAlex abstract](https://api.openalex.org/works/W7202172499)

## Bottleneck

GPU fabrics without network interface cards lose important measurement points. Coarse application telemetry makes it difficult to distinguish channel imbalance from memory pipeline inefficiency.

## Mechanism

FabricPerf embeds protocol probes and clock synchronization in GPU communication kernels to obtain packet timestamps. It combines those observations with memory pipeline profiles to locate performance bottlenecks. [Abstract](https://api.openalex.org/works/W7202172499)

## Reported evidence

FabricPerf was evaluated on H100 and GB200 NVL72. In separate case studies, work stealing improved channel balance by 46% and throughput by 17.5 GB/s. Changing cache eviction priorities raised the last-level cache read hit rate to approximately 35% from near zero and added 16.07 GB/s of bandwidth. [Abstract](https://api.openalex.org/works/W7202172499)

## Limits

The abstract does not assign each gain to a particular platform, define the channel balance metric or quantify profiling overhead.

## What to test

With profiling disabled after tuning, does work stealing reduce 99th-percentile communication latency on both platforms?
