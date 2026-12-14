---
id: "ead3b784ca948ecf787dc5d3"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3767295.3769316"
coverage: "paper"
venue: "EuroSys"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | KV Cache"
version: "arXiv:2510.11938v2 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2510.11938v2"
sha256: "1747b46637d1d5f1bd13f204e1584b4547720a240834178f499ce86a0d972bda"
pages: "17"
design_page: "9"
result_page: "11"
---

# FlexPipe: Adapting Dynamic LLM Serving Through Inflight Pipeline Refactoring in Fragmented Serverless Clusters

[EuroSys 2026](https://doi.org/10.1145/3767295.3769316) · [arXiv:2510.11938v2 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2510.11938v2)

## Bottleneck

Serverless clusters scatter available GPUs across hosts, making frequent tensor synchronization expensive. Smaller pipeline stages load faster and accommodate larger batches during traffic bursts, but every additional stage increases communication costs during steady traffic.

## Mechanism

FlexPipe profiles operators and uses dynamic programming to choose partition boundaries that preserve logical blocks and keep related weights contiguous for later merging. It scores stage counts and batch sizes using throughput, latency and arrival variability. It splits stages during bursts and merges them as traffic stabilizes. Placement favors servers retaining model weights and avoids resource paths busy with other scaling operations. During migration, a token-level validity mask selects key and value entries for asynchronous transfer while the original pipeline continues decoding. The scheduler then switches request routing. [PDF page 9](https://arxiv.org/pdf/2510.11938v2#page=9)

## Reported evidence

Figure 8(b) reports results on 82 GPUs across 42 servers using Azure Functions traces and Splitwise prompts. At a baseline of 20 requests per second and an interarrival coefficient of variation of 2, FlexPipe reduced end-to-end latency by 46.9% versus MuxServe. Queueing time fell 72.6% despite communication increasing from 45 to 105 ms. The comparison does not specify the model or GPU type. [PDF page 11](https://arxiv.org/pdf/2510.11938v2#page=11)

## Limits

The consistency protocol leaves unclear how tokens generated during asynchronous copying reach the new pipeline before routing switches.

## What to test

During repeated pipeline changes with long generations, does greedy decoding match a fixed pipeline token for token while reducing tail latency at equal GPU budgets?
