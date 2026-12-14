---
id: "6c874f71aa8b07c57dcaceac"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3789240.3829136"
coverage: "abstract"
venue: "SIGCOMM"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training | Other Systems"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W7202172119"
sha256: "d7fe19997a1495c6e123225c90af58432754d768b3e8a464470810280a6fffba"
pages: "1"
design_page: "1"
result_page: "1"
---

# GeoOrchestra: Orchestrating Heterogeneous Geo-Distributed Training with Network-Aware Scheduling

[SIGCOMM 2026](https://doi.org/10.1145/3789240.3829136) · [OpenAlex abstract](https://api.openalex.org/works/W7202172119)

## Bottleneck

Geographically distributed training must search a large space of parallel strategies across mismatched compute and memory resources. Contention for limited wide-area bandwidth can disrupt the expected performance of a chosen strategy.

## Mechanism

GeoOrchestra profiles node computation and memory, removes infeasible resource sets and searches for parallel strategies that exploit the remaining hardware differences. It represents wide-area links as a virtual pipe and dynamically allocates time slots to enforce minimum bandwidth guarantees for individual jobs. [Abstract](https://api.openalex.org/works/W7202172119)

## Reported evidence

On a 2,000 km cross-data-center testbed, reported maximum throughput improvements ranged from 1.6× to 1.8× over existing baselines. The authors also report stable execution under real shared-network contention. [Abstract](https://api.openalex.org/works/W7202172119)

## Limits

The abstract does not associate the reported maxima with particular baselines, models, hardware combinations or link rates. Execution stability is unquantified.

## What to test

With identical job placements and bursty competing traffic, does time-slot allocation maintain each job’s bandwidth floor and reduce training step time variability relative to unscheduled sharing?
