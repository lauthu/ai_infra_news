---
id: "14e7c3925cb0bad0ac511c28"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.iclr.cc/paper_files/paper/2026/hash/c89876c031d1686a5777a87b5624e14c-Abstract-Conference.html"
coverage: "paper"
venue: "ICLR"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Adjacent Research"
version: "ICLR 2026 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2026/file/c89876c031d1686a5777a87b5624e14c-Paper-Conference.pdf"
sha256: "03177b25708f228b269ca50d733c5e8131ad8245e7ebdcda7b36988d69b723ae"
pages: "41"
design_page: "5"
result_page: "9"
---

# Revisiting the Scaling Properties of Downstream Metrics in Large Language Model Training

[ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/hash/c89876c031d1686a5777a87b5624e14c-Abstract-Conference.html) · [ICLR 2026 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2026/file/c89876c031d1686a5777a87b5624e14c-Paper-Conference.pdf)

## Bottleneck

Planning expensive language model training runs requires predicting downstream accuracy from smaller experiments. Two-stage forecasts can compound errors when translating compute into a proxy loss and then converting that loss into task accuracy, even when both relationships fit the observed data well.

## Mechanism

At 20 training tokens per parameter, the authors fit two positive coefficients per benchmark so that negative log accuracy decreases as a power of training compute. This allows accuracy to follow an S-shaped curve. For multiple-choice tasks, they estimate chance performance using ten small models and rescale accuracy relative to that floor. They generally exclude observations less than five percentage points above chance to reduce noise. An extension models parameter count and training tokens with separate power terms. Another lets the benefit of repeated code generation attempts depend on training compute. [PDF page 5](https://proceedings.iclr.cc/paper_files/paper/2026/file/c89876c031d1686a5777a87b5624e14c-Paper-Conference.pdf#page=5)

## Reported evidence

For decoder-only Transformers trained on web, code and math data, Table 5 reports mean absolute prediction errors of 1.5 percentage points for PowerLaw, 4.4 for TwoStage-Linear and 4.7 for TwoStage-Logistic on runs above the fitting cutoff of 6 × 10²¹ FLOPs. Training hardware is unspecified. [PDF page 9](https://proceedings.iclr.cc/paper_files/paper/2026/file/c89876c031d1686a5777a87b5624e14c-Paper-Conference.pdf#page=9)

## Limits

Models trained exclusively on C4 remained near chance on math and coding tasks. Reliable extrapolation depends on the training mixture and enough smaller runs showing measurable progress.

## What to test

On a new training mixture, can the direct law predict held-out GSM8K accuracy more accurately than the two-stage logistic method at six times the largest fitting budget?
