---
id: "04d055669bdadea4bf320cd2"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3830418.3843855"
coverage: "paper"
venue: "SOSP"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | KV Cache"
version: "SOSP 2026 proceedings PDF, title and DOI verified"
evidence_url: "https://cdn.amazon.science/d8/67/af2829954194931426aa7fe5d206/scipub-approval152129-46502414-taming-inference-workloads-at-global-scale-foundation-model-serving-in-amazon-bedrock.pdf"
sha256: "88c1e52bfe4677b87b0059d8d40bd6d41861614ae370129bc6271ede25a5cf30"
pages: "13"
design_page: "4"
result_page: "9"
---

# Taming Inference Workloads at Global Scale: Foundation Model Serving in Amazon Bedrock

[SOSP 2026](https://doi.org/10.1145/3830418.3843855) · [SOSP 2026 proceedings PDF, title and DOI verified](https://cdn.amazon.science/d8/67/af2829954194931426aa7fe5d206/scipub-approval152129-46502414-taming-inference-workloads-at-global-scale-foundation-model-serving-in-amazon-bedrock.pdf)

## Bottleneck

Bedrock must share uneven regional accelerator capacity while enforcing geographic restrictions and common customer quotas. Synchronous quota checks add cross-region latency, streaming output costs emerge progressively, and moving requests can discard reusable prompt prefixes.

## Mechanism

Bedrock assigns each quota to a stable subset of admission instances. One instance checks local request and token allowances, deducts estimated usage and corrects consumption during streaming. Instances reconcile every 2–5 seconds and carry excess consumption forward as debt. Routers use cached regional weights and consistent hashing of prompt prefixes to preserve locality. Globally eligible requests favor regions with spare capacity, protecting workloads with fewer placement options. If a destination cannot meet the permitted queue delay, the router tries another eligible region. [PDF page 4](https://cdn.amazon.science/d8/67/af2829954194931426aa7fe5d206/scipub-approval152129-46502414-taming-inference-workloads-at-global-scale-foundation-model-serving-in-amazon-bedrock.pdf#page=4)

## Reported evidence

Section 7.1 compares admission policies using replayed traffic for 1,000 accounts on production infrastructure. Across three regions, local admission took 1–2 ms median versus approximately 2, 60 and 211 ms with a synchronous global authority. Under sustained overload, both policies finished within 1.1% of quota across the tested topologies. Accelerator hardware is unspecified. [PDF page 9](https://cdn.amazon.science/d8/67/af2829954194931426aa7fe5d206/scipub-approval152129-46502414-taming-inference-workloads-at-global-scale-foundation-model-serving-in-amazon-bedrock.pdf#page=9)

## Limits

Fast admission still permits temporary quota divergence. A declined remote dispatch adds 60–170 ms before retry, and public endpoint measurements cannot distinguish cache eviction from routing-induced misses.

## What to test

After a controlled regional capacity reduction, how do gradual versus immediate routing weight changes affect prefix reuse and 99th-percentile time to first token?
