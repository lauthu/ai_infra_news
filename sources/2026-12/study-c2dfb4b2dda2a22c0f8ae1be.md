---
id: "c2dfb4b2dda2a22c0f8ae1be"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3725301"
coverage: "paper"
venue: "SIGMOD"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems"
version: "arXiv:2408.14706v5 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2408.14706v5"
sha256: "953ac6b8e1ea033a59b4a3668b194974780502417a5c4e457562d20e940f4124"
pages: "24"
design_page: "11"
result_page: "18"
---

# Galley: Modern Query Optimization for Sparse Tensor Programs

[SIGMOD 2025](https://doi.org/10.1145/3725301) · [arXiv:2408.14706v5 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2408.14706v5)

## Bottleneck

Sparse tensor programs can spend most of their time materializing large intermediates or scanning irrelevant indices. The best aggregation order, storage format and traversal strategy depend on input sparsity and skew, particularly for machine learning over joins and subgraph counting.

## Mechanism

Galley estimates intermediate sizes and arithmetic work using input statistics, including bounds on nonzero counts conditioned on other indices. It searches aggregation orders by extracting the smallest expression needed to eliminate each index and replacing the result with an alias. Algebraic dependencies constrain this search. For example, a square root blocks pushing a sum through it. A greedy plan bounds the cost of subsequent dynamic programming, allowing expensive partial plans to be discarded. The physical optimizer then balances iteration counts against transpose costs, selects formats compatible with the write pattern and chooses which input to traverse while probing the others. Finch compiles the resulting loops. [PDF page 11](https://arxiv.org/pdf/2408.14706v5#page=11)

## Reported evidence

Table 2 reports total execution time for 120 youtube_lite subgraph queries on one AMD EPYC 7443P thread with a warm cache. Galley took 240.24 s with Finch and 1,591.27 s with DuckDB executing its logical plan. DuckDB alone recorded 17,203 s, with 56 queries reaching the 300 s timeout. [PDF page 18](https://arxiv.org/pdf/2408.14706v5#page=18)

## Limits

These totals exclude optimization and compilation. Limited kernel reuse increases compilation overhead, and the optimizer cannot enforce hard memory limits. Uncapped DuckDB execution time is unavailable.

## What to test

Does Galley retain its execution advantage on previously unseen graph queries when compilation, optimization and peak memory consumption are included?
