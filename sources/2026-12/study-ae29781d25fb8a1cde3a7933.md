---
id: "ae29781d25fb8a1cde3a7933"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.iclr.cc/paper_files/paper/2026/hash/b6e67ae290635d0874c4cb43ba2a2cfb-Abstract-Conference.html"
coverage: "paper"
venue: "ICLR"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving"
version: "ICLR 2026 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2026/file/b6e67ae290635d0874c4cb43ba2a2cfb-Paper-Conference.pdf"
sha256: "6795293becb580b74d96c5f71131d1aec7a3337cc2d3f2cbd6772145fc2acec7"
pages: "18"
design_page: "6"
result_page: "7"
---

# Bridging Draft Policy Misalignment: Group Tree Optimization for Speculative Decoding

[ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/hash/b6e67ae290635d0874c4cb43ba2a2cfb-Abstract-Conference.html) · [ICLR 2026 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2026/file/b6e67ae290635d0874c4cb43ba2a2cfb-Paper-Conference.pdf)

## Bottleneck

Speculative decoding trains a drafter to favor a single greedy sequence, yet inference ranks and verifies multiple branches. A competing branch can displace the greedy path during pruning, or the target can accept another surviving branch, wasting training effort and shortening accepted prefixes.

## Mechanism

Group Tree Optimization builds draft trees during training using the decoding policy. It sums cumulative target-token probability products along each branch to estimate accepted length, then combines branch scores with a smooth maximum. Because repeated drafts from one prefix are deterministic, training groups eight adjacent prefixes. It subtracts a frozen drafter’s reward at each matching prefix and standardizes the differences within each group. A clipped likelihood-ratio objective on the longest accepted sequence supplements token-level cross-entropy. The length divisor is floored at one for empty acceptances. [PDF page 6](https://proceedings.iclr.cc/paper_files/paper/2026/file/b6e67ae290635d0874c4cb43ba2a2cfb-Paper-Conference.pdf#page=6)

## Reported evidence

Table 1 reports that on HumanEval with LLaMA-3.1-Instruct-8B, one NVIDIA A100 80 GB, batch size one and temperature zero, GTO accepted 6.95 tokens per verification cycle versus 6.41 for EAGLE-3. Wall-clock speedup over vanilla autoregressive decoding rose from 3.68× to 4.17×, a 13.3% relative improvement. [PDF page 7](https://proceedings.iclr.cc/paper_files/paper/2026/file/b6e67ae290635d0874c4cb43ba2a2cfb-Paper-Conference.pdf#page=7)

## Limits

Appendix A qualifies the greedy-decoding guarantee. Improving weaker branches can raise the reward without extending the longest match. Fine-tuning the drafter for an 8B target also costs approximately 200 A100 GPU-hours.

## What to test

With identical verification budgets, does GTO retain its latency advantage over EAGLE-3 under concurrent, continuously batched requests?
