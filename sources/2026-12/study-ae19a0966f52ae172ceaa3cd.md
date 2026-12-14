---
id: "ae19a0966f52ae172ceaa3cd"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.mlr.press/v267/zhou25b.html"
coverage: "paper"
venue: "ICML"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving"
version: "ICML 2025 proceedings PDF"
evidence_url: "https://raw.githubusercontent.com/mlresearch/v267/main/assets/zhou25b/zhou25b.pdf"
sha256: "76c847c5898ae36d12c5ef8413472974b08f8119ad64af6f3b922dcf51bab24d"
pages: "18"
design_page: "6"
result_page: "8"
---

# Oracle-MoE: Locality-preserving Routing in the Oracle Space for Memory-constrained Large Language Model Inference

[ICML 2025](https://proceedings.mlr.press/v267/zhou25b.html) · [ICML 2025 proceedings PDF](https://raw.githubusercontent.com/mlresearch/v267/main/assets/zhou25b/zhou25b.pdf)

## Bottleneck

On memory-constrained edge devices, routing by token identity can force expert weight transfers between consecutive tokens even within one topic. Reducing these transfers must preserve expert specialization and task quality.

## Mechanism

After a short training warm-up, Oracle-MoE groups tokens using causal attention. A token joins the group of the most recent earlier token above the attention threshold only if its attention to every group member exceeds that threshold. Otherwise it remains a singleton. The router averages group embeddings to suppress token-specific variation, reduces their dimensionality and fits one k-means center per expert. Training continues with this router. During decoding, it updates the group mean and selects the nearest center’s expert. Consecutive tokens can therefore reuse a resident expert while their individual embeddings vary. [PDF page 6](https://raw.githubusercontent.com/mlresearch/v267/main/assets/zhou25b/zhou25b.pdf#page=6)

## Reported evidence

On an 8 GiB NVIDIA Jetson Xavier NX at batch size one and 50% of full-model memory, Table 2 reports first-token latency of 4.910 seconds for Oracle-MoE versus 12.767 seconds for Switch Transformer with SwapMoE. Oracle-MoE results average three eviction strategies. [PDF page 8](https://raw.githubusercontent.com/mlresearch/v267/main/assets/zhou25b/zhou25b.pdf#page=8)

## Limits

Table 2 labels the models 765M, while the configuration and quality tables list 729M. The timing comparison omits prompt lengths and dataset identity.

## What to test

At equal memory and task accuracy, does interleaving unrelated requests eliminate the reduction in expert transfers and first-token latency?
