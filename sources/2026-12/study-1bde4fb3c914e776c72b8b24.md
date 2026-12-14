---
id: "1bde4fb3c914e776c72b8b24"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/3c2fe1417eed1c6ff9acf169617981ea-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/3c2fe1417eed1c6ff9acf169617981ea-Paper-Conference.pdf"
sha256: "9b5e0bca4f8209961c54236cd9fe0b6c37b5e4c48248de5a9ef0f41c16030423"
pages: "30"
design_page: "4"
result_page: "7"
---

# OmniDraft: A cross-vocabulary, online adaptive drafter for on-device speculative decoding

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/3c2fe1417eed1c6ff9acf169617981ea-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/3c2fe1417eed1c6ff9acf169617981ea-Paper-Conference.pdf)

## Bottleneck

Speculative decoding compares probabilities for corresponding tokens, but different tokenizers can encode identical text with different boundaries. A target that prefers a merged token may reject a correct first fragment, wasting draft computation and reducing the benefit of sharing one drafter across model families.

## Mechanism

OmniDraft retokenizes verified target outputs and caches sequences of draft tokens corresponding to individual target tokens. It merges subsequent cache matches before verification and multiplies their conditional draft probabilities. For rejection correction, it subtracts the merged probability from the first fragment's probability. Online distillation minimizes reverse KL divergence for directly mapped tokens and maximizes the likelihood of draft fragments in accepted merges. A separate predictor stops drafting when cumulative rejection risk exceeds a threshold, evaluated only with shared vocabularies. [PDF page 4](https://papers.nips.cc/paper_files/paper/2025/file/3c2fe1417eed1c6ff9acf169617981ea-Paper-Conference.pdf#page=4)

## Reported evidence

On GSM8K with Llama-68M drafting for Llama3-8B on an NVIDIA A100 at temperature 0.01, Table 1 reports 42% acceptance and 1.70× ordinary decoding throughput after hybrid distillation. Direct-mapping speculative decoding achieved 10% and 0.94× respectively. Training on direct matches alone achieved 32% and 1.58×. [PDF page 7](https://papers.nips.cc/paper_files/paper/2025/file/3c2fe1417eed1c6ff9acf169617981ea-Paper-Conference.pdf#page=7)

## Limits

Correction accounts only for sampled n-gram matches, leaving the residual distribution approximate. Exact preservation of target sampling remains unproven. The experiments provide no handset latency measurements.

## What to test

On a mobile device at temperature 1, can OmniDraft improve throughput including online updates while reproducing target-only token frequencies for ambiguous merges?
