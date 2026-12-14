---
id: "fcfde49dabc1ccbef9974ca4"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://sc26.supercomputing.org/proceedings/papers/paper_pages/pap134.html"
coverage: "paper"
venue: "SC"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training | Other Systems"
version: "arXiv:2604.10390v2 preprint, title matched to SC 2026"
evidence_url: "https://arxiv.org/pdf/2604.10390v2"
sha256: "c02ca44bf0d1226f9e39b4cba86c3f4e1c10f785cf94e5e3693b460e85235a3f"
pages: "12"
design_page: "6"
result_page: "9"
---

# LLM-PRISM: Characterizing Silent Data Corruption from Permanent GPU Faults in LLM Training

[SC 2026](https://sc26.supercomputing.org/proceedings/papers/paper_pages/pap134.html) · [arXiv:2604.10390v2 preprint, title matched to SC 2026](https://arxiv.org/pdf/2604.10390v2)

## Bottleneck

A defective GPU can repeatedly perturb distributed pretraining while loss appears normal. Isolated error experiments miss cumulative parameter drift, while simulating an entire training run at circuit level is computationally impractical.

## Mechanism

LLM-PRISM replays training traces through simulations of H100 functional units and retains error patterns that reach tensor values without hardware detection. Megatron-LM reproduces those patterns during training on physical GPUs. Each run fixes one affected device, an onset step and an activation probability. A random trial at each eligible iteration models intermittent behavior, while probability one represents continuous manifestation. The affected computation can change as training proceeds. Comparing parameter distance, loss and final perplexity against clean runs exposes gradual drift even when numerical checks remain quiet. [PDF page 6](https://arxiv.org/pdf/2604.10390v2#page=6)

## Reported evidence

For GPT-2 Small pretraining on WikiText across 16 NVIDIA H100s, Figure 6 reports crash rates of 16.7%, 26.9% and 41.9% under modeled faults for FP16, BF16 and FP8 respectively. The corresponding shares of all runs finishing with perplexity more than 1% away from the fault-free baseline of 28.54 were 11.0%, 6.3% and 0.5%. [PDF page 9](https://arxiv.org/pdf/2604.10390v2#page=9)

## Limits

The 7,664 runs cover two GPT-2 sizes and one distributed configuration. The activation probabilities are experimental settings, so these outcomes cannot establish production incident rates or resilience to simultaneous defects.

## What to test

Would periodic downstream validation detect quality losses missed by loss monitoring during larger tensor-parallel training runs at an acceptable false-alarm rate?
