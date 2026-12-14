---
id: "904d9f2ab363c64c579f9dec"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3767295.3769315"
coverage: "paper"
venue: "EuroSys"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving"
version: "Public manuscript from an author or institutional website"
evidence_url: "https://www.pdl.cmu.edu/PDL-FTP/BigLearning/AdaServe_EuroSys_26.pdf"
sha256: "244970598a4fe9d0ece32be534129fd6be16a566016bff305151bba16c2cb012"
pages: "20"
design_page: "8"
result_page: "10"
---

# AdaServe: Accelerating Multi-SLO LLM Serving with SLO-Customized Speculative Decoding

[EuroSys 2026](https://doi.org/10.1145/3767295.3769315) · [Public manuscript from an author or institutional website](https://www.pdl.cmu.edu/PDL-FTP/BigLearning/AdaServe_EuroSys_26.pdf)

## Bottleneck

Continuous batching advances each decoding request by one token per iteration. Shrinking batches to meet a coding assistant’s latency target reduces throughput and increases congestion for chat and summarization requests sharing the server.

## Mechanism

AdaServe profiles the GPU to set a shared verification budget. It uses elapsed decoding time, iteration latency and tokens already produced to calculate how many additional tokens each request needs to meet its average latency target. A draft model builds candidate trees in parallel, reducing search depth and width as load rises. Multiplying conditional probabilities along each path estimates its acceptance probability. These probabilities decrease with depth, so selecting the highest scores preserves prefixes. AdaServe prioritizes requests with larger deficits and caps each allocation to prevent unlikely candidates from consuming the budget. It fills remaining slots by ranking candidates globally, then verifies the selected trees together. [PDF page 8](https://www.pdl.cmu.edu/PDL-FTP/BigLearning/AdaServe_EuroSys_26.pdf#page=8)

## Reported evidence

In Section 6.2, at 4.8 requests/s on four 80 GB A100s serving Llama-3.1-70B-Instruct, the best baseline missed 4.3 times as many latency targets as AdaServe. The workload comprised 60% coding, 20% chat and 20% summarization. The authors rank vLLM-Spec highest among baselines but omit the winning draft length. [PDF page 10](https://www.pdl.cmu.edu/PDL-FTP/BigLearning/AdaServe_EuroSys_26.pdf#page=10)

## Limits

Estimated acceptance can overstate actual progress. The evaluation also excludes time to first token.

## What to test

During bursts of long summarization prompts, does AdaServe still improve coding goodput over vLLM-Spec when requests must also meet a first-token deadline?
