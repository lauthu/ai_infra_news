---
id: "b616b68edfcddfa1dbef0496"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3725843.3756118"
coverage: "paper"
venue: "MICRO"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | GPU Kernel"
version: "Public repository copy"
evidence_url: "https://jungi-lee.github.io/assets/pdf/micro25-mx_plus.pdf"
sha256: "b1b1cd6fb9c418a5df7dd224dde8e3b5a81e7d1cd89686a671e4eb7a61329d12"
pages: "15"
design_page: "4"
result_page: "10"
---

# MX+: Pushing the Limits of Microscaling Formats for Efficient Large Language Model Serving

[MICRO 2025](https://doi.org/10.1145/3725843.3756118) · [Public repository copy](https://jungi-lee.github.io/assets/pdf/micro25-mx_plus.pdf)

## Bottleneck

Four-bit microscaling reduces inference bandwidth demand, but a large activation determines the scale for 32 elements. MXFP4 gives that activation only one mantissa bit and can round smaller neighbors to zero, substantially degrading model accuracy.

## Mechanism

MXFP4+ records the largest element’s position in five bits of an additional byte per block, raising average storage from 4.25 to 4.5 bits per element. The shared scale fixes that element’s exponent at its maximum, freeing two exponent bits for additional mantissa precision. When the shared exponent reaches its lower limit, the encoder marks the entire block as zero. With ordinary MXFP4 weights, the software kernel decomposes the enhanced activation into two four-bit terms. A dense matrix multiplication includes the low term and a sparse multiplication adds the high term. [PDF page 4](https://jungi-lee.github.io/assets/pdf/micro25-mx_plus.pdf#page=4)

## Reported evidence

Figure 11a measures Llama-2-13B in vLLM on an RTX 5090 with four concurrent requests of 1,024 input and 64 output tokens each. Compared with MXFP4, using MXFP4+ for activations increased aggregate matrix multiplication time by 6.71% during decoding and by a factor of 1.54 during prefill. Separately, Table 2 reports 68.56% versus 49.41% zero-shot ARC-Easy accuracy for Llama-3.1-8B under those formats. [PDF page 10](https://jungi-lee.github.io/assets/pdf/micro25-mx_plus.pdf#page=10)

## Limits

Only one outlier per block receives extra precision. The proposed Tensor Core extension was simulated, and the measured software overhead depends strongly on the fraction of time spent in prefill.

## What to test

Can activation-only MXFP4+ retain its accuracy advantage without violating latency targets under a production mix of prompt and output lengths?
