---
id: "5346ddf8bba3219a4ba1aa1d"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.iclr.cc/paper_files/paper/2026/hash/79cab89b43ac21c6941ad9735df95d30-Abstract-Conference.html"
coverage: "paper"
venue: "ICLR"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving"
version: "ICLR 2026 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2026/file/79cab89b43ac21c6941ad9735df95d30-Paper-Conference.pdf"
sha256: "695f84b8e026beb0c21cf01960c13706f135c99da2bce812323b4afd56b8704d"
pages: "41"
design_page: "5"
result_page: "8"
---

# Guided Speculative Inference for Efficient Test-Time Alignment of LLMs

[ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/hash/79cab89b43ac21c6941ad9735df95d30-Abstract-Conference.html) · [ICLR 2026 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2026/file/79cab89b43ac21c6941ad9735df95d30-Paper-Conference.pdf)

## Bottleneck

Reward-guided reasoning with soft best-of-n sampling requires the target model to generate multiple continuations at every step. Cheaper draft samples can favor substantially different reasoning steps, compromising fidelity to the reward-weighted target distribution.

## Mechanism

The draft model generates n candidate reasoning steps. The target computes their likelihoods in one forward pass, and a process reward model scores each continuation. Guided Speculative Inference adds the log target-to-draft likelihood ratio divided by the inverse temperature β to each reward. Softmax sampling at inverse temperature β therefore corrects for the draft distribution. If the selected adjusted reward falls below the threshold, the target generates n fresh candidates and samples among them using their original rewards. [PDF page 5](https://proceedings.iclr.cc/paper_files/paper/2026/file/79cab89b43ac21c6941ad9735df95d30-Paper-Conference.pdf#page=5)

## Reported evidence

Across five reasoning benchmarks with 16 candidates per step, Table 1 reports 1.21 ± 0.05 seconds per step for Qwen3 1.7B drafting for 14B, versus 1.82 ± 0.06 for soft best-of-16 with the target. Each model occupied its own A100. Guided inference averaged 27.5 versus 24.8 steps per problem. Table 3 reports corresponding accuracies of 66.9% and 69.4%. [PDF page 8](https://proceedings.iclr.cc/paper_files/paper/2026/file/79cab89b43ac21c6941ad9735df95d30-Paper-Conference.pdf#page=8)

## Limits

The distributional bound requires bounded likelihood ratios and covers selection before rejection. The threshold can discard correct steps when the target favors different wording.

## What to test

At matched final accuracy and GPU count, does guided inference reduce 95th-percentile time to a complete answer under concurrent requests?
