---
id: "270a750e9cf7b7ab73bebdcd"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/3151e460c41ba67dc55412861184ef35-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel | LLM Serving"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/3151e460c41ba67dc55412861184ef35-Paper-Conference.pdf"
sha256: "9652a1ded5040fa1927dfe19331409b90a95a0b6380171300ac2d0e7a73591f7"
pages: "21"
design_page: "5"
result_page: "10"
---

# CodeGEMM: A Codebook-Centric Approach to Efficient GEMM in Quantized LLMs

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/3151e460c41ba67dc55412861184ef35-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/3151e460c41ba67dc55412861184ef35-Paper-Conference.pdf)

## Bottleneck

Codebook quantization compresses language model weights, but reconstructing vectors during decoding repeats arithmetic across output rows. Large centroid tables can exceed GPU shared memory, forcing repeated off-chip reads that erode the latency benefit.

## Mechanism

CodeGEMM divides each activation tile into segments matching the centroid length. For each segment and codebook, a thread block computes the dot product with every centroid and stores the scalar results in shared memory. Rows using the same code at the same segment position reuse that result. The kernel gathers and accumulates contributions across segments and codebooks. Because a table indexed by 16-bit codes can exceed shared memory, the implementation uses 8-bit codes and finer normalization groups to recover accuracy. [PDF page 5](https://papers.nips.cc/paper_files/paper/2025/file/3151e460c41ba67dc55412861184ef35-Paper-Conference.pdf#page=5)

## Reported evidence

On an 80 GB NVIDIA A100, Table 9 reports 153 µs for CodeGEMM m1v4 versus 250 µs for AQLM 2×8 across one Llama-3-8B decoder block’s linear layers at batch size one. Separately, Table 5 reports end-to-end Llama-3.1-70B throughput of 49.1 tokens/s for CodeGEMM m1v4g32 versus 5.5 for AQLM 1×16, with mean accuracies of 73.15% and 73.89%, respectively. [PDF page 10](https://papers.nips.cc/paper_files/paper/2025/file/3151e460c41ba67dc55412861184ef35-Paper-Conference.pdf#page=10)

## Limits

The 8.93× throughput comparison uses 2.500 versus 2.055 bits per weight. The paper omits the batch size and sequence length for that comparison.

## What to test

At a common memory budget and accuracy threshold, which decoding batch sizes still favor CodeGEMM over AQLM?
