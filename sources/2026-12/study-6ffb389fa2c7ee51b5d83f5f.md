---
id: "6ffb389fa2c7ee51b5d83f5f"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3731569.3764795"
coverage: "abstract"
venue: "SOSP"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W4414735569"
sha256: "2eb26630da5fb11ea1062a48ce570d386e5144889a20a12d7833616a4d499f9b"
pages: "1"
design_page: "1"
result_page: "1"
---

# Device-Assisted Live Migration of RDMA Devices

[SOSP 2025](https://doi.org/10.1145/3731569.3764795) · [OpenAlex abstract](https://api.openalex.org/works/W4414735569)

## Bottleneck

Cloud AI and high-performance computing workloads need direct access to RDMA adapters. Device passthrough couples virtual machines to physical hardware, complicating migration when devices also communicate directly with one another.

## Mechanism

The design introduces a generic device–hypervisor interface and implements migration support in NVIDIA ConnectX network adapters. A scheme temporarily halts direct communication over the memory fabric, including PCIe, so interacting devices can migrate together transparently to the virtual machine and its network peers. [Abstract](https://api.openalex.org/works/W4414735569)

## Reported evidence

The authors demonstrate migration of virtualized AI and high-performance computing workloads with sub-second downtime even under high RDMA resource utilization. They report no runtime overhead or post-migration performance degradation. [Abstract](https://api.openalex.org/works/W4414735569)

## Limits

The abstract gives no adapter generations, workload sizes, comparison baseline or downtime distribution. Portability beyond ConnectX remains unestablished.

## What to test

Under sustained device-to-device transfers and high RDMA utilization, does migration preserve peer connections and data integrity while keeping worst-case downtime below one second?
