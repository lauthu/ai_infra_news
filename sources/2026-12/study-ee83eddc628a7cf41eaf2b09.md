---
id: "ee83eddc628a7cf41eaf2b09"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.iclr.cc/paper_files/paper/2026/hash/e991e5587c1daa49bbf9a818b3f02f9a-Abstract-Conference.html"
coverage: "paper"
venue: "ICLR"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving"
version: "ICLR 2026 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2026/file/e991e5587c1daa49bbf9a818b3f02f9a-Paper-Conference.pdf"
sha256: "da7d451f0b129954091041133f507708aee46c7bbbbd283b6f448b30bece02e2"
pages: "38"
design_page: "4"
result_page: "8"
---

# Prima.cpp: Fast 30-70B LLM Inference on Heterogeneous and Low-Resource Home Clusters

[ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/hash/e991e5587c1daa49bbf9a818b3f02f9a-Abstract-Conference.html) · [ICLR 2026 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2026/file/e991e5587c1daa49bbf9a818b3f02f9a-Paper-Conference.pdf)

## Bottleneck

Single-request inference on heterogeneous home devices leaves pipeline stages idle, and large models can exceed combined system and GPU memory. Prefetching an entire stage can evict its earliest weights before computation starts, forcing repeated disk reads.

## Mechanism

Prima.cpp circulates activations through devices in layer order over multiple rounds per token. Each device prefetches a small window of memory-mapped weights while peers compute or communicate. GPU weights stay resident. Halda enumerates round counts that divide the layer count and solves an integer program for each device’s window size and CPU/GPU split. It repeatedly updates which devices require disk offloading until their classifications stabilize. A weak device needed to maintain connectivity can remain as a relay without executing layers. [PDF page 4](https://proceedings.iclr.cc/paper_files/paper/2026/file/e991e5587c1daa49bbf9a818b3f02f9a-Paper-Conference.pdf#page=4)

## Reported evidence

In Table 4, Q4K Llama 3-70B took 674 ms per output token on a Wi-Fi cluster comprising an M1 Mac, a 3070 laptop, a 2080 Ti desktop and a Mate 40 Pro. Prima.cpp took 755 ms without prefetching and 20,848 ms with memory-proportional partitioning replacing Halda. Standalone llama.cpp took 10,120 ms on the desktop. [PDF page 8](https://proceedings.iclr.cc/paper_files/paper/2026/file/e991e5587c1daa49bbf9a818b3f02f9a-Paper-Conference.pdf#page=8)

## Limits

Table 4 omits context length. On a separate low-memory testbed, latency remained flat only through roughly 4,000 tokens as longer contexts increased cache pressure and displaced weights.

## What to test

At what context length does 95th-percentile token latency exceed one second while the head device also runs a video call?
