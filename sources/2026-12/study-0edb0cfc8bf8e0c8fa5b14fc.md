---
id: "0edb0cfc8bf8e0c8fa5b14fc"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.iclr.cc/paper_files/paper/2026/hash/acb94e709f02895fd98b5867f0b184f3-Abstract-Conference.html"
coverage: "paper"
venue: "ICLR"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving"
version: "ICLR 2026 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2026/file/acb94e709f02895fd98b5867f0b184f3-Paper-Conference.pdf"
sha256: "4989f424950863c36297e3c7946c718dfee4713cca14f995f3e7fa59419d7dff"
pages: "17"
design_page: "4"
result_page: "7"
---

# Training-Free Loosely Speculative Decoding: Accepting Semantically Correct Drafts Beyond Exact Match

[ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/hash/acb94e709f02895fd98b5867f0b184f3-Abstract-Conference.html) · [ICLR 2026 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2026/file/acb94e709f02895fd98b5867f0b184f3-Paper-Conference.pdf)

## Bottleneck

Exact-match speculative decoding discards the remaining draft after a disagreement, even when alternative wording preserves meaning. Accepting longer drafts could reduce expensive target-model calls, but sequential draft generation can then dominate inference latency.

## Mechanism

FLy verifies a draft in one target forward pass and computes normalized entropy from the available logits at each disagreement. Below the default threshold of 0.3, it rejects the mismatched token and remaining draft. Otherwise, it retains the mismatch only if the following six draft tokens all agree with the target conditioned on that draft. Further disagreement suggests that the target is correcting an error. FLy also rejects mismatches too close to the draft boundary for a complete window. Prompt Lookup Decoding separately accelerates the drafter through n-gram retrieval. [PDF page 4](https://proceedings.iclr.cc/paper_files/paper/2026/file/acb94e709f02895fd98b5867f0b184f3-Paper-Conference.pdf#page=4)

## Reported evidence

On HumanEval at temperature zero, with Llama-3.1-8B-Instruct drafting for Llama-3.1-70B-Instruct on one AMD Instinct MI355X, Table 3 reports 2.86× speedup and 12.61 accepted tokens per round for FLy versus 1.64× and 9.89 for Speculative Sampling. Table 4 shows that disabling the window increased speedup to 3.42× but reduced target accuracy recovery from 100% to 93.7%. [PDF page 7](https://proceedings.iclr.cc/paper_files/paper/2026/file/acb94e709f02895fd98b5867f0b184f3-Paper-Conference.pdf#page=7)

## Limits

Subsequent token agreement cannot establish semantic equivalence. Applications requiring verbatim reproduction remain vulnerable to accepted substitutions.

## What to test

At production batch sizes, does FLy reduce tail latency against Speculative Sampling without increasing exact-copy failures on long identifiers?
