---
id: "26e336b9be8ec258a4e93e8f"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.iclr.cc/paper_files/paper/2026/hash/cfeb1fa78c5fb06be27c0980aa8ee581-Abstract-Conference.html"
coverage: "paper"
venue: "ICLR"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Adjacent Research"
version: "ICLR 2026 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2026/file/cfeb1fa78c5fb06be27c0980aa8ee581-Paper-Conference.pdf"
sha256: "110452c65775924d52f394ac65cc010ffc04937ee5525c726b2fe40824bfe075"
pages: "30"
design_page: "6"
result_page: "8"
---

# Post-training Large Language Models for Diverse High-Quality Responses

[ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/hash/cfeb1fa78c5fb06be27c0980aa8ee581-Abstract-Conference.html) · [ICLR 2026 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2026/file/cfeb1fa78c5fb06be27c0980aa8ee581-Paper-Conference.pdf)

## Bottleneck

Reward-based post-training can concentrate a language model on a few canonical answers, limiting the value of sampling multiple solutions. Encouraging lexical variation can leave the underlying reasoning unchanged, while optimizing average pairwise distance can produce a few widely separated clusters of repetitive answers.

## Mechanism

Diversity Quality Optimization samples several responses per prompt, normalizes their semantic embeddings and constructs a Gram matrix from their dot products. Its determinant rewards groups whose embeddings span independent directions. Adding the identity matrix keeps the logarithm finite even when responses coincide. For each response, the algorithm subtracts the regularized log determinant computed without that response. This leave-one-out baseline reduces gradient variance without introducing bias. The resulting marginal diversity bonus is weighted and added to the individual reward for the policy update. [PDF page 6](https://proceedings.iclr.cc/paper_files/paper/2026/file/cfeb1fa78c5fb06be27c0980aa8ee581-Paper-Conference.pdf#page=6)

## Reported evidence

For Qwen2.5-Math-1.5B on GSM8K at temperature 1.0, Table 1 reports that DQO raised the fraction of distinct four-grams across ten responses from GRPO’s 0.32 to 0.42. Best-of-ten reward rose from 87.9 to 91.2 points, while single-response reward slipped from 76.8 to 76.3. Hardware is unspecified. [PDF page 8](https://proceedings.iclr.cc/paper_files/paper/2026/file/cfeb1fa78c5fb06be27c0980aa8ee581-Paper-Conference.pdf#page=8)

## Limits

With outcome rewards alone, the model appended irrelevant material to correct solutions. Weighting diversity by prompt similarity still allowed superficially related digressions.

## What to test

At equal training and sampling budgets, do blinded graders find more distinct, correct solution strategies per ten responses than with GRPO?
