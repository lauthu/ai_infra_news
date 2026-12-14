---
id: "9e6f2ac818b7d02c6c7c9ee4"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1109/ISCA66397.2026.00055"
coverage: "paper"
venue: "ISCA"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | KV Cache | Other Systems"
version: "arXiv:2511.06838v4 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2511.06838v4"
sha256: "b4bcd9e1541a6932b6dc94ce7cb847fb3caddc3d1e3b89c4e60142ecc1d219d4"
pages: "16"
design_page: "8"
result_page: "10"
---

# $\mathrm{P}^{3}$-LLM: An Integrated NPU-PIM Accelerator for Edge LLM Inference Using Hybrid Numerical Formats

[ISCA 2026](https://doi.org/10.1109/ISCA66397.2026.00055) · [arXiv:2511.06838v4 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2511.06838v4)

## Bottleneck

High-precision arithmetic consumes enough DRAM area to constrain in-memory decoding throughput as batches grow or query heads share keys. Compressing weights and cached keys and values alone leaves 16-bit attention probabilities that force value multiplication back onto the host processor.

## Mechanism

P3-LLM combines 4-bit BitMoD weights and integer caches with 8-bit floating-point activations and unsigned attention probabilities. Prefill supplies per-channel key maxima for smoothing. For keys stored after rotary position encoding, multiplying queries by those factors offsets key normalization before rounding. To keep scaled probabilities within range, the design divides value scales by their maximum before folding them into probabilities, then restores that maximum after accumulation. Each 256-bit weight read feeds 64 multipliers and can serve two successive inputs. [PDF page 8](https://arxiv.org/pdf/2511.06838v4#page=8)

## Reported evidence

Figure 9 reports average decoding speedups of 4.9× over FP16 HBM-PIM and 2.0× over Ecco in cycle-level simulation with four neural processor cores and 16 HBM pseudochannels. Tests covered five Llama and Mistral models, 4K contexts and batch sizes from 1 to 8. Separately, Table V reports mean reasoning accuracy of 73.69% versus 71.12% for QuaRot and 76.30% for FP16. [PDF page 10](https://arxiv.org/pdf/2511.06838v4#page=10)

## Limits

Storing Llama-2 keys before rotation forces query-key products onto the host, reducing the speedup for Llama-2-7B at longer contexts. Physical device latency remains unreported.

## What to test

Can a prototype sustain the simulated advantage over HBM-PIM at batch two while preserving accuracy through long generations from short prompts?
