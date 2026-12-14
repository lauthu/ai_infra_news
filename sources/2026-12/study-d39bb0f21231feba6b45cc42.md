---
id: "d39bb0f21231feba6b45cc42"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.mlsys.org/paper_files/paper/2026/hash/dea9b4b6f55ae611c54065d6fc750755-Abstract-Conference.html"
coverage: "paper"
venue: "MLSys"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems | Collective Communication | LLM Serving"
version: "MLSys 2026 proceedings PDF"
evidence_url: "https://proceedings.mlsys.org/paper_files/paper/2026/file/dea9b4b6f55ae611c54065d6fc750755-Paper-Conference.pdf"
sha256: "18cb1e44d5b0ee99014f2ed5d5c807b736f6dff28a317f3f17a35ef4ab675b2c"
pages: "17"
design_page: "4"
result_page: "10"
---

# fabric-lib: RDMA Point-to-Point Communication for LLM Systems

[MLSys 2026](https://proceedings.mlsys.org/paper_files/paper/2026/hash/dea9b4b6f55ae611c54065d6fc750755-Abstract-Conference.html) · [MLSys 2026 proceedings PDF](https://proceedings.mlsys.org/paper_files/paper/2026/file/dea9b4b6f55ae611c54065d6fc750755-Paper-Conference.pdf)

## Bottleneck

Disaggregated inference, expert routing and weight updates need flexible GPU-to-GPU transfers. Fixed collective membership constrains scaling, while completion protocols that assume ordered delivery cannot transfer directly to Amazon’s Elastic Fabric Adapter.

## Mechanism

A worker per GPU distributes one-sided remote memory writes across network adapters. Each tagged write increments a receiver counter after its payload arrives. Once the expected count is reached, the host signals the GPU. PCIe ordering makes preceding payload writes visible before that signal even when messages arrive out of order. During expert dispatch, senders fill private receiver buffers while exchanging token counts, then place remaining tokens at nonoverlapping offsets in a shared buffer. Combine reuses the routing information for one scatter. [PDF page 4](https://proceedings.mlsys.org/paper_files/paper/2026/file/dea9b4b6f55ae611c54065d6fc750755-Paper-Conference.pdf#page=4)

## Reported evidence

Table 6 measures end-to-end DeepSeek-V3 decoding at batch size 8 with 64-way expert and data parallelism, one draft token and 80% acceptance. On H200 GPUs with EFA, fabric-lib delivered 56.459 tokens/s versus 11.607 for pplx-kernels. On H100 GPUs with ConnectX-7, it delivered 67.666 tokens/s versus 65.785 for DeepEP. [PDF page 10](https://proceedings.mlsys.org/paper_files/paper/2026/file/dea9b4b6f55ae611c54065d6fc750755-Paper-Conference.pdf#page=10)

## Limits

Peers require equal adapter counts per GPU. Host submission cost grows roughly linearly with peer count. At batch size 32 on ConnectX-7, DeepEP narrowly led with 36.253 versus 36.066 tokens/s.

## What to test

Does fabric-lib retain its batch-size-8 advantage over DeepEP when measuring 99th-percentile inter-token latency under skewed expert routing across 64 H100 GPUs?
