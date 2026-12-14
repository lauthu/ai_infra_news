---
id: "f97e1677cda67cf2627cecdb"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/osdi26/presentation/du"
coverage: "paper"
venue: "OSDI"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | KV Cache"
version: "OSDI 2026 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/osdi26-du.pdf"
sha256: "494be63bc7b5fc66a25acf504cf84633e05f9f84448f5fb0ed1bdbff62d0eb79"
pages: "17"
design_page: "6"
result_page: "11"
---

# Efficient LLM Serving on Commodity GPU Clusters with Data-Reduced Cross-Instance Orchestration

[OSDI 2026](https://www.usenix.org/conference/osdi26/presentation/du) · [OSDI 2026 proceedings PDF](https://www.usenix.org/system/files/osdi26-du.pdf)

## Bottleneck

On commodity GPU clusters, incoming prefills interrupt decoding and prevent large decode batches from accumulating. Assigning the phases to separate instances avoids interference but makes transferring the key-value cache a bandwidth bottleneck. Both effects constrain throughput under first-token and subsequent-token latency targets.

## Mechanism

EcoServe gives each instance extended prefill and decode windows while keeping each request’s cache local. It staggers prefill windows cyclically across cooperating instances so new requests can enter while others decode. The scheduler estimates pending prefill duration from profiling and checks it against the first-token deadline, remaining cache memory and mean time saved by active decodes running ahead of their token deadlines. If an instance fails these checks, the scheduler tries the next one. Requests wait when none qualifies. Capacity changes incrementally, with scheduler handles transferred between groups to avoid restarting active instances. [PDF page 6](https://www.usenix.org/system/files/osdi26-du.pdf#page=6)

## Reported evidence

Section 4.3 and Figure 10 report that on NVIDIA A800 GPUs serving CodeLlama2-34B with ShareGPT, tightening first-token and per-token targets from 5 seconds and 100 milliseconds to 1 second and 50 milliseconds reduced throughput at 99% attainment from 42 to 18 requests per second for EcoServe, from 16 to 6.4 for vLLM and from 28 to 7.6 for Sarathi. [PDF page 11](https://www.usenix.org/system/files/osdi26-du.pdf#page=11)

## Limits

Mean decode slack can conceal individual requests with little time to spare. The reported first-token metric also includes the wait before decoding begins.

## What to test

Under bursty arrivals, does EcoServe preserve its throughput advantage when every individual token gap must satisfy the latency bound?
