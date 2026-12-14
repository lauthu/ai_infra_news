---
id: "fe0f2a9a891cb33d044a9e3e"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1109/HPCA61900.2025.00050"
coverage: "abstract"
venue: "HPCA"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W4409248663"
sha256: "9e682ebeba1651a40af3f4ada4c408ea71db1284c1a95396e2ff5936d5f161ee"
pages: "1"
design_page: "1"
result_page: "1"
---

# EDA: Energy-Efficient Inter-Layer Model Compilation for Edge DNN Inference Acceleration

[HPCA 2025](https://doi.org/10.1109/HPCA61900.2025.00050) · [OpenAlex abstract](https://api.openalex.org/works/W4409248663)

## Bottleneck

Keeping intermediate tensors on chip can reduce energy consumption during handheld neural network inference. With limited on-chip memory, scheduling too many successive operators together can increase off-chip transfers.

## Mechanism

EDA splits tensors and partitions the resulting graph into subgraphs. A cost model chooses each subgraph’s traversal depth. The compiler manages shared on-chip memory to avoid exceeding capacity and groups operators to improve arithmetic and memory utilization. [Abstract](https://api.openalex.org/works/W4409248663)

## Reported evidence

Against a neural processing unit with designated memory buffers, EDA reports geometric mean improvements of 2.08× in energy efficiency and 2.39× in performance for edge inference. [Abstract](https://api.openalex.org/works/W4409248663)

## Limits

The abstract omits processor configuration, memory capacities, networks and the energy efficiency metric. The comparison does not isolate the contribution of adaptive traversal depth.

## What to test

At each on-chip memory capacity, does the chosen traversal depth consume less energy per inference than the best fixed depth with identical operator grouping and memory management?
