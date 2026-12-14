---
id: "cc095bd9adeb93d28778f60b"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3789240.3829133"
coverage: "abstract"
venue: "SIGCOMM"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Collective Communication | Distributed Training"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W7202199703"
sha256: "6b1d94b15fbd44206edd700169201f54db65dc4a82cc66b49bd945b850c6c303"
pages: "1"
design_page: "1"
result_page: "1"
---

# PReCCL: Performant and Resilient Collective Communication via Integrated Inband Telemetry and Workload Reallocation

[SIGCOMM 2026](https://doi.org/10.1145/3789240.3829133) · [OpenAlex abstract](https://api.openalex.org/works/W7202199703)

## Bottleneck

One congested or faulty GPU ring or tree can delay an entire training collective even when other communication paths have spare capacity.

## Mechanism

PReCCL counts stalls separately for each virtual topology and carries those measurements on existing collective traffic. At collective boundaries, ranks follow a deterministic epoch protocol to reassign work from struggling topologies to healthier ones without inconsistent assignments. [Abstract](https://api.openalex.org/works/W7202199703)

## Reported evidence

On a 32-GPU testbed, PReCCL reports up to 2.1× faster collective completion and a 1.21× end-to-end training speedup. The abstract gives no separate performance figures for simulation or the 1,024-GPU production cluster. [Abstract](https://api.openalex.org/works/W7202199703)

## Limits

Low overhead is reported above tuned message-size thresholds. The abstract omits those thresholds, the comparison library, GPU models and training workloads.

## What to test

When congestion moves between topologies faster than collectives finish, does reallocation still shorten training steps compared with a fixed work assignment?
