---
id: "597f7ff262dd4bba465d4e25"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3731569.3764838"
coverage: "paper"
venue: "SOSP"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training"
version: "Public repository copy"
evidence_url: "https://i2.cs.hku.hk/~cwu/papers/brwan-sosp25.pdf"
sha256: "6f664c3d3b6ffb93f0ab8a5385ed2ab3930d495639224af36921d1a2bacc816c"
pages: "18"
design_page: "10"
result_page: "13"
---

# Robust LLM Training Infrastructure at ByteDance

[SOSP 2025](https://doi.org/10.1145/3731569.3764838) · [Public repository copy](https://i2.cs.hku.hk/~cwu/papers/brwan-sosp25.pdf)

## Bottleneck

During months of distributed pretraining, a single stalled rank can block thousands of GPUs while logs reveal little about the cause. Evicting an entire parallel group saves diagnostic time but can discard checkpoint replicas needed for a fast restart.

## Mechanism

ByteRobust monitors hardware health and training progress. For hangs, it groups matching stack traces from training and helper processes, treats dominant groups as healthy and evicts the parallel group shared by outliers. Prevalidated standby machines replace the suspects. To survive group eviction, each rank backs up model and optimizer shards outside its tensor, pipeline and data parallel groups. Transfers overlap forward and backward computation. The optimizer waits for its local snapshot to finish before modifying state. Jobs with only one parallel group use neighboring machines for backups. [PDF page 10](https://i2.cs.hku.hk/~cwu/papers/brwan-sosp25.pdf#page=10)

## Reported evidence

In Table 8, checkpointing every iteration during 256B mixture-of-experts training on 16,384 NVIDIA L20 GPUs blocked training for 0.02 seconds with ByteRobust, 0.18 seconds with Gemini’s Memory save and 12.98 seconds with Megatron save. Separately, a three-month production job on 9,600 Hopper GPUs reached 97% productive training time without a matched production baseline. [PDF page 13](https://i2.cs.hku.hk/~cwu/papers/brwan-sosp25.pdf#page=13)

## Limits

Evicting an eight-machine pipeline typically removes six or seven healthy machines. Correlated failures can exhaust the standby pool sized under an independence assumption.

## What to test

With standby capacity included in a fixed GPU budget, does group eviction improve productive tokens per GPU-hour over targeted diagnosis during correlated failures?
