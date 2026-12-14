---
id: "4535ec79ceedd8abd6bcbb61"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.mlsys.org/paper_files/paper/2026/hash/414fd191b3246a19a55741b938380136-Abstract-Conference.html"
coverage: "paper"
venue: "MLSys"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving"
version: "MLSys 2026 proceedings PDF"
evidence_url: "https://proceedings.mlsys.org/paper_files/paper/2026/file/414fd191b3246a19a55741b938380136-Paper-Conference.pdf"
sha256: "c98885564d422a097dcc5b7f2c414a1209f3677d04f1ac072beb47f37d7534b2"
pages: "14"
design_page: "5"
result_page: "9"
---

# PRISM: Parametrically Refactor Inference for Speculative Decoding Draft Models

[MLSys 2026](https://proceedings.mlsys.org/paper_files/paper/2026/hash/414fd191b3246a19a55741b938380136-Abstract-Conference.html) · [MLSys 2026 proceedings PDF](https://proceedings.mlsys.org/paper_files/paper/2026/file/414fd191b3246a19a55741b938380136-Paper-Conference.pdf)

## Bottleneck

Speculative decoding saves target-model passes when several proposed tokens are accepted. Later proposals become harder to predict, but stacking additional transformer layers makes every draft step more expensive and can erase the throughput benefit.

## Mechanism

PRISM assigns each draft position to one processing module containing a fusion layer and a transformer block. In the main configuration, the first module combines accepted token embeddings with target-model hidden states during draft prefill and predicts the first candidate. A second module handles all remaining positions, combining the preceding candidate’s embedding with the previous draft hidden state and reusing the shared attention cache. This preserves the dependency between predictions while activating only one module per step. Training starts with one module, copies its transformer weights and then switches modules across successive training passes. [PDF page 5](https://proceedings.mlsys.org/paper_files/paper/2026/file/414fd191b3246a19a55741b938380136-Paper-Conference.pdf#page=5)

## Reported evidence

Table 5 reports greedy GSM8K decoding with LLaMA-3-8B in SGLang at batch size one on an 80 GB NVIDIA H800. PRISM generated 369.40 tokens per second versus 326.78 for HASS and 271.18 for standard speculative decoding with LLaMA-3.1-1B. Standard speculation accepted 5.75 tokens per verification against PRISM’s 5.51. [PDF page 9](https://proceedings.mlsys.org/paper_files/paper/2026/file/414fd191b3246a19a55741b938380136-Paper-Conference.pdf#page=9)

## Limits

At temperature one on the same workload, standard speculation reached 250.34 tokens per second against PRISM’s 241.16. The throughput advantage depends on sampling conditions.

## What to test

At what concurrency does PRISM lose its throughput advantage over HASS when both use the same verification tree and sampling temperature?
