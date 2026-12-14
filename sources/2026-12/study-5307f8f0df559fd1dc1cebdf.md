---
id: "5307f8f0df559fd1dc1cebdf"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3767295.3803587"
coverage: "paper"
venue: "EuroSys"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training | Collective Communication"
version: "arXiv:2605.08962v1 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2605.08962v1"
sha256: "ad5368309ca96dbb5a4b625c64e5a4045ad5bbf9a6d8268266f9fef99105985b"
pages: "22"
design_page: "9"
result_page: "13"
---

# MegaScale-Omni: A Hyper-Scale, Workload-Resilient System for MultiModal LLM Training in Production

[EuroSys 2026](https://doi.org/10.1145/3767295.3803587) · [arXiv:2605.08962v1 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2605.08962v1)

## Bottleneck

Changing modality ratios and sample lengths shift encoder demand during multimodal training. Placing all encoders on the first language model pipeline stage can exhaust its memory, while reserving separate GPUs leaves them idle when encoder demand falls.

## Mechanism

MegaScale-Omni colocates encoders with every pipeline stage and parallelizes them independently. Each node processes short samples with data parallelism and splits long sequences across GPUs. Both modes preserve the encoder weight layout, avoiding parameter redistribution when switching. Nearby ranks exchange sample sizes and redistribute work through all-to-all communication. The system restores sample order before language model execution. Hybrid packing stabilizes language model stage times. The first stage computes its assigned embeddings just before use while other stages encode subsequent microbatches and send embeddings asynchronously to the first stage. [PDF page 9](https://arxiv.org/pdf/2605.08962v1#page=9)

## Reported evidence

Figure 17 reports up to 2.01× the training throughput in tokens per second in comparisons with Megatron-LM and Megatron-Dist across image, audio and text mixtures. Workload-B used 128 GPUs, a 2.4B vision encoder, an audio encoder and LLaMA-70B. The GPU model and baseline defining the maximum are unspecified. [PDF page 13](https://arxiv.org/pdf/2605.08962v1#page=13)

## Limits

Larger reordering groups improve balance with diminishing returns. Figure 20 reports 738 ms of all-to-all overhead at 128 ranks.

## What to test

When modality proportions reverse every few steps, does grouped reordering still reduce 99th-percentile step time compared with the same pipeline without reordering?
