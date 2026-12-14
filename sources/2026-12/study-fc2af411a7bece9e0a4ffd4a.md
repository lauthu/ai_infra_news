---
id: "fc2af411a7bece9e0a4ffd4a"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3767295.3803593"
coverage: "paper"
venue: "EuroSys"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems"
version: "arXiv:2604.07836v1 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2604.07836v1"
sha256: "f2619d05c37741674630a0d2290d7ab4af1a6d1a21e576ebfd92ab2602696c9f"
pages: "17"
design_page: "6"
result_page: "8"
---

# LCMP: Distributed Long-Haul Cost-Aware Multi-Path Routing for Inter-Datacenter RDMA Networks

[EuroSys 2026](https://doi.org/10.1145/3767295.3803593) · [arXiv:2604.07836v1 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2604.07836v1)

## Bottleneck

Long-haul RDMA flows encounter routes with different capacities and propagation delays. Congestion feedback arrives late, and simultaneous flows choosing the cheapest route can overload one port. Moving established flows risks packet reordering and retransmission.

## Mechanism

LCMP precomputes a compact path cost from propagation delay and provisioned capacity. For each new flow, the edge switch combines that cost with local queue occupancy, smoothed queue growth and a penalty for sustained congestion. It discards the more expensive half of the candidates and hashes the flow across the remainder to spread simultaneous arrivals. The switch caches the selected port so subsequent packets retain their ordering. If that port fails, the next packet triggers selection among healthy alternatives. [PDF page 6](https://arxiv.org/pdf/2604.07836v1#page=6)

## Reported evidence

Figure 5 reports 36%–41% lower median and 56%–68% lower 99th-percentile flow completion slowdown than ECMP for Web Search traffic between DC1 and DC8 at 30%, 50% and 80% load. The nine-server testbed used SoftRoCE over Ethernet and Mininet to emulate long-haul links. In the separate 13-datacenter NS-3 simulation, Figure 7 shows essentially unchanged median slowdown and roughly 2%–9% lower 99th-percentile completion time versus ECMP. [PDF page 8](https://arxiv.org/pdf/2604.07836v1#page=8)

## Limits

Only 20 of 78 simulated datacenter pairs had multiple routes. Established flows depend on host congestion control when queues grow. Native high-speed RDMA measurements were unavailable.

## What to test

With physical RDMA adapters, does LCMP retain its tail advantage over ECMP when congestion develops after large transfers have begun?
