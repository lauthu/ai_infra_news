---
id: "03a2aa7edfabf3a0742bf94a"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3789240.3822609"
coverage: "abstract"
venue: "SIGCOMM"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems"
version: "HotOptics workshop · OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W7202163919"
sha256: "02ce822aea54a138d897f6a78af47f6e7fb8b11102c469232db40018e500d198"
pages: "1"
design_page: "1"
result_page: "1"
---

# Accelerating Resilient Geo-Distributed LLM Training via Photonic-Computing-Assisted Vandermonde-Orthogonal Multiplexing

[SIGCOMM 2026](https://doi.org/10.1145/3789240.3822609) · [HotOptics workshop · OpenAlex abstract](https://api.openalex.org/works/W7202163919)

## Bottleneck

Optical links between data centers experience unequal signal quality across subcarriers and destinations. Adapting transmission parameters separately for each subcarrier complicates control and transceiver hardware.

## Mechanism

The design spreads each stream over an orthogonal Vandermonde group to produce an effectively flat channel. This avoids separate modulation and coding decisions for every subcarrier. A microring photonic processor performs the matrix transforms optically. [Abstract](https://api.openalex.org/works/W7202163919)

## Reported evidence

The authors report experiments on a 1.44 Tb/s coherent point-to-multipoint platform. That figure describes the experimental platform. The abstract gives no measured throughput gain over conventional adaptive loading. [Abstract](https://api.openalex.org/works/W7202163919)

## Limits

The abstract provides no training measurements or failure experiments to establish the training acceleration and resilience suggested by the title.

## What to test

When signal quality deteriorates on one branch, how does training step time compare with conventional per-subcarrier adaptation at equal optical power?
