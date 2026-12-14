---
id: "b97fcfa2317cb691da3e0530"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://openreview.net/forum?id=EKJhH5D5wA"
coverage: "paper"
venue: "ICLR"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | KV Cache"
version: "ICLR 2025 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2025/file/d74d002a9154b4cc433a234feb27c5f4-Paper-Conference.pdf"
sha256: "3d48d703407274b886b5fec376eeb1598bbe342483f1e0c19b029b6ae5187322"
pages: "24"
design_page: "6"
result_page: "8"
---

# SWIFT: On-the-Fly Self-Speculative Decoding for LLM Inference Acceleration

[ICLR 2025](https://openreview.net/forum?id=EKJhH5D5wA) · [ICLR 2025 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2025/file/d74d002a9154b4cc433a234feb27c5f4-Paper-Conference.pdf)

## Bottleneck

Autoregressive decoding repeatedly reads model parameters to produce individual tokens. Skipping layers makes speculative drafting cheaper, but a fixed selection can lose accuracy when tasks change. Searching for better layers during inference must save enough decoding time to cover its own cost.

## Mechanism

SWIFT begins with uniform layer skipping and accumulates 32 generated tokens. It proposes random layer configurations, using Bayesian optimization every 25th search step. Each candidate reuses the target model’s cached keys and values to predict those context tokens in parallel. The configuration with the highest exact match rate becomes the draft model when optimization stops. Low confidence terminates drafting early and increases the number of alternatives considered for verification. The full model checks candidates in parallel under a causal attention mask, with speculative sampling preserving its output distribution. [PDF page 6](https://proceedings.iclr.cc/paper_files/paper/2025/file/d74d002a9154b4cc433a234feb27c5f4-Paper-Conference.pdf#page=6)

## Reported evidence

Table 2 reports greedy LLaMA-2-70B decoding at batch size one on a server with four NVIDIA RTX A6000 GPUs. Across CNN/Daily Mail, GSM8K and TinyStories, SWIFT averaged 6.41 tokens/s versus 5.45 for Lookahead and 4.32 for vanilla autoregressive decoding. The measured speedup over vanilla decoding was 1.48×. [PDF page 8](https://proceedings.iclr.cc/paper_files/paper/2025/file/d74d002a9154b4cc433a234feb27c5f4-Paper-Conference.pdf#page=8)

## Limits

The domain shift experiment groups 500 requests per task. Rapidly interleaved workloads may provide fewer opportunities to reuse a suitable layer configuration. Batched serving performance remains unmeasured.

## What to test

With interleaved tasks and production batch sizes, does SWIFT reduce 95th-percentile request latency relative to Lookahead when layer search time is included?
