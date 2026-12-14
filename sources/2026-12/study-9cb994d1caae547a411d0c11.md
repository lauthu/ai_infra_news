---
id: "9cb994d1caae547a411d0c11"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1109/HPCA61900.2025.00113"
coverage: "abstract"
venue: "HPCA"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | KV Cache | Other Systems"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W4409248688"
sha256: "90511caf9ff1a6365812131d38ef40e66bbb8be1626d3d01f1b276473a1b1ca9"
pages: "1"
design_page: "1"
result_page: "1"
---

# InstAttention: In-Storage Attention Offloading for Cost-Effective Long-Context LLM Inference

[HPCA 2025](https://doi.org/10.1109/HPCA61900.2025.00113) · [OpenAlex abstract](https://api.openalex.org/works/W4409248688)

## Bottleneck

Long contexts and large offline inference batches can exhaust GPU memory. Moving the key-value cache to storage saves capacity but makes repeated cache transfers over PCIe a decoding bottleneck.

## Mechanism

InstAttention places both the cache and decoding attention on computational storage drives. A flash-aware attention engine manages cached data using internal drive bandwidth. Direct transfers between the GPU and drives reduce remaining data movement. [Abstract](https://api.openalex.org/works/W4409248688)

## Reported evidence

For long-sequence inference with a 13B model on an NVIDIA A6000, InstAttention reports up to 11.1× the throughput of SSD-based systems including FlexGen. [Abstract](https://api.openalex.org/works/W4409248688)

## Limits

The abstract omits sequence lengths, batch sizes, drive counts and the configuration responsible for the peak gain.

## What to test

At fixed batch size and drive count, at what context length does InstAttention begin outperforming FlexGen in tokens per second?
