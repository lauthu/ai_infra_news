---
id: "fc949f566b9641abf734bcac"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.iclr.cc/paper_files/paper/2026/hash/113ae3a9762ca2168f860a8501d6ae25-Abstract-Conference.html"
coverage: "paper"
venue: "ICLR"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving"
version: "ICLR 2026 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2026/file/113ae3a9762ca2168f860a8501d6ae25-Paper-Conference.pdf"
sha256: "b99aaf31d8a73c045094bb966fe639cef8e0f29749b461dc7dea11b9bc3ab80d"
pages: "50"
design_page: "7"
result_page: "9"
---

# Universal Model Routing for Efficient LLM Inference

[ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/hash/113ae3a9762ca2168f860a8501d6ae25-Abstract-Conference.html) · [ICLR 2026 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2026/file/113ae3a9762ca2168f860a8501d6ae25-Paper-Conference.pdf)

## Bottleneck

Routers with one output per language model cannot score new candidates when the serving pool changes. Retraining on a small labeled sample risks overfitting, while collecting more answers from each new model increases deployment costs.

## Mechanism

UniRoute clusters training prompt embeddings with k-means and assigns labeled validation prompts to those clusters. It evaluates each new model once on the validation set and records its error rate per cluster. The basic router uses the nearest cluster. LearnedMap uses training models’ correctness labels to learn prompt-specific weights over clusters. The router selects the available model with the lowest weighted error plus a tunable cost penalty. The cluster coordinates remain fixed even when the entire pool changes, so adding models requires no gradient updates. [PDF page 7](https://proceedings.iclr.cc/paper_files/paper/2026/file/113ae3a9762ca2168f860a8501d6ae25-Paper-Conference.pdf#page=7)

## Reported evidence

Across 400 EmbedLLM trials with more than 30 unseen models, Figure 2 reports minimum relative costs of 33.1% for LearnedMap, 35.9% for Retrained MLP and 45.9% for K-NN at the accuracy of the best test model. Cost uses parameter count as a proxy and excludes routing overhead. Serving hardware is unspecified. [PDF page 9](https://proceedings.iclr.cc/paper_files/paper/2026/file/113ae3a9762ca2168f860a8501d6ae25-Paper-Conference.pdf#page=9)

## Limits

Cluster averages can conceal weaknesses on rare prompts. On RouterBench, LearnedMap required 99.6% relative cost versus 99.2% for Retrained MLP.

## What to test

After replacing the model pool and shifting the prompt mix, does LearnedMap still reduce total spending at matched accuracy when validation and routing costs are included?
