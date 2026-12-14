---
id: "366d37f3a8c45a9aebc13ec4"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.iclr.cc/paper_files/paper/2026/hash/a8808b75b299d64a23255bc8d30fb786-Abstract-Conference.html"
coverage: "paper"
venue: "ICLR"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving"
version: "ICLR 2026 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2026/file/a8808b75b299d64a23255bc8d30fb786-Paper-Conference.pdf"
sha256: "17e41316bb59545d3dd6a03dde74283ad2a912f1c0f15845aa826a1c49215653"
pages: "31"
design_page: "6"
result_page: "21"
---

# Scaling Up, Speeding Up: A Benchmark of Speculative Decoding for Efficient LLM Test-Time Scaling

[ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/hash/a8808b75b299d64a23255bc8d30fb786-Abstract-Conference.html) · [ICLR 2026 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2026/file/a8808b75b299d64a23255bc8d30fb786-Paper-Conference.pdf)

## Bottleneck

Generating multiple candidate answers or repeatedly revising an answer increases inference latency. Reasoning traces contain reusable token sequences, but sampling for diversity reduces exact repetition. A drafter can also accept many tokens per step while consuming enough computation to erase the latency savings.

## Mechanism

The benchmark compares nine speculative decoding methods under four-candidate best-of-N sampling and two-round reasoning. Its hybrid combines SAM, which indexes generated token history in a suffix automaton, with EAGLE-3, which uses trained prediction heads. SAM retrieves a continuation matching the current suffix. When the match is too short, EAGLE-3 supplies the draft. The target model verifies candidates in parallel using exact agreement for greedy decoding or speculative sampling to preserve the target distribution. The benchmark measures accepted tokens and wall-clock speedup separately. [PDF page 6](https://proceedings.iclr.cc/paper_files/paper/2026/file/a8808b75b299d64a23255bc8d30fb786-Paper-Conference.pdf#page=6)

## Reported evidence

Table 8 reports three-run results for Qwen3-8B across four reasoning datasets at batch size one. With greedy two-round decoding, the hybrid averaged 3.43× speedup over standard autoregressive decoding versus 2.88× for EAGLE-3. At temperature 0.6, these fell to 2.74× and 2.70× respectively. The server had a 16-core CPU. The GPU model is unspecified. [PDF page 21](https://proceedings.iclr.cc/paper_files/paper/2026/file/a8808b75b299d64a23255bc8d30fb786-Paper-Conference.pdf#page=21)

## Limits

The hybrid’s advantage nearly disappears under stochastic sampling. Preliminary batched experiments cover SAM and EAGLE-3 separately, leaving hybrid performance under concurrent execution unresolved.

## What to test

At temperature 0.6 and matched throughput, does the hybrid reduce 95th-percentile request latency versus EAGLE-3 under continuous batching?
