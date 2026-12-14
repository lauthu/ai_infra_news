---
id: "11bbc9359c6d49df2d30d7b6"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.iclr.cc/paper_files/paper/2026/hash/34345e243156da67605d4b63d71c8d98-Abstract-Conference.html"
coverage: "paper"
venue: "ICLR"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving"
version: "ICLR 2026 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2026/file/34345e243156da67605d4b63d71c8d98-Paper-Conference.pdf"
sha256: "b6c2d6ac9b26819adbbba3b6d191f4947c224b6a9db898d0ca58b86c4e01d930"
pages: "22"
design_page: "5"
result_page: "8"
---

# Learning To Draft: Adaptive Speculative Decoding with Reinforcement Learning

[ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/hash/34345e243156da67605d4b63d71c8d98-Abstract-Conference.html) · [ICLR 2026 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2026/file/34345e243156da67605d4b63d71c8d98-Paper-Conference.pdf)

## Bottleneck

Tree-based speculative decoding can accept more tokens per cycle yet generate text more slowly. Deeper trees require additional sequential draft passes, while verifying more candidates increases target-model latency in steps. Fixed budgets cannot exploit predictable continuations or curtail expensive speculation when confidence falls.

## Mechanism

Learning to Draft replaces Eagle3’s fixed budgets with two learned policies. After each draft pass, the depth policy uses the newest candidate probabilities, tree depth and context length to decide whether to continue. Once drafting stops, the size policy examines the whole tree and selects how many highest-probability candidates to verify. A tree attention mask preserves branch dependencies during parallel verification. At the first mismatch, the target supplies a replacement token that becomes the next tree’s root. Training alternates between policies, freezing one while rewarding the other for accepted tokens per second across both stages. [PDF page 5](https://proceedings.iclr.cc/paper_files/paper/2026/file/34345e243156da67605d4b63d71c8d98-Paper-Conference.pdf#page=5)

## Reported evidence

Table 1 reports greedy Qwen3-32B decoding on GSM8K using a single NVIDIA A100. Learning to Draft achieved 3.02× the speed of standard autoregressive decoding versus 2.26× for grid-tuned Eagle3, despite accepting 3.90 versus 4.10 tokens per cycle. The inference batch size is unspecified. [PDF page 8](https://proceedings.iclr.cc/paper_files/paper/2026/file/34345e243156da67605d4b63d71c8d98-Paper-Conference.pdf#page=8)

## Limits

The advantage reverses on some sampled workloads. At temperature 1, Table 5 reports 3.35× speedup for Llama-3.1-8B-Instruct on GSM8K versus 3.43× for default Eagle3.

## What to test

Does the learned policy outperform retuned Eagle3 in aggregate tokens per second under continuous batching with mixed context lengths?
