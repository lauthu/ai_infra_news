---
id: "e7e7807d8a9827703cadcfe3"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3789240.3829200"
coverage: "paper"
venue: "SIGCOMM"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | Collective Communication"
version: "Public repository copy"
evidence_url: "https://yanyinglin.github.io/assets/pdf/Connex-Sigcomm26.pdf"
sha256: "7529d30be00b11f49a009f2c0b92d0c580a37585bf4a77cafdf7794189e72dc0"
pages: "14"
design_page: "7"
result_page: "11"
---

# Connex: Endpoint Mobility Primitives for Dynamic LLM Serving

[SIGCOMM 2026](https://doi.org/10.1145/3789240.3829200) · [Public repository copy](https://yanyinglin.github.io/assets/pdf/Connex-Sigcomm26.pdf)

## Bottleneck

Elastic inference pipelines must preserve ordered activation streams while workers migrate. Rebuilding fixed GPU communication groups can stall healthy replicas, and recovery transfers can congest receiver queues precisely when token delivery is most sensitive to delay.

## Mechanism

Connex maps each stable logical endpoint to a physical address and a destination-specific routing epoch. Stale packets trigger redirection, while unexpectedly new epochs prompt a directory refresh. During migration, the sender opens a second connection and replays unacknowledged sequences within a bounded window. The receiver removes duplicates and confirms the highest contiguous sequence before the old connection closes. Separate credits tied to receiver buffer space protect token traffic from background transfers. An established stream that exhausts its credits waits on its assigned path. [PDF page 7](https://yanyinglin.github.io/assets/pdf/Connex-Sigcomm26.pdf#page=7)

## Reported evidence

Section 6.4 reports that under simulated worker preemptions at two requests per second, Connex achieved 100% request success versus 87% for Mooncake and 28% for NCCL-Reconfig, NIXL and ZeroMQ. The Llama3-13B workload used Splitwise-derived requests on five servers with four A40 GPUs each. Internal retransmissions count as successful, provided requests avoid application restarts, client-visible timeouts and dropped streams. At eight requests per second, Connex success fell to 66%. [PDF page 11](https://yanyinglin.github.io/assets/pdf/Connex-Sigcomm26.pdf#page=11)

## Limits

The text leaves the churn interval for those load comparisons unspecified. Deduplication window overflow resets the stream, and permanent model or cache state loss requires application recovery.

## What to test

During overlapping migrations, what fraction of requests deliver every token exactly once in order while meeting the service latency target?
