---
id: "e0e3f48ca3a40b2a5eb71981"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3689031.3696067"
coverage: "paper"
venue: "EuroSys"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems"
version: "Public manuscript from an author or institutional website"
evidence_url: "https://www.anand-iyer.com/assets/pdf/flex-eurosys2025.pdf"
sha256: "ad6d9c705b3b6f339bfa2ac06cdda7b817316926ebe828348df78f8ba75a6f38"
pages: "17"
design_page: "7"
result_page: "9"
---

# Flex: Fast, Accurate DNN Inference on Low-Cost Edges Using Heterogeneous Accelerator Execution

[EuroSys 2025](https://doi.org/10.1145/3689031.3696067) · [Public manuscript from an author or institutional website](https://www.anand-iyer.com/assets/pdf/flex-eurosys2025.pdf)

## Bottleneck

Low-precision smartphone accelerators speed up neural network inference but can change predictions. The best layer placement varies with the input, and transferring intermediate activations between processors can erase the computational savings. Static schedules struggle to meet both accuracy targets and deadlines.

## Mechanism

Flex profiles candidate placements offline and trains regressors to predict confidence and inference time, including transfer costs. For each input, Flex-D chooses a single boundary between processors. When latency takes priority, a classifier predicts whether running the entire model on either processor would yield the same output. A predicted match favors offloading as many expensive final layers as memory permits. Otherwise, Flex evaluates candidate boundaries against the accuracy constraint. When accuracy takes priority, it offloads early layers in groups and refines the final group individually. A reinforcement learning policy can subsequently replace the search. [PDF page 7](https://www.anand-iyer.com/assets/pdf/flex-eurosys2025.pdf#page=7)

## Reported evidence

Across eight models on smartphones equipped with an Adreno 642L, Adreno 680 or Pixel 6 TPU, Flex-D reduced inference time by 11–18% and increased the deadline compliance ratio by 10–13% relative to MLMP-T. Figures 15 and 16 do not establish which individual models produced the range endpoints. [PDF page 9](https://www.anand-iyer.com/assets/pdf/flex-eurosys2025.pdf#page=9)

## Limits

The whole-model agreement classifier achieved 84–92% accuracy. Even correctly predicting agreement between the two complete executions cannot establish that a mixed placement preserves their prediction.

## What to test

Under unfamiliar input distributions, does Flex-D still outperform MLMP-T on deadline compliance at equal measured task accuracy?
