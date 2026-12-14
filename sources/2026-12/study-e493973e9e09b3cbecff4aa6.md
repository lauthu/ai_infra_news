---
id: "e493973e9e09b3cbecff4aa6"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3710848.3710869"
coverage: "abstract"
venue: "PPoPP"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W4408029480"
sha256: "d79e12bd48ec694f41b541899845c82a7713953981e897094b35d91e8a79af65"
pages: "1"
design_page: "1"
result_page: "1"
---

# WeiPipe: Weight Pipeline Parallelism for Communication-Effective Long-Context Large Model Training

[PPoPP 2025](https://doi.org/10.1145/3710848.3710869) · [OpenAlex abstract](https://api.openalex.org/works/W4408029480)

## Bottleneck

Longer contexts increase the volume of activations and activation gradients exchanged between pipeline stages during language model training, making communication increasingly expensive.

## Mechanism

WeiPipe changes the data exchanged between workers. Pipeline workers transmit weights and weight gradients without collective operations. Among four variants, WeiPipe-Interleave prioritizes communication efficiency, while WeiPipe-zero-bubble explores reducing pipeline idle time. [Abstract](https://api.openalex.org/works/W4408029480)

## Reported evidence

On up to 32 GPUs, WeiPipe-Interleave reportedly improved training throughput over existing pipeline parallelism and fully sharded data parallelism. Tests included long-context models with either NVLink or PCIe within clusters and Ethernet between clusters. [Abstract](https://api.openalex.org/works/W4408029480)

## Limits

The abstract gives no throughput values, GPU models or context lengths. It leaves the crossover point between weight and activation communication costs unresolved.

## What to test

At fixed model and batch sizes, at what context length does WeiPipe-Interleave reduce communication volume and increase training tokens per second on each interconnect?
