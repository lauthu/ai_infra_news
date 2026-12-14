---
id: "689d6e17c2b749cbd7e81edf"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1109/ISCA66397.2026.00152"
coverage: "abstract"
venue: "ISCA"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Collective Communication | Distributed Training"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W7172406532"
sha256: "ac0faf855517f4c842c520473d39d985bb1ec3253b380b46fdfaf3fb218f7c33"
pages: "1"
design_page: "1"
result_page: "1"
---

# PipeComm: Maximizing Link Utilization Through Pipeline-Aware Collective Communication Synthesis

[ISCA 2026](https://doi.org/10.1109/ISCA66397.2026.00152) · [OpenAlex abstract](https://api.openalex.org/works/W7172406532)

## Bottleneck

Near the end of a single-round training collective, a few remaining transfers leave most links idle. Overlapping rounds can introduce congestion when links have different bandwidths or asymmetric connections.

## Mechanism

PipeComm models multiple chunks in flight across iterations and schedules their transfers together to avoid contention while using otherwise idle links. It provides an optimal synthesis method and a complementary incremental strategy intended to make schedule construction practical on larger topologies. [Abstract](https://api.openalex.org/works/W7172406532)

## Reported evidence

The optimal synthesis strategy reportedly delivers more than 1.39× speedup over competing communication methods. The abstract names no baseline and gives no corresponding speedup for incremental synthesis. [Abstract](https://api.openalex.org/works/W7172406532)

## Limits

Network configurations, collective types, message sizes, hardware and synthesis times are unspecified. The cost of constructing schedules for large networks remains unclear.

## What to test

On a large asymmetric network, how many collective calls are required for incremental synthesis to recover its planning cost relative to single-round scheduling?
