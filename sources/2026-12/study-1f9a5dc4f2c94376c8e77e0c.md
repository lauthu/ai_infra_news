---
id: "1f9a5dc4f2c94376c8e77e0c"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3689031.3717469"
coverage: "paper"
venue: "EuroSys"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training"
version: "Public repository copy"
evidence_url: "https://pacman.cs.tsinghua.edu.cn/~cwg/publication/10-1145-3689031-3717469/10-1145-3689031-3717469.pdf"
sha256: "b23fd35d099c1f9f4cf5a70fb842f5357a427bff93538727664e98e65e50012f"
pages: "16"
design_page: "5"
result_page: "13"
---

# MEPipe: Democratizing LLM Training with Memory-Efficient Slice-Level Pipeline Scheduling on Cost-Effective Accelerators

[EuroSys 2025](https://doi.org/10.1145/3689031.3717469) · [Public repository copy](https://pacman.cs.tsinghua.edu.cn/~cwg/publication/10-1145-3689031-3717469/10-1145-3689031-3717469.pdf)

## Bottleneck

Training large language models on RTX 4090 clusters requires limiting activation memory without overwhelming the interconnect. Conventional pipelines retain multiple forward passes, while distributing sequence fragments across workers introduces communication at every attention layer.

## Mechanism

MEPipe divides each sequence into slices and interleaves their forward and backward passes across pipeline stages. Causal attention requires earlier slices' keys and values, and backpropagation for a sample waits until all its slices finish their forward passes. The scheduler limits how many forward passes precede the first backward pass according to available memory. It separates activation gradients from independent weight gradient matrix multiplications, queuing the latter for communication stalls. Memory-constrained stages compute weight gradients promptly to release retained activations. [PDF page 5](https://pacman.cs.tsinghua.edu.cn/~cwg/publication/10-1145-3689031-3717469/10-1145-3689031-3717469.pdf#page=5)

## Reported evidence

For Llama 2 13B with two transformer layers removed and global batch size 128, Table 9 reports 5,852 ms per iteration with MEPipe on 64 RTX 4090 GPUs versus 6,131 ms for the best configuration on 32 A100 GPUs. The A100 schedule is unspecified. At batch size 64, Section 7.5 separately reports a 9.4% improvement over MEPipe with immediate weight gradient computation. [PDF page 13](https://pacman.cs.tsinghua.edu.cn/~cwg/publication/10-1145-3689031-3717469/10-1145-3689031-3717469.pdf#page=13)

## Limits

Finer slices reduce operator efficiency. The abstract reports a maximum speedup of 1.68×, while Section 7.2 reports 1.86×.

## What to test

Does MEPipe retain its iteration-time advantage over tuned DAPPLE at full model depth and longer contexts under the same memory budget?
