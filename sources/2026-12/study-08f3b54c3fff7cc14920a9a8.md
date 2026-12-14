---
id: "08f3b54c3fff7cc14920a9a8"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3718958.3750521"
coverage: "paper"
venue: "SIGCOMM"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training | Collective Communication | Other Systems"
version: "Public repository copy"
evidence_url: "https://cs.nju.edu.cn/tianchen/lunwen/2025/sigcomm25-qingkai.pdf"
sha256: "0bd0294be2a53e33916d484fc209fc1b31c562cb387197ee0606584edca00c31"
pages: "17"
design_page: "3"
result_page: "3"
---

# Astral: A Datacenter Infrastructure for Large Language Model Training at Scale

[SIGCOMM 2025](https://doi.org/10.1145/3718958.3750521) · [Public repository copy](https://cs.nju.edu.cn/tianchen/lunwen/2025/sigcomm25-qingkai.pdf)

## Bottleneck

Fluctuating GPU demand forces some training jobs across multiple network pods. Extra switching hops can concentrate traffic on congested paths, particularly during all-to-all exchanges in expert-parallel models. A slowdown at one device can also disrupt an entire job without producing an explicit error.

## Mechanism

Astral gives each GPU a dedicated network adapter whose two ports connect to separate rack switches for redundancy. The second switching tier groups rack switches serving GPUs at the same position across hosts. Each rail can then connect 8K GPUs inside a 64K-GPU pod without traversing the core. The core preserves aggregate bandwidth for communication across rails and pods. Seer forecasts operator timelines from execution dependencies and measured throughput. When communication takes longer than expected, the monitor compares hosts and traces slow flows to individual switch delays and hardware counters. [PDF page 3](https://cs.nju.edu.cn/tianchen/lunwen/2025/sigcomm25-qingkai.pdf#page=3)

## Reported evidence

In Figure 2, distributing a 1K-GPU all-to-all workload across 32 pods reduced throughput by 19% to 37% relative to single-pod placement. Separately, oversubscribing the core reduced collective performance by up to 52% and training performance by up to 3%, as computation hid most communication. The GPU model and message sizes are unspecified. [PDF page 3](https://cs.nju.edu.cn/tianchen/lunwen/2025/sigcomm25-qingkai.pdf#page=3)

## Limits

The reported deployment connects 128K GPUs across two pods. Production scaling to the architectural capacity of 512K GPUs remains unverified.

## What to test

At fixed GPU count and batch size, how does splitting Hunyuan-MoE training across both deployed pods affect exposed communication time and tokens per second?
