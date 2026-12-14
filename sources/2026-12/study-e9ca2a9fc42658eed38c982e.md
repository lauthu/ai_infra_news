---
id: "e9ca2a9fc42658eed38c982e"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3789240.3828750"
coverage: "paper"
venue: "SIGCOMM"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving"
version: "NAIC workshop · arXiv:2610.41160v1 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2610.41160v1"
sha256: "53c6aff314703ca0aff9b6ee70ebea62e6271a2be21a6447bbbf6caa1252d7b2"
pages: "7"
design_page: "4"
result_page: "5"
---

# ARK: Avoiding Routing Collisions for KV Cache Transfer in Disaggregated LLM Inference

[SIGCOMM 2026](https://doi.org/10.1145/3789240.3828750) · [NAIC workshop · arXiv:2610.41160v1 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2610.41160v1)

## Bottleneck

When prefill and decoding run on separate GPU pools, the first token must wait for a potentially gigabyte-scale KV cache transfer. Equal-cost multipath routing (ECMP) can assign several long transfers to one spine while others sit idle. Continuous transmission leaves few safe opportunities to change paths.

## Mechanism

At startup, each sender groups source ports by the spine selected by the switch hash for each peer. This mapping depends on the other four flow fields remaining fixed. At admission, ARK selects an unreserved path from its local table, chooses a matching port and broadcasts the reservation. Completion triggers a release broadcast. Concurrent claims are ordered by timestamp and host identifier, with the losing sender choosing again. If all paths are reserved, ARK selects one randomly. [PDF page 4](https://arxiv.org/pdf/2610.41160v1#page=4)

## Reported evidence

Figure 2 reports packet-level simulations of 1,000 LLaMA-3-8B requests with Zipf-distributed prompt lengths, 16 GPUs, four spines and 100 Gbps links. At 25 requests/s, ARK reduced mean and 95th-percentile transfer times by 27.3% and 34.0% versus ECMP. At 30 requests/s, these gains narrowed to 13.8% and 12.4%. Section 4.3 estimates approximately 13% lower mean time to first token at 25 requests/s using H100 compute profiles. [PDF page 5](https://arxiv.org/pdf/2610.41160v1#page=5)

## Limits

Algorithm 1 releases paths without checking reservation ownership. A randomly assigned fallback flow could finish first and mark an occupied path free. Physical cluster measurements are unavailable.

## What to test

Does ARK retain its tail latency advantage over ECMP on a physical cluster when bursts force multiple transfers to share reserved paths?
