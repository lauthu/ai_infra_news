---
id: "b325ce2ab36cb1fb7c2eb0f3"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/4d4f7cf206bb00f9a38a5b6ae92cf79a-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Adjacent Research | LLM Serving"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/4d4f7cf206bb00f9a38a5b6ae92cf79a-Paper-Conference.pdf"
sha256: "fc29b6123a2dde38af44c2fcf7b2cf0c2c783aeeb2da49ce0b08d108ae75e2ef"
pages: "30"
design_page: "4"
result_page: "6"
---

# ConfTuner: Training Large Language Models to Express Their Confidence Verbally

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/4d4f7cf206bb00f9a38a5b6ae92cf79a-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/4d4f7cf206bb00f9a38a5b6ae92cf79a-Paper-Conference.pdf)

## Bottleneck

Overconfident answers can prevent a model cascade from sending mistakes for correction. Training confidence estimates from repeated responses is expensive, while assigning average accuracy to groups of questions obscures differences in difficulty.

## Mechanism

ConfTuner generates one answer per question and labels it correct or incorrect. After the answer and a fixed prefix, it applies softmax only to the logits of permitted confidence tokens. The tokenized Brier loss weights each confidence level’s squared error against the binary label by its generation probability. For a fixed question, expected loss favors the level nearest the conditional probability of correctness. If that probability falls exactly halfway between two levels, any mixture of them minimizes the risk. [PDF page 4](https://papers.nips.cc/paper_files/paper/2025/file/4d4f7cf206bb00f9a38a5b6ae92cf79a-Paper-Conference.pdf#page=4)

## Reported evidence

On HotpotQA with greedy decoding, Table 1 reports ten-bin expected calibration error of 0.0405 for ConfTuner versus 0.4803 for unmodified Llama-3.1-8B-Instruct. Table 6 reports training times of 4 minutes for ConfTuner and 26 minutes for LACIE on four A40 GPUs, using 2,000 and 100,000 generated responses respectively. The timing table omits the base model. [PDF page 6](https://papers.nips.cc/paper_files/paper/2025/file/4d4f7cf206bb00f9a38a5b6ae92cf79a-Paper-Conference.pdf#page=6)

## Limits

HotpotQA answer accuracy fell from 36.2% to 33.2% for Llama in Table 14. GPT-4o judged correctness on this dataset, making calibration sensitive to its grading errors.

## What to test

With initial answers held fixed, does ConfTuner select more genuine errors for correction than base Llama at the same GPT-4o revision budget?
