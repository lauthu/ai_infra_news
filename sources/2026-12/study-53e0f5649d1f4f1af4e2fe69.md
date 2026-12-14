---
id: "53e0f5649d1f4f1af4e2fe69"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/nsdi25/presentation/yang"
coverage: "paper"
venue: "NSDI"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems"
version: "NSDI 2025 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/nsdi25-yang.pdf"
sha256: "6d835dea8e8edc98a5acf21514955965da463f045df884a1bba349f85cec9b91"
pages: "18"
design_page: "7"
result_page: "12"
---

# GPU-Disaggregated Serving for Deep Learning Recommendation Models at Scale

[NSDI 2025](https://www.usenix.org/conference/nsdi25/presentation/yang) · [NSDI 2025 proceedings PDF](https://www.usenix.org/system/files/nsdi25-yang.pdf)

## Bottleneck

Embedding lookups exhaust CPU cores and host memory on multi-GPU training servers borrowed for recommendation inference, leaving GPUs stranded. Separating sparse and dense computation allows independent provisioning but adds network transfers to requests with tight latency budgets.

## Mechanism

Prism partitions the optimized static graph by starting at matrix multiplication and attention operators and traversing dependencies in both directions until it reaches CPU-intensive operators. It caches constant results on the GPU node and sends a common source tensor when its derivatives would require more bytes. A fused operator bundles tensors for remote execution over RDMA. The scheduler favors nodes under the same access switch. When many senders converge on one GPU node, the receiver limits concurrent transfers and orders delayed requests by their latest feasible transmission start time. [PDF page 7](https://www.usenix.org/system/files/nsdi25-yang.pdf#page=7)

## Reported evidence

Section 5.3 and Figure 17 report 5–9× the monolithic production baseline’s goodput per eight-A100 server under a 25 ms latency limit. For Model-XS, GPU partitioning enabled up to 24 GPU-side instances versus two monolithic instances, yielding 9× goodput. Separately, the Figure 19 placement simulation reduced fragmented CPU cores by 53% and fragmented GPUs by 27%. [PDF page 12](https://www.usenix.org/system/files/nsdi25-yang.pdf#page=12)

## Limits

The per-server gain relies on additional CPU nodes. With requests executed sequentially, disaggregation increased average latency by 10–38%.

## What to test

With equal total CPU, memory and GPU resources, does Prism sustain higher goodput within 25 ms during promotion traffic with competing network workloads?
