---
id: "e9fc5cb124329cf98ac20d70"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1109/ISCA66397.2026.00098"
coverage: "abstract"
venue: "ISCA"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W7172380987"
sha256: "0f466dd3a10ebe6bea44ba33ab0f4b11535b939bbf41d84008d205715b7cacde"
pages: "1"
design_page: "1"
result_page: "1"
---

# Tetris: Efficient Long-context LLM Serving with Chunkwise Dynamic Sequence Parallelism

[ISCA 2026](https://doi.org/10.1109/ISCA66397.2026.00098) · [OpenAlex abstract](https://api.openalex.org/works/W7172380987)

## Bottleneck

Long-context requests need different degrees of sequence parallelism across inference stages. Allocating too many workers to one request can increase latency for others, while changing group sizes leaves fragmented capacity.

## Mechanism

Tetris assigns sequence parallelism separately to token chunks within a request. It regulates group expansion using current load and searches for chunking plans that exploit spare capacity across disaggregated inference stages. [Abstract](https://api.openalex.org/works/W7172380987)

## Reported evidence

At maximum sustainable loads, Tetris reports up to a 4.35× reduction in time to first token. It also reports up to 40.1% lower median time between tokens and up to 45% higher maximum request capacity. [Abstract](https://api.openalex.org/works/W7172380987)

## Limits

The abstract omits hardware, baseline names, request length distributions and whether latency comparisons use identical arrival rates.

## What to test

At a fixed arrival rate, does load-aware expansion reduce short-request tail latency during bursts of long prompts without delaying those prompts?
