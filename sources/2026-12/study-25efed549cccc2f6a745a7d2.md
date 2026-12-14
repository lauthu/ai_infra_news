---
id: "25efed549cccc2f6a745a7d2"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.mlr.press/v267/hou25f.html"
coverage: "paper"
venue: "ICML"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Adjacent Research"
version: "ICML 2025 proceedings PDF"
evidence_url: "https://raw.githubusercontent.com/mlresearch/v267/main/assets/hou25f/hou25f.pdf"
sha256: "85557badec4c3323341ca81a5b67511a40ef0cf239d9bcb3cc4266389e5928f2"
pages: "21"
design_page: "4"
result_page: "7"
---

# ActionPiece: Contextually Tokenizing Action Sequences for Generative Recommendation

[ICML 2025](https://proceedings.mlr.press/v267/hou25f.html) · [ICML 2025 proceedings PDF](https://raw.githubusercontent.com/mlresearch/v267/main/assets/hou25f/hou25f.pdf)

## Bottleneck

Generative recommenders assign identical tokens to an item across different purchase histories, leaving the model to recover contextual relationships. Learning tokens across actions must preserve chronological order while respecting the absence of ordering among features within each action.

## Mechanism

ActionPiece starts with one token per feature and repeatedly merges the pair with the highest weighted co-occurrence count. Weights reflect adjacency probabilities under random feature permutations. A pair within a set of size m receives weight 2/m. A pair spanning adjacent sets of sizes m and n receives 1/(mn). Cross-action merges create an intermediate node containing one token. Subsequent merges update that node in place. Each training epoch reshuffles features within actions before applying learned merges. Inference averages item scores across five segmentations. [PDF page 4](https://raw.githubusercontent.com/mlresearch/v267/main/assets/hou25f/hou25f.pdf#page=4)

## Reported evidence

Table 4 reports Amazon Sports and Outdoors next-item NDCG@10 of 0.0264 ± 0.0003 for ActionPiece versus 0.0234 for SPM-SID, a 12.82% relative improvement. Both used the same model architecture and trained on one 40 GB NVIDIA A100 per run. Relative gains over the strongest baseline ranged from 6.00% to 12.82% across three categories. [PDF page 7](https://raw.githubusercontent.com/mlresearch/v267/main/assets/hou25f/hou25f.pdf#page=7)

## Limits

Processing five segmentations increases inference compute. The latency argument assumes parallel devices, but measured latency and inference device counts are unavailable.

## What to test

At matched single-GPU latency, does ActionPiece retain its ranking advantage over SPM-SID with one segmentation?
