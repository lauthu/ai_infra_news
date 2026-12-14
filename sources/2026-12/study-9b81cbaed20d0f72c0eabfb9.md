---
id: "9b81cbaed20d0f72c0eabfb9"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1109/HPCA61900.2025.00059"
coverage: "paper"
venue: "HPCA"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems | LLM Serving"
version: "arXiv:2412.10059v1 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2412.10059v1"
sha256: "8db14b2124140dcd8d41951585f1f230c1d79e324b11c51ffa20bb7a421b7b39"
pages: "15"
design_page: "6"
result_page: "12"
---

# Panacea: Novel DNN Accelerator using Accuracy-Preserving Asymmetric Quantization and Energy-Saving Bit-Slice Sparsity

[HPCA 2025](https://doi.org/10.1109/HPCA61900.2025.00059) · [arXiv:2412.10059v1 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2412.10059v1)

## Bottleneck

Asymmetric activation quantization improves the representation of skewed distributions during neural network inference. However, values near the quantization zero point frequently have nonzero high-order bits, preventing conventional bit-slice accelerators from skipping their products and memory accesses.

## Mechanism

Panacea groups high-order activation slices into vectors of four and compresses vectors whose entries all equal the high-order slice of the zero point. It folds the contribution of that repeated value across all positions into the bias offline. During inference, it subtracts the corresponding contribution for uncompressed positions using weights already loaded for multiplication. This preserves the quantized matrix product without fetching skipped weights. Calibration centers the zero point within the skippable range and widens that range for dispersed distributions. Separate operators process sparse and dense products. When sparsity leaves operators idle and buffers have sufficient capacity, a second weight tile supplies additional work. [PDF page 6](https://arxiv.org/pdf/2412.10059v1#page=6)

## Reported evidence

Figure 18(b) reports that on OPT-2.7B, the modeled 28 nm Panacea accelerator achieves 1.67× the energy efficiency and 2.10× the throughput of its zero-only skipping variant at identical asymmetric quantization and perplexity. Estimates use cycle counts and post-layout component costs. Batch size is unspecified. [PDF page 12](https://arxiv.org/pdf/2412.10059v1#page=12)

## Limits

Low vector sparsity can overload the sparse operators. Widening the low-order slice also discards bits, costing 0.6 percentage points of accuracy on DeiT-base.

## What to test

Does Panacea retain its energy advantage over Sibia at matched accuracy when deployment activations differ substantially from the calibration distributions?
