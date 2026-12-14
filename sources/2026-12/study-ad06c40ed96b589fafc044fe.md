---
id: "ad06c40ed96b589fafc044fe"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/osdi26/presentation/lei"
coverage: "paper"
venue: "OSDI"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training | GPU Kernel"
version: "OSDI 2026 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/osdi26-lei.pdf"
sha256: "17e76c1e6343e660ac955c023bb30c92d8d4297b10616a7fe2430bec3ecfd3dc"
pages: "17"
design_page: "9"
result_page: "11"
---

# Safeguarding LLM Training at Scale: Online SDC Detection and Insights from 35 Million GPU Hours

[OSDI 2026](https://www.usenix.org/conference/osdi26/presentation/lei) · [OSDI 2026 proceedings PDF](https://www.usenix.org/system/files/osdi26-lei.pdf)

## Bottleneck

Intermittent GPU faults can silently corrupt distributed language model training. Offline diagnostics miss input-dependent failures, while ordinary bfloat16 rounding can obscure checksum discrepancies. Replaying every suspicious operation would consume scarce computation and memory.

## Mechanism

AEGIS computes matrix product checksums directly from float32 accumulators before bfloat16 rounding. It compares output row sums with the product of the left input and the right input’s row sums. When discrepancies exceed an adaptive threshold, it saves selected tensor slices for deterministic replay. For activations already recomputed during backpropagation, the verifier compares compact fingerprints because both executions should produce bitwise identical outputs. Verification runs during pipeline bubbles, with a small reserved interval at step end for outstanding work. Only confirmed discrepancies generate corruption reports. [PDF page 9](https://www.usenix.org/system/files/osdi26-lei.pdf#page=9)

## Reported evidence

Section 7.3 reports that AEGIS identified all eight previously faulty production machines across ten training runs per machine, versus two of eight for vendor offline diagnostics. The GPU model is unspecified. Separately, sampled production monitoring identified 18 incidents involving 13 GPUs over 35 million GPU-hours at 0.86% overhead. [PDF page 11](https://www.usenix.org/system/files/osdi26-lei.pdf#page=11)

## Limits

All eight machines had passed earlier screening, which biases the offline comparison. One additional production fault occurred outside the instrumented Transformer backbone.

## What to test

At the 0.86% overhead budget, what fraction of independently verified corruptions would AEGIS catch before the next checkpoint with activation recomputation disabled?
