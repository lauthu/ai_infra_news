---
id: "ccb246c2abdd71866bc94e92"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3789240.3828737"
coverage: "abstract"
venue: "SIGCOMM"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Collective Communication | Other Systems"
version: "NAIC workshop · OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W7202176801"
sha256: "683528486e7274987d49202e51a8c0fb4f8bb146da67ab7767722e08188cc45f"
pages: "1"
design_page: "1"
result_page: "1"
---

# Dragonfly-Ultra: A Scalable, Low-Cost Network Architecture for High-Performance AI Clusters

[SIGCOMM 2026](https://doi.org/10.1145/3789240.3828737) · [NAIC workshop · OpenAlex abstract](https://api.openalex.org/works/W7202176801)

## Bottleneck

Beyond 100,000 GPUs, Clos network costs grow superlinearly. Dragonfly+ reduces costs but introduces routing detours within groups, deadlock risks and additional routing complexity.

## Mechanism

Dragonfly-Ultra changes connectivity between groups to eliminate internal detours. It uses dual-waterline adaptive routing to mitigate congestion, virtual links to avoid deadlock and affinity-aware rank placement to balance traffic across collective phases. [Abstract](https://api.openalex.org/works/W7202176801)

## Reported evidence

In a 4,000-node simulation, AllReduce and AlltoAll completion times fell by up to 18.8% and 39.2% versus Clos, respectively, and by up to 27.9% and 62.1% versus Dragonfly+. Separately, the design projects scaling beyond 260,000 GPUs at 82% of the cost and 81% of the power of three-layer Clos. [Abstract](https://api.openalex.org/works/W7202176801)

## Limits

The abstract omits message sizes and cost assumptions. The smaller simulation leaves collective performance at the proposed maximum scale unverified.

## What to test

Do both collectives retain their completion-time advantage over Clos and Dragonfly+ when concurrent jobs compete for links between groups?
