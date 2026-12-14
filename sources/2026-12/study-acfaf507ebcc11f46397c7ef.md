---
id: "acfaf507ebcc11f46397c7ef"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://openreview.net/forum?id=L9eBxTCpQG"
coverage: "paper"
venue: "ICLR"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems"
version: "ICLR 2025 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2025/file/7a70ad3d9c704fb9b81b5c69eda722dc-Paper-Conference.pdf"
sha256: "53f1d8010bcf8592888a561b60739f2e8dec3db0f770f6d5b7e269ae500ac4f2"
pages: "21"
design_page: "7"
result_page: "21"
---

# SPAM: Spike-Aware Adam with Momentum Reset for Stable LLM Training

[ICLR 2025](https://openreview.net/forum?id=L9eBxTCpQG) · [ICLR 2025 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2025/file/7a70ad3d9c704fb9b81b5c69eda722dc-Paper-Conference.pdf)

## Bottleneck

During language model training, isolated gradient spikes can inflate Adam’s moving averages for many subsequent updates. The second moment is particularly sensitive because it accumulates squared gradients. Discarding spikes loses directional information, while maintaining both moments for every parameter consumes substantial memory.

## Mechanism

SPAM compares each squared gradient g² with θv, where v is its running second moment. When g² exceeds θv, it replaces the gradient with sign(g)√(θv), preserving its direction. Standard pretraining resets both moments every 500 steps and applies 150 steps of cosine learning rate warmup to stabilize subsequent updates. The sparse variant stores moments for a randomly selected subset of parameters. It resamples that subset at each reset and clears the history even for weights selected consecutively. [PDF page 7](https://proceedings.iclr.cc/paper_files/paper/2025/file/7a70ad3d9c704fb9b81b5c69eda722dc-Paper-Conference.pdf#page=7)

## Reported evidence

Table 15 averages 100 LLaMA-130M iterations on one H100. Full SPAM took 0.6683 seconds per iteration, SPAM at 25% density took 0.6658 seconds and Adam took 0.6397 seconds. Separately, Table 1 reports C4 perplexity of 23.36 for full SPAM versus 24.91 for Adam. Hardware for the perplexity comparison is unspecified. [PDF page 21](https://proceedings.iclr.cc/paper_files/paper/2025/file/7a70ad3d9c704fb9b81b5c69eda722dc-Paper-Conference.pdf#page=21)

## Limits

Algorithm 1 clears the second moment before clipping. Applied literally, the resulting zero threshold would suppress every nonzero gradient and prevent the moment from rebuilding. The initialization procedure needs clarification.

## What to test

Does SPAM reach a fixed C4 validation perplexity sooner than Adam on identical hardware when timing includes every reset and warmup?
