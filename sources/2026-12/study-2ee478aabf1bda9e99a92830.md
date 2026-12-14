---
id: "2ee478aabf1bda9e99a92830"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3718958.3754352"
coverage: "abstract"
venue: "SIGCOMM"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W4413757087"
sha256: "46662117966cf13e54b9ac291579598facaa559ac0a62421f05dd48e06f73e9c"
pages: "1"
design_page: "1"
result_page: "1"
---

# ByteScale: Communication-Efficient Scaling of LLM Training with a 2048K Context Length on 16384 GPUs

[SIGCOMM 2025](https://doi.org/10.1145/3718958.3754352) · [OpenAlex abstract](https://api.openalex.org/works/W4413757087)

## Bottleneck

Static data and context parallel groups impose redundant communication on short sequences and uneven computational loads when training batches mix widely varying sequence lengths.

## Mechanism

ByteScale unifies partitioning across and within training examples through a dynamic device mesh. Data-aware sharding and dynamic communication eliminate redundant transfers for short sequences. Selective offloading reduces communication costs for long sequences. A scheduler assigns examples according to the parallelism strategy to balance computation. [Abstract](https://api.openalex.org/works/W4413757087)

## Reported evidence

The authors report up to 7.89× better training performance against an unnamed state-of-the-art system. Evaluation covers models with 7B to 141B parameters and contexts of 256K to 2048K on a production cluster with 16,384 GPUs. [Abstract](https://api.openalex.org/works/W4413757087)

## Limits

The abstract omits the GPU model, performance metric, sequence-length distribution and configuration producing the peak improvement. It gives no breakdown of offloading and scheduling costs.

## What to test

How does training throughput compare with a static mesh as sequence-length variability decreases at a fixed token budget?
