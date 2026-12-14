---
id: "ecea594e9b1489fd5f872a4d"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://openreview.net/forum?id=1FfmStySS1"
coverage: "paper"
venue: "MLSys"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | GPU Kernel | KV Cache"
version: "MLSys 2025 proceedings PDF"
evidence_url: "https://proceedings.mlsys.org/paper_files/paper/2025/file/fbe2b2f74a2ece8070d8fb073717bda6-Paper-Conference.pdf"
sha256: "8766be78dd869576ea13160f7ce5789a579f1c69360672d6d3c44b5f0cfefabe"
pages: "18"
design_page: "5"
result_page: "17"
---

# QServe: W4A8KV4 Quantization and System Co-design for Efficient LLM Serving

[MLSys 2025](https://openreview.net/forum?id=1FfmStySS1) · [MLSys 2025 proceedings PDF](https://proceedings.mlsys.org/paper_files/paper/2025/file/fbe2b2f74a2ece8070d8fb073717bda6-Paper-Conference.pdf)

## Bottleneck

In large-batch generation, four-bit weights reduce memory traffic, but converting weights or rescaling partial sums on slower CUDA cores inside the matrix multiplication loop can erase the gain. Key outliers also make four-bit cache quantization inaccurate.

## Mechanism

QoQ first quantizes each weight channel to integers between −119 and 119, then compresses groups of 128 weights to four bits. The restricted range leaves enough room for rounding so reconstructed weights fit signed eight-bit integers. QServe reorders weights offline to match each thread’s access pattern. It multiplies four unpacked weights in parallel before subtracting their scaled zero point, then uses eight-bit tensor cores for multiplication with activations. SmoothAttention scales down outlier key channels and scales up corresponding queries, preserving attention scores before cache quantization. Paired rotary embedding channels share a scale. [PDF page 5](https://proceedings.mlsys.org/paper_files/paper/2025/file/fbe2b2f74a2ece8070d8fb073717bda6-Paper-Conference.pdf#page=5)

## Reported evidence

Table 5 reports 2,394 tokens/s for QServe versus 1,271 for TensorRT-LLM W8A8 on Llama-2-7B with a 48 GB L40S, 1,024 input tokens and 512 output tokens. Appendix D.3 attributes the 1.88× throughput gain to 1.45× at equal batch size and 1.3× from larger batches. [PDF page 17](https://proceedings.mlsys.org/paper_files/paper/2025/file/fbe2b2f74a2ece8070d8fb073717bda6-Paper-Conference.pdf#page=17)

## Limits

The peak throughput comparison omits the maximizing batch sizes and tail latencies. A100 tests used per-channel weights, limiting transfer of the grouped kernel results.

## What to test

Does QServe retain its throughput advantage on mixed-length requests at matched quality and 99th-percentile intertoken latency?
