---
id: "adfefbc4aac67d6e42581a2e"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.vldb.org/pvldb/vol19/p4658-schule.pdf"
coverage: "paper"
venue: "VLDB"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel | Other Systems"
version: "Demonstration · PVLDB volume 19 PDF"
evidence_url: "https://www.vldb.org/pvldb/vol19/p4658-schule.pdf"
sha256: "5a875a9a6744e5a812475508c705ecda567676563d341f522f4578602e5a506e"
pages: "4"
design_page: "2"
result_page: "4"
---

# Into the CUDA Multiverse of Runtime Compilation: Exploring Kernel Fusion Strategies for GPU Database Systems

[VLDB 2026](https://www.vldb.org/pvldb/vol19/p4658-schule.pdf) · [Demonstration · PVLDB volume 19 PDF](https://www.vldb.org/pvldb/vol19/p4658-schule.pdf)

## Bottleneck

Interactive GPU databases pay repeated compiler initialization and header parsing costs when compiling each query pipeline separately. Combining execution stages can reduce launch overhead, but join probes must wait for completed builds and different stages may require different grid sizes.

## Mechanism

CUDA Code-General splits query plans at pipeline boundaries such as joins. Fused compilation submits all kernel sources to NVIDIA’s runtime compiler in one invocation. The host retrieves each kernel by name and launches it sequentially with independent grid dimensions. Cooperative groups combine the stages inside one kernel, using grid-wide barriers to make completed join structures visible before probing. All blocks must reside on the GPU simultaneously, so grid-stride loops handle tables exceeding the resident grid’s capacity. Dynamic parallelism delegates separately sized child kernels to a GPU parent that synchronizes between stages. [PDF page 2](https://www.vldb.org/pvldb/vol19/p4658-schule.pdf#page=2)

## Reported evidence

Section 4 reports that compiling the seven kernels of TPC-H Query 8 at scale factor 1 on a Xeon W-2295 system with an RTX A2000 took 576 ms with separate NVRTC invocations and 98 ms with fused compilation, a 5.9× compilation speedup. [PDF page 4](https://www.vldb.org/pvldb/vol19/p4658-schule.pdf#page=4)

## Limits

Sections 2 and 3 give approximate timings of 420 and 91 ms for the same comparison without explaining the discrepancy. Matched execution times are unavailable for establishing an overall latency winner.

## What to test

With compiled code cached, which execution strategy minimizes Query 8 latency as join selectivity and table size vary?
