---
id: "b8c5850c10acad7360d73bfd"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/10df8641edc837ca49360d5fb1d182f0-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | GPU Kernel"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/10df8641edc837ca49360d5fb1d182f0-Paper-Conference.pdf"
sha256: "07d39ceb9c1d874cd28ee237c08e79df32cc326f89087afc429613353c04c0ec"
pages: "34"
design_page: "7"
result_page: "25"
---

# Q-Palette: Fractional-Bit Quantizers Toward Optimal Bit Allocation for Efficient LLM Deployment

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/10df8641edc837ca49360d5fb1d182f0-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/10df8641edc837ca49360d5fb1d182f0-Paper-Conference.pdf)

## Bottleneck

Small-batch language model decoding is limited by weight memory traffic. Integer bitwidths restrict how precisely a fixed memory budget can accommodate differences in layer sensitivity. More accurate quantizers can also introduce enough decoding overhead to offset compression gains.

## Mechanism

Q-Palette rotates weights along the input dimension and scales output channels to approximate Gaussian distributions. Under ideal Gaussian quantization, the optimal allocation increases logarithmically with layer sensitivity per weight, subject to a minimum bitwidth. Practical trellis quantizers support quarter-bit increments by encoding two halves of a matrix at adjacent half-bit rates. A single kernel combines dequantization and multiplication. The optimizer then considers groups of projections sharing an input, profiles their fused execution costs and selects a quantizer for each chosen group. Requiring every layer to appear exactly once prevents overlapping fusion choices while allowing individual projections to remain separate. [PDF page 7](https://papers.nips.cc/paper_files/paper/2025/file/10df8641edc837ca49360d5fb1d182f0-Paper-Conference.pdf#page=7)

## Reported evidence

Table 8 reports batch-one decoding on an RTX 4090 with LLaMA 3.1-8B. Using Tensor Core kernels exclusively, fusion-aware mixed-scheme quantization achieved WikiText2 perplexity of 7.79 at 224 tokens per second versus 20.33 at 223 tokens per second without fusion. [PDF page 25](https://papers.nips.cc/paper_files/paper/2025/file/10df8641edc837ca49360d5fb1d182f0-Paper-Conference.pdf#page=25)

## Limits

The comparison allows quantizer assignments to change alongside fusion. Average bitwidths and timing uncertainty are unavailable for these configurations, leaving the independent contribution of fusion unresolved.

## What to test

At a fixed weight memory budget and a minimum throughput of 223 tokens per second, does enabling fusion still reduce perplexity on deployment prompts?
