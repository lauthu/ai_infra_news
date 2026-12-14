---
id: "c34aebdc7a1e83a1776eb832"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://openreview.net/forum?id=Rz0kozh3LE"
coverage: "paper"
venue: "ICLR"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | KV Cache"
version: "ICLR 2025 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2025/file/f31bf160569618084ba9bdc2a8de29d0-Paper-Conference.pdf"
sha256: "7f03a1d1cffc484164cf51ffe432891f01a315c13a3898bc6f4d66bb05df0827"
pages: "19"
design_page: "4"
result_page: "8"
---

# Mixture of Attentions For Speculative Decoding

[ICLR 2025](https://openreview.net/forum?id=Rz0kozh3LE) · [ICLR 2025 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2025/file/f31bf160569618084ba9bdc2a8de29d0-Paper-Conference.pdf)

## Bottleneck

EAGLE’s drafter observes only final-layer target activations. Training supplies information that becomes unavailable between verification calls, allowing prediction errors to accumulate. In client-server deployment, better drafts must also compensate for the cost of transferring activations.

## Mechanism

Mixture of Attentions applies self-attention across target layers independently for each verified token, then averages the representations of cached keys and values. Causal self-attention incorporates earlier draft tokens into each query. Cross-attention reads the same verified context until the next target call. Training masks hide subsequent target activations for variable spans to simulate drafting, although token inputs still come from a fixed dataset. The drafter can predict an intermediate activation and reuse frozen target layers to finish the prediction. A disconnected client can continue generating locally without verification. [PDF page 4](https://proceedings.iclr.cc/paper_files/paper/2025/file/f31bf160569618084ba9bdc2a8de29d0-Paper-Conference.pdf#page=4)

## Reported evidence

Table 3 evaluates Llama3-8B-Instruct on HumanEval with emulated mobile network conditions. Under the 4G profile, the 1.3B drafter without extra target layers delivered 25.1 tokens per second versus 13.6 for the authors’ retrained EAGLE-2. Mean server calls fell from 36.4 to 24.1. The server had three times the client’s half-precision compute capacity. Device models are unspecified. [PDF page 8](https://proceedings.iclr.cc/paper_files/paper/2025/file/f31bf160569618084ba9bdc2a8de29d0-Paper-Conference.pdf#page=8)

## Limits

Reusing three target layers increased mean acceptance length from 4.30 to 4.99 tokens but reduced 4G throughput to 14.6 tokens per second.

## What to test

At what prompt length does transferring initial activations erase the latency advantage over the independent 1.7B drafter on a real mobile connection?
