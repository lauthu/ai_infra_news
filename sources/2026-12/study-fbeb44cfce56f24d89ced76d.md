---
id: "fbeb44cfce56f24d89ced76d"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.iclr.cc/paper_files/paper/2026/hash/992ac52bd51cb3db6a64e35da8b3ce19-Abstract-Conference.html"
coverage: "paper"
venue: "ICLR"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training | Collective Communication"
version: "ICLR 2026 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2026/file/992ac52bd51cb3db6a64e35da8b3ce19-Paper-Conference.pdf"
sha256: "2392a99f78744cab8c7e03fe1b22a52e9b2f385f88da83a9ff2397ab088296f1"
pages: "13"
design_page: "6"
result_page: "8"
---

# AutoSP: Unlocking Long-Context LLM Training Via Compiler-Based Sequence Parallelism

[ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/hash/992ac52bd51cb3db6a64e35da8b3ce19-Abstract-Conference.html) · [ICLR 2026 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2026/file/992ac52bd51cb3db6a64e35da8b3ce19-Paper-Conference.pdf)

## Bottleneck

Long-context training exhausts GPU memory through growing activations. Sequence parallelism distributes those activations but requires careful layout changes around attention. Conventional checkpointing can retain unnecessarily large tensors or repeat communication during backpropagation.

## Mechanism

AutoSP inspects the high-level PyTorch graph before lowering obscures attention boundaries and tensor dimensions. It infers batch, sequence and head sizes, resizes intermediate buffers and recalculates explicit indexing. An all-to-all exchange converts local sequence shards into full sequences with fewer heads for attention. A second exchange restores sequence sharding for subsequent tokenwise operations. The checkpointing pass then modifies the joint forward and backward graph used by PyTorch’s minimum-cut solver. It relaxes restrictions on recomputing matrix multiplications outside attention. Their share of total arithmetic decreases as context grows because attention scales quadratically with sequence length, making recomputation increasingly attractive. [PDF page 6](https://proceedings.iclr.cc/paper_files/paper/2026/file/992ac52bd51cb3db6a64e35da8b3ce19-Paper-Conference.pdf#page=6)

## Reported evidence

Figures 7 and 8 report that on two 64 GB AMD MI250 GPUs, AutoSP increased maximum trainable sequence length over compiled DeepSpeed-Ulysses by 2× for Llama-3.2 1B and 2.5× for 3B. At lengths both implementations supported, relative training speeds were 0.97× and 0.87×, respectively. Iteration measurements averaged 100 training steps. [PDF page 8](https://proceedings.iclr.cc/paper_files/paper/2026/file/992ac52bd51cb3db6a64e35da8b3ce19-Paper-Conference.pdf#page=8)

## Limits

The compiler relies on manually curated operator sets. Unfamiliar attention implementations or indexing patterns may require additional transformation rules.

## What to test

On a new transformer architecture, does AutoSP reproduce unsharded gradients while extending the maximum context at an acceptable iteration cost?
