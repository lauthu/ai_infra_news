---
id: "c4d94de53b2965a7fbddd54c"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/f80094a824ba5912d4a2de169c404a40-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | GPU Kernel"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/f80094a824ba5912d4a2de169c404a40-Paper-Conference.pdf"
sha256: "137615528d553ff4e4dc7a00b6abc90b4cfde202cac1a18076d89131f4a650a5"
pages: "33"
design_page: "9"
result_page: "33"
---

# Understanding and Mitigating Numerical Sources of Nondeterminism in LLM Inference

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/f80094a824ba5912d4a2de169c404a40-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/f80094a824ba5912d4a2de169c404a40-Paper-Conference.pdf)

## Bottleneck

Changing batch size, GPU architecture or tensor parallelism can alter the order of floating-point reductions. BF16 rounding can then reverse nearly tied token rankings during greedy decoding. An early token change alters subsequent predictions, making long reasoning benchmarks especially sensitive. Full FP32 inference increases memory demand.

## Mechanism

LayerCast loads the model in FP32, then stores linear weights and biases in BF16. Before each matrix multiplication, it converts the current weight tensor back to FP32. All inference arithmetic uses FP32. The conversion is deterministic for a given stored value, so it introduces no additional variation across configurations. Higher arithmetic precision reduces the rounding differences that can change a close token decision, although it cannot recover information discarded during storage. [PDF page 9](https://papers.nips.cc/paper_files/paper/2025/file/f80094a824ba5912d4a2de169c404a40-Paper-Conference.pdf#page=9)

## Reported evidence

Table 26 reports 36.67% greedy accuracy for both LayerCast and full FP32 on AIME 2024 with DeepSeek-R1-Distill-Llama-8B across all 12 configurations combining two or four A100 or L40S GPUs with batch sizes of 8, 16 or 32. BF16 accuracy ranged from 23.33% to 40.00% on A100s and 26.67% to 36.67% on L40S GPUs. [PDF page 33](https://papers.nips.cc/paper_files/paper/2025/file/f80094a824ba5912d4a2de169c404a40-Paper-Conference.pdf#page=33)

## Limits

Identical accuracy can conceal different token sequences. Section 4 reports 34% lower memory use than full FP32 without specifying the measurement workload or providing matched LayerCast latency.

## What to test

Can LayerCast match full FP32’s rate of identical greedy responses under continuous batching and changing GPU counts within the deployment latency budget?
