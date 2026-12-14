---
id: "be47b3c5c034836eed74ab20"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1109/ISCA66397.2026.00087"
coverage: "paper"
venue: "ISCA"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | Other Systems"
version: "Public repository copy"
evidence_url: "https://iroknight.ai/iroknight-isca-2026.pdf"
sha256: "49a2c1ec66b035b94a15dd1e02edb9f9f2fbcfdd9c9bf0f5ebe3d3f76e04302a"
pages: "18"
design_page: "4"
result_page: "11"
---

# IroKnight: Ownership-Preserving Neural Acceleration for Inference Serving

[ISCA 2026](https://doi.org/10.1109/ISCA66397.2026.00087) · [Public repository copy](https://iroknight.ai/iroknight-isca-2026.pdf)

## Bottleneck

Cloud language model inference exposes prompts and model weights in on-chip storage under conventional trusted execution. Fully homomorphic encryption makes arithmetic prohibitively expensive, while encrypting every intermediate result risks lengthening the accelerator’s critical path.

## Mechanism

IroKnight exploits predictable tile and vector accesses to generate encryption pads from addresses, keys and write versions before operands arrive. A queue delays buffer reads by the pad generation pipeline depth. XOR gates decrypt operands at arithmetic inputs and encrypt results before register writes. Repeated reads retain the same pad, while overwriting a partial sum advances its version. A parallel path accumulates integrity hashes alongside matrix operations and verifies incoming data against stored hashes. [PDF page 4](https://iroknight.ai/iroknight-isca-2026.pdf#page=4)

## Reported evidence

Tables III and IV report simulated Llama3-70B inference on eight 1 GHz accelerators at batch size one with 1,024 input and 1,024 output tokens. The conventional TPU-like baseline took 21.88 seconds and consumed 681.6 mWh per query. IroKnight took 21.91 seconds with encryption alone and 22.58 seconds with authentication added. The authenticated design consumed 784.1 mWh. [PDF page 11](https://iroknight.ai/iroknight-isca-2026.pdf#page=11)

## Limits

The protection model assumes transient plaintext in arithmetic circuits is unobservable and excludes power and electromagnetic analysis. Table II projects thermal design power of 65.5 W per authenticated chip versus 30 W for the baseline.

## What to test

Under identical rack power and cooling limits, how many Llama3-70B requests can each design serve per second within the same latency target?
