---
id: "1c8fe31d9d2d370da4b84aa5"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3725843.3756094"
coverage: "paper"
venue: "MICRO"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems | LLM Serving | KV Cache"
version: "Public repository copy"
evidence_url: "https://soldierchen.github.io/assets/pdf/axcore-micro25.pdf"
sha256: "8719b234d18d938c9695504b3e498227acb55d09e70e7f77fd104a04e44eaa70"
pages: "15"
design_page: "8"
result_page: "10"
---

# AxCore: A Quantization-Aware Approximate GEMM Unit for LLM Inference

[MICRO 2025](https://doi.org/10.1145/3725843.3756094) · [Public repository copy](https://soldierchen.github.io/assets/pdf/axcore-micro25.pdf)

## Bottleneck

Weight-only quantization reduces memory traffic in transformer linear layers, but reconstructing weights before multiplication retains expensive floating-point arithmetic. Approximating products through integer addition introduces systematic error and assumes an implicit leading one that subnormal weights lack.

## Mechanism

AxCore uses calibration activations to select the 4-bit floating-point format that minimizes output error for each weight block. It treats aligned exponent and mantissa fields as approximate logarithms. Because bias and mean error corrections depend only on operand formats, one shared adder corrects each activation across a row. Each processing element remaps subnormal weights, aligns the mantissa and adds the weight encoding to the corrected activation. A guard forces zero products when either operand is zero. Shared logic normalizes and rescales accumulated outputs. [PDF page 8](https://soldierchen.github.io/assets/pdf/axcore-micro25.pdf#page=8)

## Reported evidence

For 64×64 arrays synthesized at 28 nm targeting 1 GHz and equal peak throughput, AxCore's matrix unit used 31% less area than FIGLUT and 37% less than FIGNA with 4-bit weights and FP16 activations (Figure 15). Table 2 reports OPT-6.7B perplexity of 11.01 versus FIGNA's 11.04 on 2,048-token WikiText-2 sequences. Quantizing AxCore's cache to 4 bits raised perplexity to 11.18. [PDF page 10](https://soldierchen.github.io/assets/pdf/axcore-micro25.pdf#page=10)

## Limits

Decode energy simulations assume adequate bandwidth, batch size 32 and one output token. Sustained efficiency under memory pressure remains unknown.

## What to test

At fixed chip area and memory bandwidth, does AxCore outperform FIGNA in tokens per joule over 512 decoding steps?
