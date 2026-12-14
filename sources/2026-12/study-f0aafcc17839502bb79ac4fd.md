---
id: "f0aafcc17839502bb79ac4fd"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/osdi25/presentation/ren"
coverage: "paper"
venue: "OSDI"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Collective Communication | LLM Serving | Distributed Training"
version: "OSDI 2025 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/osdi25-ren.pdf"
sha256: "7e37f3e1e5cd5557b764dcdfaef4284791448a942ea0c28697ca3a83d409eb87"
pages: "19"
design_page: "9"
result_page: "12"
---

# Enabling Efficient GPU Communication over Multiple NICs with FuseLink

[OSDI 2025](https://www.usenix.org/conference/osdi25/presentation/ren) · [OSDI 2025 proceedings PDF](https://www.usenix.org/system/files/osdi25-ren.pdf)

## Bottleneck

Uneven expert routing and variable prompt lengths can saturate one GPU’s network adapter while others sit idle. Spreading transfers across adapters through PCIe alone still bottlenecks on the originating GPU’s interface and risks delaying neighboring workers.

## Mechanism

FuseLink monitors completed operations from each adapter’s highest-priority worker. Receivers advertise idle adapters through transfer credits, which senders combine with local load information to schedule chunks. For an indirect route, FuseLink remaps the network buffer to physical memory on a GPU directly attached to the selected adapter. Ordinary buffer writes then traverse NVLink without a separate copy. FuseLink limits outstanding relay requests and redirects subsequent transfers to the original adapter when the neighboring worker resumes communication. [PDF page 9](https://www.usenix.org/system/files/osdi25-ren.pdf#page=9)

## Reported evidence

Table 4 evaluates four OPT-30B serving instances per server with two-way tensor parallelism, eight NVIDIA Hopper GPUs and eight 400 Gb/s adapters. Against NCCL with PXN and static binding, FuseLink reduced median time to first token from 174.46 to 122.61 ms and the 99th percentile from 297.49 to 259.73 ms. Request arrivals followed a simulated Poisson process with an unspecified rate. [PDF page 12](https://www.usenix.org/system/files/osdi25-ren.pdf#page=12)

## Limits

Completion-based monitoring detects contention late. Frequent route changes can incur repeated remapping costs of approximately 95–193 µs each. Balanced ring all-reduce offers little spare bandwidth.

## What to test

Under bursty serving traffic, does FuseLink reduce tail latency without delaying short transfers from workers whose adapters it borrows?
