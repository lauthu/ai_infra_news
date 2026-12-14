---
id: "0c6dcce1b4a177d9516e5ab7"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3695053.3730996"
coverage: "paper"
venue: "ISCA"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | GPU Kernel"
version: "arXiv:2504.08850v1 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2504.08850v1"
sha256: "8b4882cf5415173422d906e1c21b82971a8b14b78d3f0e893fb53e1230eb7afc"
pages: "13"
design_page: "6"
result_page: "10"
---

# SpecEE: Accelerating Large Language Model Inference with Speculative Early Exiting

[ISCA 2025](https://doi.org/10.1145/3695053.3730996) · [arXiv:2504.08850v1 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2504.08850v1)

## Bottleneck

Scoring the full vocabulary after every decoder layer can consume much of the time saved by exiting early. Many layers rarely trigger an exit, and speculative decoding adds separate prediction decisions throughout the draft token tree.

## Mechanism

SpecEE combines layers with frequent exits in offline profiling with layers near recent tokens’ exit depths. At selected layers, a two-layer network evaluates four draft candidates using their logits, locally normalized probabilities and probability changes across layers. When its score exceeds 0.5, SpecEE computes full-vocabulary logits at that layer. If the leading token falls outside the shortlist, execution continues. In speculative decoding, each tree path becomes one prediction unit whose exit must wait for the deepest layer required by any token on that path. [PDF page 6](https://arxiv.org/pdf/2504.08850v1#page=6)

## Reported evidence

Figure 15 reports average speculative decoding speedups over EAGLE alone of 1.05× for Llama2-7B and 1.06× for Llama2-13B on an NVIDIA A100 80 GB. Separately, Table 4 reports 44.64% MMLU accuracy over 23.16 layers on average for Llama2-7B with SpecEE, versus 45.30% over 32 layers for the dense model. [PDF page 10](https://arxiv.org/pdf/2504.08850v1#page=10)

## Limits

Full-vocabulary verification at an intermediate layer cannot guarantee agreement with the final layer. The speculative decoding comparison leaves batch size unspecified.

## What to test

Does SpecEE still accelerate EAGLE on unseen code prompts when both systems must match the same test pass rate?
