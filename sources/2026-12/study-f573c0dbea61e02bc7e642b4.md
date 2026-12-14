---
id: "f573c0dbea61e02bc7e642b4"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3789240.3829134"
coverage: "abstract"
venue: "SIGCOMM"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Collective Communication"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W7202168381"
sha256: "33438f3cbd92e6675e33a19b0999ecd4c2a6871763103a988370eb3db629c5ec"
pages: "1"
design_page: "1"
result_page: "1"
---

# Theseus: Runtime-Adaptive GPU Collective Communication with Hot-Swappable Schedules

[SIGCOMM 2026](https://doi.org/10.1145/3789240.3829134) · [OpenAlex abstract](https://api.openalex.org/works/W7202168381)

## Bottleneck

Long-running GPU jobs can encounter workload changes or hardware degradation after communicator initialization. Fixed collective schedules and selection policies cannot respond to those changes.

## Mechanism

Theseus accepts user-defined schedules and selection policies. It uses runtime information from across the cluster to select a suitable replacement and coordinates the transition across GPUs so they switch consistently. [Abstract](https://api.openalex.org/works/W7202168381)

## Reported evidence

Against NCCL, Theseus reports communication speedups of up to 1.61× in stable environments and 2.46× in dynamic environments. End-to-end job completion improved by up to 1.84× with comparable or lower overhead. [Abstract](https://api.openalex.org/works/W7202168381)

## Limits

The abstract omits GPU models, cluster size, workload details and individual switching costs. It also leaves coordination with unfinished collectives unexplained.

## What to test

How long must a hardware slowdown persist before switching schedules reduces total job time relative to NCCL at the target message sizes?
