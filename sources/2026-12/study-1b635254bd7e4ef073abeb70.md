---
id: "1b635254bd7e4ef073abeb70"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.mlr.press/v267/wang25ae.html"
coverage: "paper"
venue: "ICML"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training | GPU Kernel"
version: "ICML 2025 proceedings PDF"
evidence_url: "https://raw.githubusercontent.com/mlresearch/v267/main/assets/wang25ae/wang25ae.pdf"
sha256: "ad874f1297ae67fb3d84af51f6a76ebd765aff4b595479e09a79c571980c4245"
pages: "21"
design_page: "5"
result_page: "6"
---

# Optimizing Large Language Model Training Using FP4 Quantization

[ICML 2025](https://proceedings.mlr.press/v267/wang25ae.html) · [ICML 2025 proceedings PDF](https://raw.githubusercontent.com/mlresearch/v267/main/assets/wang25ae/wang25ae.pdf)

## Bottleneck

Using four-bit floating point for transformer pretraining requires quantizing both operands of linear layers. Activation outliers expand the quantization range until ordinary values round to zero, while hard rounding prevents useful weight gradients from propagating.

## Mechanism

The framework scales activations per token and weights per output channel. These scales remain constant along each dot product, allowing rescaling after multiplication. A custom CUDA kernel rounds values to FP4 during the forward pass. Backpropagation multiplies each weight gradient by the derivative of a smooth approximation evaluated at the scaled weight. Clipping this derivative at 3 prevents spikes near rounding boundaries. The framework clamps activation tails and adds a higher-precision sparse product for the discarded residual. It communicates gradients in FP8. [PDF page 5](https://raw.githubusercontent.com/mlresearch/v267/main/assets/wang25ae/wang25ae.pdf#page=5)

## Reported evidence

Section 4.2 reports that LLaMA 2 13B trained on 100 billion DCLM tokens reached a training loss of 1.97 with FP4 emulated on NVIDIA H100 FP8 tensor cores versus 1.88 with BF16. Table 2 reports mean zero-shot accuracy of 54.95% versus 54.44%, respectively. [PDF page 6](https://raw.githubusercontent.com/mlresearch/v267/main/assets/wang25ae/wang25ae.pdf#page=6)

## Limits

Lowering the clipping quantile from 0.99 to 0.97 increases residual density from 2% to 6%, raising sparse computation costs. Native FP4 training throughput and energy savings remain unmeasured.

## What to test

On native FP4 hardware, does the complete training pipeline reach a fixed validation loss faster than BF16 after accounting for sparse compensation and gradient correction?
