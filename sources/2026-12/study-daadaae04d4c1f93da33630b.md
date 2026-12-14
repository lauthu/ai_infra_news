---
id: "daadaae04d4c1f93da33630b"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3779212.3790223"
coverage: "paper"
venue: "ASPLOS"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training"
version: "arXiv:2602.01410v1 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2602.01410v1"
sha256: "d662917ca1f3d83f2ba44b0438fab5fbb5e2c21c272b5a2ffc05acecf06dfb28"
pages: "17"
design_page: "5"
result_page: "9"
---

# SNIP: An Adaptive Mixed Precision Framework for Subbyte Large Language Model Training

[ASPLOS 2026](https://doi.org/10.1145/3779212.3790223) · [arXiv:2602.01410v1 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2602.01410v1)

## Bottleneck

During language model pretraining, assigning more matrix multiplications to FP4 risks destabilizing convergence. Local quantization errors overlook how perturbations affect downstream loss and propagate backward into earlier weight updates. Layer sensitivity also changes during training.

## Mechanism

SNIP periodically collects tensor norms, quantization errors and AdamW optimizer moments during a BF16 iteration. It replays the same batch twice without updating weights, separately perturbing the last layer during forward and backward computation. Gradient differences estimate sensitivity to propagated errors. An integer program selects one FP4 and FP8 configuration per linear layer to minimize estimated loss and weight divergence while meeting a target FP4 operation share. With pipeline parallelism, additional constraints distribute the required savings across stages. Updated assignments take effect asynchronously. [PDF page 5](https://arxiv.org/pdf/2602.01410v1#page=5)

## Reported evidence

Table 1 reports 44.21% average benchmark accuracy for TinyLlama 1B resumed from its 50,000-step checkpoint on four NVIDIA A40 GPUs with 75% of linear-layer operations assigned to FP4. The relative-error minimization baseline scored 33.54% at the same allocation, while BF16 scored 44.22%. [PDF page 9](https://arxiv.org/pdf/2602.01410v1#page=9)

## Limits

The experiments emulate quantization, leaving native end-to-end speedup unmeasured. Increasing the FP4 share from 80% to 85% drops SNIP accuracy from 44.27% to 34.01% at the same checkpoint.

## What to test

On GPUs supporting native FP4 and FP8, does SNIP reduce time to matched validation loss over a full pretraining run after including precision reassignment overhead?
