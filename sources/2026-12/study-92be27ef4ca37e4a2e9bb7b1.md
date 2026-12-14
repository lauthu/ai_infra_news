---
id: "92be27ef4ca37e4a2e9bb7b1"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.mlr.press/v267/timor25a.html"
coverage: "paper"
venue: "ICML"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving"
version: "ICML 2025 proceedings PDF"
evidence_url: "https://raw.githubusercontent.com/mlresearch/v267/main/assets/timor25a/timor25a.pdf"
sha256: "9dce1f877270206c8551b970818ba9b0b17de36d24223b914294206e83f5b70e"
pages: "23"
design_page: "4"
result_page: "8"
---

# Accelerating LLM Inference with Lossless Speculative Decoding Algorithms for Heterogeneous Vocabularies

[ICML 2025](https://proceedings.mlr.press/v267/timor25a.html) · [ICML 2025 proceedings PDF](https://raw.githubusercontent.com/mlresearch/v267/main/assets/timor25a/timor25a.pdf)

## Bottleneck

Standard speculative decoding requires a shared vocabulary. This excludes potentially faster pretrained drafters when the target lacks a sufficiently small compatible model, leaving costly drafter training as an alternative.

## Mechanism

String-level exact matching decodes draft tokens into text and retokenizes them for the target. When normalization changes token boundaries, it finds the longest overlap with accepted target tokens and retains only the new suffix. One target pass scores all candidate prefixes. The algorithm emits the matching prefix and the target’s next token, preserving the correct conditioning history. Token-level intersection instead renormalizes draft probabilities over shared tokens before standard rejection sampling. A third method sums the probabilities of draft sequences yielding the same first target token and uses that sum for rejection sampling. [PDF page 4](https://raw.githubusercontent.com/mlresearch/v267/main/assets/timor25a/timor25a.pdf#page=4)

## Reported evidence

Table 1 reports 59.7 tokens per second for string-level exact matching with CodeLlama-13b-Instruct-hf and tiny starcoder py versus 21.4 for autoregressive decoding on HumanEval using one A6000 at temperature zero, a 2.79× gain. Time to first token increased from 70.7 to 109.7 milliseconds. Results average 30 prompts. [PDF page 8](https://raw.githubusercontent.com/mlresearch/v267/main/assets/timor25a/timor25a.pdf#page=8)

## Limits

Limited vocabulary overlap can suppress token-level acceptance. String-level rejection sampling faces exponential growth in possible token decompositions and lacks an end-to-end speed benchmark.

## What to test

At production concurrency, does exact matching still reduce request completion time for short code generations after accounting for its higher first-token latency?
