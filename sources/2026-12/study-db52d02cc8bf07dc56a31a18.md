---
id: "db52d02cc8bf07dc56a31a18"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1109/HPCA68181.2026.11408582"
coverage: "abstract"
venue: "HPCA"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Collective Communication | Distributed Training"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W7133558596"
sha256: "354aecd99d2793bacaacf7fca97ef0ca293dd69937496b54028ecd41517500c7"
pages: "1"
design_page: "1"
result_page: "1"
---

# SCALE: Tackling Communication Bottlenecks in Confidential Distributed Machine Learning

[HPCA 2026](https://doi.org/10.1109/HPCA68181.2026.11408582) · [OpenAlex abstract](https://api.openalex.org/works/W7133558596)

## Bottleneck

Confidential distributed training requires encrypted transfers between confidential virtual machines and GPUs and among GPUs. Encryption delays during collective communication can substantially increase training time.

## Mechanism

SCALE uses otherwise underutilized GPU resources for cooperative encryption, optimizes encryption and authentication, and adapts the communication algorithm to confidential execution. Its opportunity depends on GPU capacity remaining available during training. [Abstract](https://api.openalex.org/works/W7133558596)

## Reported evidence

Using real workloads and execution traces from four HGX H100/H200 clusters, SCALE estimates a 40% to 70% reduction in communication-related security costs. Confidential mode was unavailable, so the authors modeled encryption overhead from hardware specifications. [Abstract](https://api.openalex.org/works/W7133558596)

## Limits

The abstract leaves the comparison baseline and cost metric unspecified. The modeled savings do not establish a measured end-to-end training speedup under confidential execution.

## What to test

With confidential mode enabled, how much does SCALE reduce training step time against standard confidential collectives as GPU utilization increases?
