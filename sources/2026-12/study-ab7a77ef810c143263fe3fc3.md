---
id: "ab7a77ef810c143263fe3fc3"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://sc26.supercomputing.org/proceedings/papers/paper_pages/pap201.html"
coverage: "paper"
venue: "SC"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel"
version: "SC 2026 IEEE Computer Society proceedings PDF"
evidence_url: "https://www.computer.org/csdl/pds/api/csdl/proceedings/download-article/2lkuB2Lopa0/pdf"
sha256: "32389f94e1fb0832c6b694e855efea35cecbb2f92447ee2479ac0d4e0217c20c"
pages: "18"
design_page: "5"
result_page: "10"
---

# Towards High-Performance Sparse Graph Attention on Dense Tensor Core Units

[SC 2026](https://sc26.supercomputing.org/proceedings/papers/paper_pages/pap201.html) · [SC 2026 IEEE Computer Society proceedings PDF](https://www.computer.org/csdl/pds/api/csdl/proceedings/download-article/2lkuB2Lopa0/pdf)

## Bottleneck

Sparse graph attention moves intermediate edge scores and probabilities between kernels. Compacting irregular neighborhoods improves Tensor Core utilization but disrupts the column layout needed for gradient reductions. Highly connected nodes also leave a few thread blocks dominating execution time.

## Mechanism

SpG-Attention compacts neighborhoods into Tensor Core tiles while retaining original node indices and edge masks. A fused kernel gathers keys and values, prefetches subsequent tile metadata and passes intermediate fragments through registers. Online softmax rescales accumulated contributions whenever the row maximum increases. For unusually long windows, separate blocks write partial outputs and log normalizers into disjoint buffers for a subsequent merge. Backward execution chooses between row partitioning, which keeps query gradients local and updates key and value gradients atomically, and column partitioning, which reverses those roles. [PDF page 5](https://www.computer.org/csdl/pds/api/csdl/proceedings/download-article/2lkuB2Lopa0/pdf#page=5)

## Reported evidence

Figure 12 reports an average 2.15× end-to-end training speedup over FlashSparse on an 80 GB NVIDIA A800 for a 10-layer Graph Transformer with hidden dimension 64 over 200 epochs. Figure 13 separately reports a 7.94× backward-pass speedup over FlashSparse. Both figures omit Products because most baselines exhausted memory. [PDF page 10](https://www.computer.org/csdl/pds/api/csdl/proceedings/download-article/2lkuB2Lopa0/pdf#page=10)

## Limits

Reported timings exclude format preprocessing. Optional kernel tuning costs the equivalent of 8.82 training epochs on average, weakening its appeal for frequently changing graphs.

## What to test

How many epochs per graph snapshot are needed for dynamic tuning to beat heuristic selection in total elapsed time, including conversion and profiling?
