---
id: "f6a4eb12ce5ced385f404e15"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://sc26.supercomputing.org/proceedings/papers/paper_pages/pap681.html"
coverage: "paper"
venue: "SC"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems"
version: "arXiv:2609.27189v1 preprint, title matched to SC 2026"
evidence_url: "https://arxiv.org/pdf/2609.27189v1"
sha256: "a8a597d2814e80a5151a119868282219bbd6e081e2d359a1b5f648d33774f3ec"
pages: "20"
design_page: "7"
result_page: "12"
---

# ZOCheck: CPU-Shadow Checkpointing for Zeroth-Order LLM Fine-Tuning

[SC 2026](https://sc26.supercomputing.org/proceedings/papers/paper_pages/pap681.html) · [arXiv:2609.27189v1 preprint, title matched to SC 2026](https://arxiv.org/pdf/2609.27189v1)

## Bottleneck

MeZO fine-tuning perturbs parameters in place, leaving a narrow window between steps to copy a consistent model. Logging updates alone makes restart time grow linearly with training progress. Skipping perturbations during replay changes floating-point rounding and can alter the recovered model.

## Mechanism

After each step, the GPU logs the perturbation seed, projected gradient, learning rate and perturbation scale. A CPU replica regenerates the perturbation and repeats the three in-place operations in their original order before applying descent, avoiding both forward passes. At a completed update, the CPU freezes parameters, optimizer state and log position in a separate buffer for asynchronous persistence. Recovery uses the latest surviving snapshot in memory or on disk and replays subsequent records in order. [PDF page 7](https://arxiv.org/pdf/2609.27189v1#page=7)

## Reported evidence

For Qwen3-8B on SST-2, the default platform paired an NVIDIA L40S with an AMD EPYC 9554. Figure 4 reports that ZOCheck reduced end-to-end wasted time by 14.0–21.3× against the best asynchronous checkpoint baseline across mean failure intervals of 3–15 hours. Disk recovery yielded a 6.5–10.0× reduction. [PDF page 12](https://arxiv.org/pdf/2609.27189v1#page=12)

## Limits

In Table 3, FP16 training outpaced CPU replay, raising recovery time from 13.56 seconds in FP32 to 1,313.07 seconds. Crash consistency of asynchronous logging remains unresolved.

## What to test

Can recovery reproduce the last acknowledged parameter hash after a host failure during a log write?
