---
id: "1ff1eb8204ba4e85cce89945"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1109/HPCA61900.2025.00128"
coverage: "abstract"
venue: "HPCA"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | Other Systems"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W4409248462"
sha256: "b63046a2885463b4370684ef1cb8cf602829bf269a4b2c741526aae5480e1512"
pages: "1"
design_page: "1"
result_page: "1"
---

# Lincoln: Real-Time 50~100B LLM Inference on Consumer Devices with LPDDR-Interfaced, Compute-Enabled Flash Memory

[HPCA 2025](https://doi.org/10.1109/HPCA61900.2025.00128) · [OpenAlex abstract](https://api.openalex.org/works/W4409248462)

## Bottleneck

Consumer devices running 50–100B models must repeatedly fetch weights from flash. Both internal flash bandwidth and the connection to the neural processor restrict prefill and generation performance.

## Mechanism

Lincoln shrinks flash arrays to shorten reads and increase plane parallelism, using 3D hybrid bonding to limit density loss. Prefill transfers weights through the faster LPDDR interface. Generation combines computation near flash with speculative decoding to exploit internal bandwidth. [Abstract](https://api.openalex.org/works/W4409248462)

## Reported evidence

Against conventional SSD-based systems, Lincoln reports peak speedups of 13.23× for prefill and 254.1× for generation. [Abstract](https://api.openalex.org/works/W4409248462)

## Limits

The abstract supplies no specific device, evaluated model, absolute latency or real-time threshold. The contribution of speculative decoding is unclear.

## What to test

On a 100B model, how does generation latency change as speculative token acceptance falls with near-flash computation held fixed?
