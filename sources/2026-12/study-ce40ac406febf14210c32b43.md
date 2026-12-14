---
id: "ce40ac406febf14210c32b43"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://openreview.net/forum?id=cJd1BgZ9CS"
coverage: "paper"
venue: "ICLR"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving"
version: "ICLR 2025 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2025/file/b36554b97da741b1c48c9de05c73993e-Paper-Conference.pdf"
sha256: "6cd5047f4e111c321175e607756996fa61126ba4fdd6ffec23a421b0544668bd"
pages: "25"
design_page: "18"
result_page: "8"
---

# Distributed Speculative Inference (DSI): Speculation Parallelism for Provably Faster Lossless Language Model Inference

[ICLR 2025](https://openreview.net/forum?id=cJd1BgZ9CS) · [ICLR 2025 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2025/file/b36554b97da741b1c48c9de05c73993e-Paper-Conference.pdf)

## Bottleneck

Sequential speculative inference blocks drafting during target verification. Slow drafting or frequent rejection can consume more time than the saved target passes recover, increasing generation latency.

## Mechanism

Distributed speculative inference lets a drafter extend unverified prefixes while target replicas check earlier positions concurrently. The current verifier runs on a confirmed prefix. It eliminates mismatching branches and their descendants, retains one matching continuation and promotes that branch’s target thread to verifier. If every draft fails, the target’s own continuation survives. An already completed successor can be checked immediately. Increasing the number of drafts per verification spaces requests farther apart, reducing the required replica count while delaying rejection detection. [PDF page 18](https://proceedings.iclr.cc/paper_files/paper/2025/file/b36554b97da741b1c48c9de05c73993e-Paper-Conference.pdf#page=18)

## Reported evidence

Table 2 reports a simulated 1.92× speedup over sequential speculative inference for 50 HumanEval tokens with Starcoder-15B and Starcoder-168M at 93% estimated acceptance. The thread pool simulated a single node with up to eight GPUs using waits calibrated on one NVIDIA A100 80 GB. Target and drafter latencies after the first token were 20.6 and 6.8 milliseconds respectively. Timing included prefill and decoding. [PDF page 8](https://proceedings.iclr.cc/paper_files/paper/2025/file/b36554b97da741b1c48c9de05c73993e-Paper-Conference.pdf#page=8)

## Limits

The no-slowdown guarantees assume negligible sampling cost, delay-free execution and drafters whose worst latency never exceeds the target’s best. The comparison with sequential speculation holds in expectation. Physical multi-GPU contention remains unmeasured.

## What to test

On eight physical GPUs, does the latency advantage survive clustered rejections and synchronization costs against tuned sequential speculation?
