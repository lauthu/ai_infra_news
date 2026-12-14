---
id: "febae4726b4d86029fd7ea56"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://openreview.net/forum?id=T9u56s7mbk"
coverage: "paper"
venue: "ICLR"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving"
version: "ICLR 2025 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2025/file/575286a73f238b6516ce0467d67eadb2-Paper-Conference.pdf"
sha256: "98cdd6726c24bc0ee4da1fd72acb07442a73257d19f023b9121f4e3c78e77bad"
pages: "22"
design_page: "5"
result_page: "6"
---

# Learning Harmonized Representations for Speculative Sampling

[ICLR 2025](https://openreview.net/forum?id=T9u56s7mbk) · [ICLR 2025 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2025/file/575286a73f238b6516ce0467d67eadb2-Paper-Conference.pdf)

## Bottleneck

Feature-based speculative drafters train on target hidden states but must reuse their own predictions at unverified positions during decoding. Errors accumulate across draft steps. Full-vocabulary distillation also spends limited model capacity on tokens unlikely to influence acceptance.

## Mechanism

HASS adds a distillation loss over the target’s ten most probable tokens, retaining their original probability weights alongside the existing prediction and feature regression losses. The first of three training passes uses target features. Later passes derive queries from the preceding pass’s predictions. A modified causal mask retains older target features for keys and values while progressively substituting draft features at recent positions. Near the sequence start, substitution uses only the available history. Training tokens remain fixed, and decoding retains the original verification and acceptance rules. [PDF page 5](https://proceedings.iclr.cc/paper_files/paper/2025/file/575286a73f238b6516ce0467d67eadb2-Paper-Conference.pdf#page=5)

## Reported evidence

For LLaMA3-Instruct 70B on HumanEval at temperature zero and batch size one, Table 2 reports NVIDIA H800 wall-clock speedups over vanilla autoregressive decoding of 4.68× for HASS and 3.98× for EAGLE-2. Table 1 reports corresponding acceptance lengths of 5.78 and 5.02 tokens per verification cycle. [PDF page 6](https://proceedings.iclr.cc/paper_files/paper/2025/file/575286a73f238b6516ce0467d67eadb2-Paper-Conference.pdf#page=6)

## Limits

Three-step training took 66.34% longer than EAGLE-2 on average across four targets. First-step acceptance declined on MT-bench for the 13B and 70B models despite later improvements. Larger inference batches were untested.

## What to test

Under continuous batching with identical draft tree budgets, does HASS still reduce time per generated token relative to EAGLE-2?
