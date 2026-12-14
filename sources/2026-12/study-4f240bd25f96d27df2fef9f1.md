---
id: "4f240bd25f96d27df2fef9f1"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1109/HPCA68181.2026.11408577"
coverage: "abstract"
venue: "HPCA"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | Other Systems"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W7133551067"
sha256: "5743f0aa313813143a232bc2a52ec1354c71e84315001bce5c5ad803df93cef1"
pages: "1"
design_page: "1"
result_page: "1"
---

# LiLo: Harnessing the on-Chip Accelerators in Intel CPUs for Compressed LLM Inference Acceleration

[HPCA 2026](https://doi.org/10.1109/HPCA68181.2026.11408577) · [OpenAlex abstract](https://api.openalex.org/works/W7133551067)

## Bottleneck

Models with hundreds of billions of parameters can exceed CPU server memory. Fetching weights from storage on demand exposes inference to high access latency and limited storage bandwidth.

## Mechanism

LiLo stores compressed parameters and uses Intel’s In-memory Analytics Accelerator to decompress them on demand. It coordinates decompression with vector and matrix computation to overlap the work. Selective compression reduces decompression overhead for mixture-of-experts models. [Abstract](https://api.openalex.org/works/W7133551067)

## Reported evidence

Under Intel CPU memory constraints, LiLo reduces inference latency by factors of up to 4.9× for Llama3-405B and 4.3× for DeepSeekR1 against uncompressed storage offloading. Selective compression separately reduces decompression overhead by up to 1.9×. [Abstract](https://api.openalex.org/works/W7133551067)

## Limits

The abstract omits the processor model, memory budget, storage configuration and compression selection criteria. These conditions affect whether reduced storage traffic compensates for decompression.

## What to test

At fixed batch size and storage bandwidth, how does the latency advantage change as more model parameters fit in memory?
