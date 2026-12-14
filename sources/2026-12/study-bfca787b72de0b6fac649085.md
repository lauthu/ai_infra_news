---
id: "bfca787b72de0b6fac649085"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.mlr.press/v267/nguyen25c.html"
coverage: "paper"
venue: "ICML"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Adjacent Research"
version: "ICML 2025 proceedings PDF"
evidence_url: "https://raw.githubusercontent.com/mlresearch/v267/main/assets/nguyen25c/nguyen25c.pdf"
sha256: "143d26276a8e5d3a8d8898253e86922434dce6afe6f805e0c6728956d189e545"
pages: "18"
design_page: "5"
result_page: "9"
---

# Synthetic Text Generation for Training Large Language Models via Gradient Matching

[ICML 2025](https://proceedings.mlr.press/v267/nguyen25c.html) · [ICML 2025 proceedings PDF](https://raw.githubusercontent.com/mlresearch/v267/main/assets/nguyen25c/nguyen25c.pdf)

## Bottleneck

Distilling classification data into readable text requires preserving useful fine-tuning gradients while choosing discrete vocabulary tokens. Matching gradients across billions of parameters is expensive, and independently rounding optimized embeddings can produce incoherent text.

## Mechanism

GRADMM matches the direction of the average real-data gradient at the pretrained model’s last layer. Its private variant clips individual gradients and adds Gaussian noise to their average. It alternates between optimizing continuous synthetic embeddings and projecting them onto vocabulary tokens, updating a multiplier to penalize disagreement. At each position, projection selects the nearest embedding among the 200 most probable tokens given the preceding text. Filtering removes mislabeled examples and trims high matching losses in poorly matched categories. [PDF page 5](https://raw.githubusercontent.com/mlresearch/v267/main/assets/nguyen25c/nguyen25c.pdf#page=5)

## Reported evidence

On one H100 GPU, generating synthetic SST-2 data with Phi took 2 hours using last-layer matching versus 4.6 hours for full-gradient GRADMM. Table 4 reports 90.0% test accuracy from 68 retained examples versus 89.6% from 89 examples, respectively. The timing covers generation alone. The ablation does not specify its privacy budget. [PDF page 9](https://raw.githubusercontent.com/mlresearch/v267/main/assets/nguyen25c/nguyen25c.pdf#page=9)

## Limits

The theoretical gradient error bound weakens as parameters move away from initialization. Last-layer cosine matching alone does not establish the required bound on full-gradient differences.

## What to test

With equal sample counts and privacy budgets, does last-layer matching retain its accuracy advantage when checkpoints are selected on validation data?
