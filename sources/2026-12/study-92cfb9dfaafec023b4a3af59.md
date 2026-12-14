---
id: "92cfb9dfaafec023b4a3af59"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3789240.3829181"
coverage: "paper"
venue: "SIGCOMM"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Collective Communication | Distributed Training"
version: "arXiv:2602.17254v2 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2602.17254v2"
sha256: "5ce5f24ebed0f409c81e09cd60e4eb811b97b2851e6450903e63e78d60f89e6c"
pages: "20"
design_page: "8"
result_page: "12"
---

# Trivance: Latency-Optimal AllReduce by Shortcutting Multiport Networks

[SIGCOMM 2026](https://doi.org/10.1145/3789240.3829181) · [arXiv:2602.17254v2 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2602.17254v2)

## Bottleneck

Mirroring AllReduce across two ring ports reduces message size but leaves the number of communication rounds unchanged. Reducing startup delays for gradient synchronization requires reaching more peers per round without concentrating traffic on shared links.

## Mechanism

Trivance exchanges partial results simultaneously with peers in opposite directions at distances of one, three and then nine hops. Each rank combines both arrivals with its local result before advancing. On a ring of 3ˢ nodes, the three contributing neighborhoods are disjoint, so coverage triples each round and reaches every node in s rounds, meeting the two-port lower bound. On seven nodes, a two-hop second exchange covers the four remaining contributors. The bandwidth-oriented variant forwards only blocks needed downstream during ReduceScatter and reverses the schedule for AllGather, doubling the round count. On tori, vector partitions rotate through distinct dimensions. [PDF page 8](https://arxiv.org/pdf/2602.17254v2#page=8)

## Reported evidence

Figure 12 reports 8% lower completion time than Swing for a 128 MiB AllReduce on a simulated 16 × 16 × 16 torus with 800 Gb/s links. The packet-level simulations compare each algorithm’s faster variant. [PDF page 12](https://arxiv.org/pdf/2602.17254v2#page=12)

## Limits

The simulator allows independent injection through each port. A delayed matching chunk stalls joint reduction, and no physical torus implementation establishes the synchronization cost.

## What to test

How much arrival skew between the two receive streams erases the 128 MiB advantage over Swing on a physical torus?
