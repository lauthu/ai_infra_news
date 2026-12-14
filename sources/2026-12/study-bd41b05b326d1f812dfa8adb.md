---
id: "bd41b05b326d1f812dfa8adb"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.iclr.cc/paper_files/paper/2026/hash/7caf9d251b546bc78078b35b4a6f3b7e-Abstract-Conference.html"
coverage: "paper"
venue: "ICLR"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | GPU Kernel"
version: "ICLR 2026 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2026/file/7caf9d251b546bc78078b35b4a6f3b7e-Paper-Conference.pdf"
sha256: "10a1f584b482f76813da245e62869560189dd61057577f6d9f1320875a6b276f"
pages: "18"
design_page: "5"
result_page: "17"
---

# ParoQuant: Pairwise Rotation Quantization for Efficient Reasoning LLM Inference

[ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/hash/7caf9d251b546bc78078b35b4a6f3b7e-Abstract-Conference.html) · [ICLR 2026 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2026/file/7caf9d251b546bc78078b35b4a6f3b7e-Paper-Conference.pdf)

## Bottleneck

Outlier channels stretch the range shared by a group of 4-bit weights, reducing precision for other values. Errors can accumulate during long reasoning generations, while dense rotations to suppress outliers can consume the throughput gains from quantization.

## Mechanism

ParoQuant scales individual channels within each 128-channel weight group, then applies eight successive rounds of Givens rotations before quantization. Each channel participates in at most one pair per round, allowing threads to rotate pairs concurrently. Applying the inverse transform to activations preserves the original linear mapping before quantization. A fused CUDA kernel keeps activations in shared memory and rotation parameters in registers across rounds. Calibration fits scales and angles against original decoder outputs using inputs from previously quantized layers. A second stage adjusts weights and quantizer parameters to reduce errors from remaining outliers. [PDF page 5](https://proceedings.iclr.cc/paper_files/paper/2026/file/7caf9d251b546bc78078b35b4a6f3b7e-Paper-Conference.pdf#page=5)

## Reported evidence

Table A4 reports batch-one Qwen3-4B decoding on an RTX A6000 at 160 tokens per second for ParoQuant, 176 for AWQ, 117 for QTIP and 78 for FP16. Separately, Table 2 reports MMLU-Pro accuracy of 70.1% for ParoQuant versus 68.2% for AWQ and 71.0% for FP16. [PDF page 17](https://proceedings.iclr.cc/paper_files/paper/2026/file/7caf9d251b546bc78078b35b4a6f3b7e-Paper-Conference.pdf#page=17)

## Limits

The throughput experiments omit prompt and generation lengths. With 4-bit activations, decoder-level optimization often fails to converge and requires a different calibration procedure.

## What to test

At representative concurrency and a fixed generation budget, does ParoQuant deliver more correct reasoning answers per GPU-hour than AWQ?
