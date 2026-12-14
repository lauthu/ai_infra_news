---
id: "bc1e81fbf7e6bbd6037620c3"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/osdi26/presentation/jiang-yapeng"
coverage: "paper"
venue: "OSDI"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | GPU Kernel"
version: "OSDI 2026 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/osdi26-jiang-yapeng.pdf"
sha256: "9b7a1b62d044232b59f83e8b59a383635a9f1aba88ee6342bb6ee34654103c19"
pages: "19"
design_page: "9"
result_page: "11"
---

# Kairox: Adaptive GPU-CPU Hybrid LLM Inference via Online Neuron Balancing

[OSDI 2026](https://www.usenix.org/conference/osdi26/presentation/jiang-yapeng) · [OSDI 2026 proceedings PDF](https://www.usenix.org/system/files/osdi26-jiang-yapeng.pdf)

## Bottleneck

When model weights exceed GPU memory, static placement of frequently activated feedforward neurons on the GPU leaves the CPU vulnerable to shifts in activation patterns. Larger batches and changing prompt semantics increase CPU work, while moving every newly active neuron risks saturating PCIe.

## Mechanism

Kairox groups neurons that frequently activate together. Similarity between adjacent hidden states lets it predict the next layer’s activations from the current attention output and overlap weight transfers with computation. For the first layer, it uses the previous token’s activation predictions to prefetch during sampling. Custom CUDA kernels update exponentially weighted activity scores for neuron groups. A threshold excludes groups whose scores reflect only a single activation from zero. The highest qualifying scores determine GPU residency. Transfer stalls increase the weight assigned to historical activity to suppress reloads, while CPU stalls increase responsiveness to recent activations. [PDF page 9](https://www.usenix.org/system/files/osdi26-jiang-yapeng.pdf#page=9)

## Reported evidence

Figure 9 reports that Kairox achieved 5.40× the end-to-end decoding throughput of llama.cpp and 2.44× that of PowerInfer on OPT-30B-Q4 with five draft tokens per verification round, using a 12 GB RTX 3080 Ti and a Xeon E5-2680 v4 limited to 12 threads. [PDF page 11](https://www.usenix.org/system/files/osdi26-jiang-yapeng.pdf#page=11)

## Limits

Prediction errors can omit useful computations. Table 4 shows Prosparse-7B accuracy on GSM8K falling from 14.40% to 12.28%.

## What to test

Does adaptive balancing improve tail latency over PowerInfer on rapidly changing prompts at matched output quality and GPU memory budgets?
