---
id: "f7de767f699fd06da8bbe2d4"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/e79f686becc55bc5c8174c0d1070c7ed-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training | Collective Communication"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/e79f686becc55bc5c8174c0d1070c7ed-Paper-Conference.pdf"
sha256: "123eda9893426c647cf71e5402ccb3d8ccd8936fda62ba433a00723e8945ea3a"
pages: "26"
design_page: "5"
result_page: "9"
---

# Synergistic Tensor and Pipeline Parallelism

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/e79f686becc55bc5c8174c0d1070c7ed-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/e79f686becc55bc5c8174c0d1070c7ed-Paper-Conference.pdf)

## Bottleneck

Tensor-parallel transformer training stalls when forward computations depend on unfinished all-reduces. Separating activation and weight gradients can reduce pipeline idle time while exposing backward communication that weight computation previously concealed.

## Mechanism

The schedule arranges two virtual stages per device in a V-shaped pipeline. Within each model chunk, it interleaves attention and feedforward computations from a later microbatch’s forward pass with backward computations from an earlier microbatch. Independent work can then proceed while an all-reduce completes. Pairing within the same chunk avoids mismatched computation counts between vision and language stages. When new microbatches run out, the scheduler prioritizes activation gradients needed upstream and defers weight gradients to fill idle intervals as the pipeline drains. [PDF page 5](https://papers.nips.cc/paper_files/paper/2025/file/e79f686becc55bc5c8174c0d1070c7ed-Paper-Conference.pdf#page=5)

## Reported evidence

Table 3 reports 2.87 samples per second for 14.9B Qwen2-VL on 16 NVIDIA A800 GPUs with eight-way tensor parallelism, two pipeline stages and 192 microbatches. Interleaved 1F1B achieved 2.46 and Zero Bubble V achieved 2.49 samples per second. Peak activation memory was 51, 26 and 30 GB, respectively. [PDF page 9](https://papers.nips.cc/paper_files/paper/2025/file/e79f686becc55bc5c8174c0d1070c7ed-Paper-Conference.pdf#page=9)

## Limits

Keeping more microbatches in flight increases activation memory. Offloading depends on host bandwidth, and communication between pipeline stages remains exposed, reducing gains at greater pipeline depths.

## What to test

With a fixed global batch and memory budget, does the schedule still beat Zero Bubble V when each uses its fastest feasible microbatch size?
