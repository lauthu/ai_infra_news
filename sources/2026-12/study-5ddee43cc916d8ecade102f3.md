---
id: "5ddee43cc916d8ecade102f3"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3695053.3731051"
coverage: "abstract"
venue: "ISCA"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | KV Cache"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W4411486169"
sha256: "0c836c8ab4ed98807664a0dc51f8ee79a32b3e438ce6c31800ffb53dee76e44f"
pages: "1"
design_page: "1"
result_page: "1"
---

# Hybe: GPU-NPU Hybrid System for Efficient LLM Inference with Million-Token Context Window

[ISCA 2025](https://doi.org/10.1145/3695053.3731051) · [OpenAlex abstract](https://api.openalex.org/works/W4411486169)

## Bottleneck

Long contexts consume enough key and value memory to restrict batching, leaving GPU compute underused during bandwidth-bound decoding despite high utilization during prefill.

## Mechanism

Hybe runs prefill on a GPU and transfers partial key and value activations to neural processors as they become available, reducing GPU storage requirements. Each decode processor has enough compute to exploit its memory bandwidth. A scheduler pipelines queued requests across idle devices. [Abstract](https://api.openalex.org/works/W4411486169)

## Reported evidence

Against an equal number of H100 GPUs, Hybe reports 2.1× speedup for Phi-3 at 100K tokens and 3.9× energy efficiency for Llama-3 at one million tokens. The design pairs H100 GPUs with 4 nm neural processors using matching high-bandwidth memory specifications. [Abstract](https://api.openalex.org/works/W4411486169)

## Limits

The abstract does not distinguish measured from modeled neural processor performance or specify transfer bandwidth.

## What to test

At what interconnect bandwidth does transferring partial activations begin to stall prefill and erase the throughput advantage?
