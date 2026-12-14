---
id: "159dff84d6054be15ee5b22d"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3767295.3769330"
coverage: "abstract"
venue: "EuroSys"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Collective Communication | Distributed Training"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W7155516380"
sha256: "21455f87a7a189b33ce9b9a82200e4ae018af1fddc5eed3d8326560a47cdb1b7"
pages: "1"
design_page: "1"
result_page: "1"
---

# Multipath Collective Communication Beyond Scale-up Networks in GPU Clouds

[EuroSys 2026](https://doi.org/10.1145/3767295.3769330) · [OpenAlex abstract](https://api.openalex.org/works/W7155516380)

## Bottleneck

GPU training collectives confined to the scale-up network leave potential scale-out bandwidth unused. Hardware offload restricts traffic steering and hides the transmission measurements needed to divide traffic effectively.

## Mechanism

MPCCS uses two transmission windows to split collective flows across both networks at runtime. It estimates the bandwidth-delay product to adapt the split despite hidden transmission state. It also coordinates related flows as a coflow to synchronize multipath execution across a collective. [Abstract](https://api.openalex.org/works/W7155516380)

## Reported evidence

The supplied abstract reports an implementation and mentions testbed experiments, but ends before presenting measured performance, hardware configurations or baseline comparisons. [Abstract](https://api.openalex.org/works/W7155516380)

## Limits

The fragment provides no estimation error measurements or evidence that the synchronization strategy maintains performance when competing traffic changes available scale-out bandwidth.

## What to test

Under bursty scale-out traffic, does adaptive splitting reduce tail AllReduce latency compared with both scale-up-only execution and a fixed traffic split?
