---
id: "4ba89ade5ddc09deca712559"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/atc25/presentation/wu-ruofan"
coverage: "paper"
venue: "USENIX ATC"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel"
version: "USENIX ATC 2025 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/atc25-wu-ruofan.pdf"
sha256: "a8ff2203aeaec43f8d1f7255c30d19a9408cb1ae1a4b5736b5200db98c54fa7c"
pages: "18"
design_page: "9"
result_page: "13"
---

# PluS: Highly Efficient and Expandable ML Compiler with Pluggable Graph Schedules

[USENIX ATC 2025](https://www.usenix.org/conference/atc25/presentation/wu-ruofan) · [USENIX ATC 2025 proceedings PDF](https://www.usenix.org/system/files/atc25-wu-ruofan.pdf)

## Bottleneck

GPU compilers with embedded fusion rules require compiler changes to adopt new optimizations. Templates tied to exact operator sequences instead require duplicate implementations when small architectural changes, such as removing a bias, preserve the underlying execution schedule.

## Mechanism

PluS represents subgraphs through nested loops recording dimensions, parallelism and selected operations. Starting from a matrix multiplication or reduction, it greedily extends the subgraph and compares its loop structure with expert patterns. A parallel loop can become a reduction loop during extension, but a dependent producer loop requires a separate subsequent loop. PluS saves complete matches and continues through compatible partial matches, reverting to the last complete match when extension fails. The compiler then fills an expert schedule template with the actual tensor accesses, remaining operations and output writes. [PDF page 9](https://www.usenix.org/system/files/atc25-wu-ruofan.pdf#page=9)

## Reported evidence

Section 6.3 reports BERT attention subgraph latency on an NVIDIA A100 PCIe 80 GB at sequence length 128. At batch size 16, PluS used FlashAttention for S1 and took 0.015 ms versus 0.0183 ms with TorchInductor. At batch size 1, ByteTransformer-backed S6 took 0.0077 ms versus 0.0078 ms with TorchInductor. [PDF page 13](https://www.usenix.org/system/files/atc25-wu-ruofan.pdf#page=13)

## Limits

The small S6 difference lacks reported timing dispersion. New loop structures still require expert templates, as demonstrated by T5LayerNorm.

## What to test

Can unchanged templates handle unseen bias and activation variants across sequence lengths while preserving numerical agreement and beating TorchInductor end to end?
