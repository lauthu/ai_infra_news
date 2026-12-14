---
id: "6523c2ca646cff4bebb2db83"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1109/ISCA66397.2026.00151"
coverage: "abstract"
venue: "ISCA"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems"
version: "Semantic Scholar abstract"
evidence_url: "https://api.semanticscholar.org/graph/v1/paper/DOI:10.1109/ISCA66397.2026.00151?fields=title,externalIds,openAccessPdf,abstract"
sha256: "fdbd29269386dc180338b5ad4ce7a65e4a7090eb28f3b5fb315729cc76679f86"
pages: "1"
design_page: "1"
result_page: "1"
---

# Harmonia: A Unified Hierarchical Scheduling Framework for Sparse Matrix Multiplication

[ISCA 2026](https://doi.org/10.1109/ISCA66397.2026.00151) · [Semantic Scholar abstract](https://api.semanticscholar.org/graph/v1/paper/DOI:10.1109/ISCA66397.2026.00151?fields=title,externalIds,openAccessPdf,abstract)

## Bottleneck

Sparse matrix multiplication accelerators favor particular distributions of nonzero entries. Even configurable accelerators can lose efficiency when a dataflow chosen before execution encounters changing sparsity patterns.

## Mechanism

Harmonia uses an offline model to choose initial tile dimensions and a dataflow. During execution it observes sparsity within tiles and selects a suitable dataflow dynamically. Hardware support for rapid reconfiguration and load balancing enables these changes. [Abstract](https://api.semanticscholar.org/graph/v1/paper/DOI:10.1109/ISCA66397.2026.00151?fields=title,externalIds,openAccessPdf,abstract)

## Reported evidence

Harmonia reports average performance of 1.75× and energy efficiency of 2.47× relative to prior sparse accelerators. The abstract does not identify the comparison designs, matrices or hardware configurations. [Abstract](https://api.semanticscholar.org/graph/v1/paper/DOI:10.1109/ISCA66397.2026.00151?fields=title,externalIds,openAccessPdf,abstract)

## Limits

Without measured switching costs, the evaluation cannot establish how frequently sparsity can change before reconfiguration consumes the savings.

## What to test

On matrices with alternating sparsity patterns, how many consecutive similar tiles are needed for adaptive scheduling to outperform the best fixed dataflow?
