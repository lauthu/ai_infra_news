---
id: "91cb01f118fb4ad35ffb46ed"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3767295.3769386"
coverage: "abstract"
venue: "EuroSys"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W7155541779"
sha256: "686d169a1b876570dacfe66b685f47e9c7251327b0a0ca1eeb41910803f069a2"
pages: "1"
design_page: "1"
result_page: "1"
---

# Not A DPU in Name Only! Unleashing RDMA-capable DPUs in Multi-Tenant Serverless Clouds with NADINO

[EuroSys 2026](https://doi.org/10.1145/3767295.3769386) · [OpenAlex abstract](https://api.openalex.org/works/W7155541779)

## Bottleneck

Local shared memory leaves substantial CPU overhead in cross-node serverless communication. Multiple tenants contend for network resources, while redundant data movement can overwhelm the limited processing capacity of network accelerators.

## Mechanism

NADINO converts incoming traffic to RDMA at cloud ingress, shares memory between the host and data processing unit, and offloads transmission to network hardware. A lightweight proxy manages cross-node transfers, isolates tenant functions from communication resources and enforces fairness under contention. [Abstract](https://api.openalex.org/works/W7155541779)

## Reported evidence

Preliminary experiments report a 20.9× increase in requests per second with offloading enabled. Latency fell by a factor of 21 in the best case, with savings of up to seven CPU cores while using two accelerator cores. [Abstract](https://api.openalex.org/works/W7155541779)

## Limits

The abstract omits the baseline configuration, hardware models, request sizes and tenant counts. Aggregate performance gains leave fairness under contention unquantified.

## What to test

When one tenant saturates the network, how does the proxy’s fairness policy affect the 99th-percentile latency of other tenants’ small requests?
