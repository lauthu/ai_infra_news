---
id: "8c6c2b8e4a18fc257db2a24a"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3774934.3786445"
coverage: "abstract"
venue: "PPoPP"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W7125957433"
sha256: "d141cbe769b0c28dc00e0d712a7669e16c5d5edf2b46e6d85685cd8bd548b8bb"
pages: "1"
design_page: "1"
result_page: "1"
---

# Elastor: Elastic and Efficient Model Partitioning and Checkpointing for Fault-Tolerant Distributed Training

[PPoPP 2026](https://doi.org/10.1145/3774934.3786445) · [OpenAlex abstract](https://api.openalex.org/works/W7125957433)

## Bottleneck

Partial GPU failures can leave a usable resource pool that no longer fits the original model partition. Saving and reloading checkpoints becomes particularly costly when the partition must change.

## Mechanism

Elastor splits checkpoint tensors into fine-grained pieces independent of the model partition. On recovery, it searches for a heterogeneous partition compatible with the available GPUs and restores tensor pieces into that layout. It also overlaps work to reduce checkpointing and preprocessing overhead. [Abstract](https://api.openalex.org/works/W7125957433)

## Reported evidence

The abstract reports rapid checkpointing and recovery alongside consistent training efficiency as GPU availability changes, without providing timings or relative improvements. [Abstract](https://api.openalex.org/works/W7125957433)

## Limits

The models, GPU configurations, storage bandwidth and baselines are unspecified. The cost of partition search and state redistribution after partial failure is unclear.

## What to test

After one GPU fails within a node, how quickly does Elastor complete the next correct training step compared with recovery using only intact nodes?
