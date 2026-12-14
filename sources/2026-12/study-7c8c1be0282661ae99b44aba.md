---
id: "7c8c1be0282661ae99b44aba"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3802037"
coverage: "paper"
venue: "SIGMOD"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training | Collective Communication"
version: "arXiv:2603.25120v1 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2603.25120v1"
sha256: "d8c19cc1e6ef6a6bd0f5833e26632cfe344d457adbcad59d482ad7c880a9179e"
pages: "28"
design_page: "12"
result_page: "20"
---

# DFLOP: A Data-driven Framework for Multimodal LLM Training Pipeline Optimization

[SIGMOD 2026](https://doi.org/10.1145/3802037) · [arXiv:2603.25120v1 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2603.25120v1)

## Bottleneck

Multimodal training pipelines process variable image counts and packed sequence lengths. These change encoder and language model execution times differently, so a uniform parallelism configuration leaves GPUs idle while slower stages finish.

## Mechanism

DFLOP profiles memory and throughput across synthetic input shapes and samples the training dataset. It searches separate data, tensor and pipeline parallelism configurations for each module, rejecting plans predicted to exceed GPU memory. A designated rank redistributes activations between unequal data-parallel groups and reverses the transfer for gradients. During training, a CPU scheduler estimates each example’s cost on both modules and assigns it to exactly one microbatch to minimize the longest stage duration. If the integer solver times out, it assigns the longest remaining item to the least-loaded microbatch. [PDF page 12](https://arxiv.org/pdf/2603.25120v1#page=12)

## Reported evidence

For LLaVA-OV with Llama-3 8B on mixed image and video data across four nodes with eight A100 GPUs each, Figure 13 reports 82% less measured pipeline idle time than PyTorch and 84% less than Megatron-LM. DFLOP’s theoretical minimum idle time was slightly higher. Figure 7 separately reports 1.2× to 3.6× training throughput across configurations without specifying individual node counts. [PDF page 20](https://arxiv.org/pdf/2603.25120v1#page=20)

## Limits

Algorithm 1 checks memory using mean input dimensions, which can underestimate requirements for unusually large examples. Scaling beyond eight nodes is projected.

## What to test

With mean input sizes held constant, does DFLOP retain its throughput advantage over Megatron-LM without memory failures as video lengths become more variable?
