---
id: "2a6ce9d5e38a95ab912eda01"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/atc25/presentation/lu"
coverage: "paper"
venue: "USENIX ATC"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems"
version: "USENIX ATC 2025 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/atc25-lu.pdf"
sha256: "a876c879cf93008f225796cb2252f0a38e8b13ea1310272657f716c78b17914d"
pages: "17"
design_page: "6"
result_page: "13"
---

# Fast Distributed Transactions for RDMA-based Disaggregated Memory

[USENIX ATC 2025](https://www.usenix.org/conference/atc25/presentation/lu) · [USENIX ATC 2025 proceedings PDF](https://www.usenix.org/system/files/atc25-lu.pdf)

## Bottleneck

Replicated transactions over disaggregated memory hold write locks across multiple network round trips. Sending logs and updated objects separately consumes bandwidth, while memory nodes have little processing capacity for copying data or scheduling urgent transactions.

## Mechanism

HDTX can commit an uncontended read-modify-write transaction in two round trips when object locations are cached and the access set is known. First, the coordinator batches RDMA lock requests with reads. Separate ticket queues let urgent requests precede waiting ordinary requests without displacing the current holder. Next, the coordinator validates read-only versions and visibility while replicating redo logs and marking locked objects invisible. Logging leaves application values untouched, so failed validation permits discarding the logs, restoring visibility and releasing locks. Successful validation and acknowledgments from every replica allow commitment. Memory-side network adapters then apply logs locally, advance versions, restore visibility and release locks asynchronously. [PDF page 6](https://www.usenix.org/system/files/atc25-lu.pdf#page=6)

## Reported evidence

In Figure 13, with 420 coordinators across three compute servers and two replicated Intel Optane memory nodes using Mellanox ConnectX-3 adapters, HDTX increased TPC-C throughput by 81.8% and reduced average latency by 64.1% versus FORD. [PDF page 13](https://www.usenix.org/system/files/atc25-lu.pdf#page=13)

## Limits

TPC-C throughput declined above 140 coordinators across all systems. Failed validations waste log bandwidth. The reported latency measures intervals between commits, leaving individual request response times unclear.

## What to test

At equal offered load, does HDTX improve client-observed 99th-percentile latency for urgent transactions without increasing ordinary transaction timeouts versus FORD?
