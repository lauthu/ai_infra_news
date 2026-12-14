---
id: "e27a3337c88cccda4d43e1d3"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/32dff2e27b0da1fb5f4209216a948544-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Adjacent Research"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/32dff2e27b0da1fb5f4209216a948544-Paper-Conference.pdf"
sha256: "7d6e8387c9f0980552eb577febb1b8beea8f1bbf50fa4ed2068818091fa6cd4e"
pages: "37"
design_page: "5"
result_page: "7"
---

# Wider or Deeper? Scaling LLM Inference-Time Compute with Adaptive Branching Tree Search

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/32dff2e27b0da1fb5f4209216a948544-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/32dff2e27b0da1fb5f4209216a948544-Paper-Conference.pdf)

## Bottleneck

Coding and machine learning tasks offer feedback that can guide solution refinement. Independent sampling ignores that feedback, while fixed branching limits the diversity of candidates explored within a finite generation budget.

## Mechanism

Adaptive branching Monte Carlo tree search retains a generation option at every node, including previously expanded nodes. The mixed model variant, AB-MCTS-M, treats each child subtree as a separate group. Thompson sampling draws a predicted score for each group and for a fresh child. The fresh child has no observations, so its prediction draws on parameters learned from existing groups. Selecting an existing child continues the search downward. Selecting generation produces a fresh answer at the root or revises the current answer using feedback elsewhere. The evaluator’s score updates the new node and its ancestors. [PDF page 5](https://papers.nips.cc/paper_files/paper/2025/file/32dff2e27b0da1fb5f4209216a948544-Paper-Conference.pdf#page=5)

## Reported evidence

In Table 2, with up to 128 GPT-4o calls on Spooky Author Identification, AB-MCTS-M achieved test log loss of 0.38 versus 0.45 for standard Monte Carlo tree search and 0.47 for repeated sampling. Each candidate ran on one H100 with a one-hour limit. Model inference hardware was unspecified. [PDF page 7](https://papers.nips.cc/paper_files/paper/2025/file/32dff2e27b0da1fb5f4209216a948544-Paper-Conference.pdf#page=7)

## Limits

Each MLE-Bench experiment ran once. Matching call counts overlooks feedback costs and the parallelism available to independent sampling.

## What to test

Does AB-MCTS-M retain its test log loss advantage over parallel repeated sampling under equal deadlines and GPU allocations?
