---
id: "d7c807cdecf3d4e57a30a72e"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.mlsys.org/paper_files/paper/2026/hash/f068c65585985c25c17f221390774ec7-Abstract-Conference.html"
coverage: "paper"
venue: "MLSys"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | KV Cache"
version: "MLSys 2026 proceedings PDF titled TriInfer: Hybrid Disaggregated Scheduling for Multimodal Large Language Model Serving. Same authors and abstract as the catalog record."
evidence_url: "https://proceedings.mlsys.org/paper_files/paper/2026/file/f068c65585985c25c17f221390774ec7-Paper-Conference.pdf"
sha256: "eb79ace92ca6be929acbc57303a64724e05fb6cdc229a1dd7f56e31cde9dd483"
pages: "15"
design_page: "7"
result_page: "10"
---

# TriInfer: Hybrid EPD Disaggregation for Efficient Multimodal Large Language Model Inference

[MLSys 2026](https://proceedings.mlsys.org/paper_files/paper/2026/hash/f068c65585985c25c17f221390774ec7-Abstract-Conference.html) · [MLSys 2026 proceedings PDF titled TriInfer: Hybrid Disaggregated Scheduling for Multimodal Large Language Model Serving. Same authors and abstract as the catalog record.](https://proceedings.mlsys.org/paper_files/paper/2026/file/f068c65585985c25c17f221390774ec7-Paper-Conference.pdf)

## Bottleneck

Image encoding, prompt prefill and decoding reach peak throughput at different batch sizes. Limiting prompt tokens alone leaves image processing free to stall active decodes. A fixed allocation of GPUs can improve first-token latency while increasing gaps between subsequent tokens.

## Mechanism

TriInfer profiles each stage under its latency budget and limits decode concurrency by available cache memory. It allocates instances in proportion to estimated stage runtimes, then replays historical requests with all stages separated and with encoding paired with either prefill or decoding. It selects the layout with the highest goodput. Each batch admits active decodes first, resumes unfinished work and fills separate image and token budgets. Independent streams overlap vision and language processing across requests. To prevent cache overflow, receiving instances allocate pages before requesting transfers. [PDF page 7](https://proceedings.mlsys.org/paper_files/paper/2026/file/f068c65585985c25c17f221390774ec7-Paper-Conference.pdf#page=7)

## Reported evidence

On NVIDIA H20 GPUs, Figure 10 reports LLaVA-NeXT-7B goodput on TextCaps of 3.9 requests/s with TriInfer, 2.6 with an even three-way split and 2.2 after also disabling stage-level scheduling. Goodput requires at least 90% of requests to meet both latency targets. Across five datasets, Figure 9 reports 1.2× to 2.1× the per-GPU goodput of vLLM for this model. [PDF page 10](https://proceedings.mlsys.org/paper_files/paper/2026/file/f068c65585985c25c17f221390774ec7-Paper-Conference.pdf#page=10)

## Limits

Figure 10 omits the ablation's instance count. Trace replay and weight reloading each take minutes, leaving deployments vulnerable to abrupt workload changes.

## What to test

Does TriInfer retain its goodput advantage over the best fixed layout when image resolutions change every minute and redeployment time counts?
