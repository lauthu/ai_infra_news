---
id: "0d739f1fbf63a17def7474e8"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.iclr.cc/paper_files/paper/2026/hash/478b06f60662d3cdc1d4f15d4587173a-Abstract-Conference.html"
coverage: "paper"
venue: "ICLR"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving"
version: "ICLR 2026 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2026/file/478b06f60662d3cdc1d4f15d4587173a-Paper-Conference.pdf"
sha256: "8708d91c04ae0cab9f9db0d900df0db6c9c432dbe15adcb3b7bb97f5071973ea"
pages: "19"
design_page: "7"
result_page: "8"
---

# Bottlenecked Transformers: Periodic KV Cache Consolidation for Generalised Reasoning

[ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/hash/478b06f60662d3cdc1d4f15d4587173a-Abstract-Conference.html) · [ICLR 2026 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2026/file/478b06f60662d3cdc1d4f15d4587173a-Paper-Conference.pdf)

## Bottleneck

An autoregressive transformer continually appends cache entries that can retain details of earlier reasoning steps long after those details cease to help prediction. Removing entries risks losing useful evidence, while additional reasoning tokens extend the sequence and its cache.

## Mechanism

The Bottlenecked Transformer invokes a Cache Processor whenever generation reaches a newline. Each layer selects the completed reasoning step and the 32 earlier positions receiving the most attention from that step. A small transformer processes the selected keys and values jointly without causal masking, projects its output back to the original dimensions and applies gated residual updates in place. Unselected entries remain unchanged. Small initial gates limit destabilizing edits. After supervised fine-tuning, the backbone stays frozen while the processor learns to predict the following reasoning step, with gradients truncated across step boundaries. [PDF page 7](https://proceedings.iclr.cc/paper_files/paper/2026/file/478b06f60662d3cdc1d4f15d4587173a-Paper-Conference.pdf#page=7)

## Reported evidence

Table 1 reports 44.6% greedy pass@1 on SVAMP for Llama 3.2 1B with the processor, compared with 38.0% for supervised fine-tuning alone and 41.6% with 16 pause tokens. The processor received an additional training epoch. Hardware is unspecified. [PDF page 8](https://proceedings.iclr.cc/paper_files/paper/2026/file/478b06f60662d3cdc1d4f15d4587173a-Paper-Conference.pdf#page=8)

## Limits

Appendix D.3 reports approximately 25% higher evaluation memory usage and 45% longer wall-clock time at batch size 16 for the 1B configuration. Measured cache edits provide only indirect evidence of information compression.

## What to test

At equal training cost and inference latency, do selective rewrites still improve accuracy on problems requiring exact recall of distant formulas?
