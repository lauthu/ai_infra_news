---
id: "2f3c11c86265c2c4b4cc9eb8"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1109/ISCA66397.2026.00185"
coverage: "abstract"
venue: "ISCA"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W7172440228"
sha256: "ac4456c549f98c36f7657ff09b94aba334c6322c1cafff14742df2b98ae91f46"
pages: "1"
design_page: "1"
result_page: "1"
---

# TAGT: An Efficient Graph Transformer Accelerator with Topology-aware Sparsification and Merging

[ISCA 2026](https://doi.org/10.1109/ISCA66397.2026.00185) · [OpenAlex abstract](https://api.openalex.org/works/W7172440228)

## Bottleneck

Global attention in graph Transformers considers every vertex pair, causing computation and intermediate data movement to grow quadratically with graph size.

## Mechanism

TAGT constructs a sparse subgraph that retains local neighborhoods and selected higher-order relationships. This reduces the average attended edge count to O(N log N) for N vertices. A loading and merging engine constructs the subgraph during execution, and a dedicated attention unit processes its edges in parallel. [Abstract](https://api.openalex.org/works/W7172440228)

## Reported evidence

On a Xilinx Alveo U280 FPGA, TAGT achieved average speedups of 175.4× over graph Transformer software on Intel Xeon CPUs and 18.6× over software on NVIDIA A100 GPUs. Average speedups over FlowGNN, MEGA and BingoGCN were 8.2×, 6.9× and 4.7× respectively. [Abstract](https://api.openalex.org/works/W7172440228)

## Limits

The comparisons combine algorithmic approximation with hardware changes. The abstract gives no graph sizes or numerical accuracy losses.

## What to test

On the same FPGA, what end-to-end speedup remains over dense attention at matched accuracy after accounting for subgraph construction?
