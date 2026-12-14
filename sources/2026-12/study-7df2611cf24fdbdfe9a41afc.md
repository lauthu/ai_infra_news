---
id: "7df2611cf24fdbdfe9a41afc"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3718958.3750509"
coverage: "abstract"
venue: "SIGCOMM"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W4413756979"
sha256: "6a282e1c54e86ad1c09734136c18785be9f6d1bb5d7082313aac532ede818235"
pages: "1"
design_page: "1"
result_page: "1"
---

# SCX: Stateless KV-Cache Encoding for Cloud-Scale Confidential Transformer Serving

[SIGCOMM 2025](https://doi.org/10.1145/3718958.3750509) · [OpenAlex abstract](https://api.openalex.org/works/W4413756979)

## Bottleneck

Confidential Transformer serving must protect user inputs while limiting the latency and hardware requirements associated with existing privacy mechanisms.

## Mechanism

SCX encodes intermediate keys and values using user-controlled keys. The authors claim that this prevents the cloud from independently recovering the input or completing the next token prediction while preserving inference quality. [Abstract](https://api.openalex.org/works/W4413756979)

## Reported evidence

SCX reports 36 ms of latency for LLaMA-7B and improvements of orders of magnitude over cryptographic and memory isolation approaches. Combining SCX with cache management reportedly improves cache communication efficiency by 85%. [Abstract](https://api.openalex.org/works/W4413756979)

## Limits

The abstract specifies neither the timed operation nor the communication efficiency metric. Hardware, named baselines, prompt lengths and the confidentiality threat model are missing.

## What to test

Under independently verified equivalent confidentiality requirements, does SCX reduce end-to-end latency compared with memory isolation on the intended hardware and workload?
