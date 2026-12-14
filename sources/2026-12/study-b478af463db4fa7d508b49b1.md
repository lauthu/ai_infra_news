---
id: "b478af463db4fa7d508b49b1"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3695053.3731008"
coverage: "paper"
venue: "ISCA"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | Other Systems"
version: "Public repository copy"
evidence_url: "https://chenzhangsjtu.github.io/files/2025-H2_LLM_ISCA25.pdf"
sha256: "1958e22da94e12eeb225ca5c4694d341416e1567135e2ef53c92f0382217e7f4"
pages: "17"
design_page: "8"
result_page: "11"
---

# H2-LLM: Hardware-Dataflow Co-Exploration for Heterogeneous Hybrid-Bonding-based Low-Batch LLM Inference

[ISCA 2025](https://doi.org/10.1145/3695053.3731008) · [Public repository copy](https://chenzhangsjtu.github.io/files/2025-H2_LLM_ISCA25.pdf)

## Bottleneck

Small-batch inference at the edge needs high compute throughput for prefill and high memory bandwidth for decoding. Engines embedded in DRAM run short of compute as batches grow. Hybrid bonding moves those engines onto a logic die, where wider memory interfaces leave less area for arithmetic.

## Mechanism

H2-LLM pairs each bank in a hybrid-bonded channel with a processing engine. A genetic search jointly varies hardware resources and operator placement, discarding assignments that exceed channel capacity. It binds operators to memory channels before choosing execution engines. Prefill runs centrally. During decoding, independent branches use disjoint channels. When an operator spans both channel types, the central and near-memory engines split output columns or execute separate attention matrix products. They synchronize before dependent work begins. [PDF page 8](https://chenzhangsjtu.github.io/files/2025-H2_LLM_ISCA25.pdf#page=8)

## Reported evidence

Section 7.2 simulates a systolic processor with eight LPDDR5-6400 channels. Across FP16 OPT 6.7B, Llama 3 8B and PaLM 8B at batch sizes 1, 4 and 16, the fixed H2-LLM design achieved geometric mean end-to-end speedups over ID-NMP+ of 3.81× on HumanEval and ShareGPT and 1.94× on LongBench and LooGLE. [PDF page 11](https://chenzhangsjtu.github.io/files/2025-H2_LLM_ISCA25.pdf#page=11)

## Limits

The released artifact substitutes a simpler latency model for the unavailable simulator and omits energy evaluation.

## What to test

Does a fixed mapping still beat ID-NMP+ on 95th-percentile request latency when long prompts arrive during decoding?
