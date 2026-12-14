---
id: "cd2deb6daee5cec2f5301eef"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/osdi26/presentation/li-suyi"
coverage: "paper"
venue: "OSDI"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems | LLM Serving | Distributed Training"
version: "OSDI 2026 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/osdi26-li-suyi.pdf"
sha256: "6eb4497a2198fa955dacde939104799bd3d980b9e2a5be9374790f3512b7507b"
pages: "18"
design_page: "11"
result_page: "12"
---

# Heterogeneity at Hyperscale: Characterization and Scheduling of Large Production AI Clusters at Alibaba (Operational Systems)

[OSDI 2026](https://www.usenix.org/conference/osdi26/presentation/li-suyi) · [OSDI 2026 proceedings PDF](https://www.usenix.org/system/files/osdi26-li-suyi.pdf)

## Bottleneck

Alibaba’s six-month trace spans 155,410 GPUs from multiple vendors. Distributed training and inference jobs can lack feasible placements when idle GPUs are scattered across servers or switches, or CPUs are scarce. Production services also reserve capacity for traffic peaks.

## Mechanism

Iterative partitioned consolidation searches node groups in parallel. To free a server, it recursively relocates tasks blocking a move while respecting placement rules and locked tasks. It abandons an evacuation if the search fails within three levels. SpotGPU lends voluntarily released resources to spot jobs while keeping service containers warm. If a high-priority arrival cannot fit, the scheduler ranks each node’s spot tasks by GPU count multiplied by time since the last checkpoint. It selects tasks in increasing cost order until demand is covered, then chooses the node with the lowest combined cost. [PDF page 11](https://www.usenix.org/system/files/osdi26-li-suyi.pdf#page=11)

## Reported evidence

Section 4.2 reports 24% shorter spot task completion times than random eviction with placement ignoring colocation and eviction history. High-priority performance was unchanged. Figure 9 reports average GPU allocation of 68% for high-priority jobs alone and 93% including spot jobs. Separately, two months of trace replay showed 20.2% fewer nodes with spare capacity after consolidation. [PDF page 12](https://www.usenix.org/system/files/osdi26-li-suyi.pdf#page=12)

## Limits

The scheduler comparison changes placement and eviction together and omits the exact GPU mix. Allocation alone cannot establish compute utilization.

## What to test

With placement fixed, does cost-aware eviction shorten spot jobs without increasing high-priority scheduling delays at the 99th percentile?
