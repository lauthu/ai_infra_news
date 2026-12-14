---
id: "5fc20298cfd7ba515ec5222d"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3676642.3736399"
coverage: "abstract"
venue: "ASPLOS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training"
version: "Contest report · OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W4413014953"
sha256: "baef511d163586dd199c71214bf16ddce075bc6c00bc327e0cee4563ca9f1518"
pages: "1"
design_page: "1"
result_page: "1"
---

# The ASPLOS 2025 / EuroSys 2025 Contest on Intra-Operator Parallelism for Distributed Deep Learning

[ASPLOS 2025](https://doi.org/10.1145/3676642.3736399) · [Contest report · OpenAlex abstract](https://api.openalex.org/works/W4413014953)

## Bottleneck

A compiler must choose how to partition individual neural network operations across interconnected accelerators. Multiple parallelization choices per instruction create a combinatorial search over model partitions.

## Mechanism

The contest solicited algorithms for selecting intra-operator parallelism strategies. The retrospective presents the problem formulation, describes a new benchmark suite and examines the quality of submitted solutions. [Abstract](https://api.openalex.org/works/W4413014953)

## Reported evidence

The abstract identifies the benchmark suite and assessment of submissions as contributions. It provides no winning strategy, submission scores, accelerator configurations or measured performance comparisons. [Abstract](https://api.openalex.org/works/W4413014953)

## Limits

The scoring objective and benchmark workloads are unspecified, leaving the relationship between contest performance and actual distributed execution time unclear.

## What to test

How closely do submission rankings track measured execution times for the same models on a fixed accelerator cluster?
