---
id: "f3eaee370cc59190997d2d4c"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1109/ISCA66397.2026.00109"
coverage: "abstract"
venue: "ISCA"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W7172390822"
sha256: "226e312d470abed9b9db535c267955f055528d66f5e61a2db56c5096c38d8956"
pages: "1"
design_page: "1"
result_page: "1"
---

# Coarse-Grained Duplication First, Fine-Grained Deduplication Later: Duplication-Centric Multi-GPU Memory Management

[ISCA 2026](https://doi.org/10.1109/ISCA66397.2026.00109) · [OpenAlex abstract](https://api.openalex.org/works/W7172390822)

## Bottleneck

Fine-grained migration and replication in multi-GPU unified virtual memory underuse recent NVLink bandwidth. Larger transfers improve bandwidth utilization but can create unnecessary remote accesses and replica updates.

## Mechanism

CDFD initially duplicates data in large regions using spare GPU memory. It then revises replication decisions at finer granularity, removing unnecessary copies to reduce remote update traffic while retaining the transfer efficiency of large regions. [Abstract](https://api.openalex.org/works/W7172390822)

## Reported evidence

CDFD reports average performance improvements of 66% over GPS and 65% over GRIT for multi-GPU memory management. [Abstract](https://api.openalex.org/works/W7172390822)

## Limits

The approach depends on available GPU memory and favorable interconnect behavior. The abstract omits GPU models, workload composition and the precise performance metric.

## What to test

How much spare GPU memory does CDFD need to outperform GRIT as writes to shared data become more frequent?
