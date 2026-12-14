---
id: "63a0c8e8df13fea188f29ffb"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3830418.3843860"
coverage: "paper"
venue: "SOSP"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving"
version: "arXiv:2609.04288v1 (preprint with the same title as the venue paper)"
evidence_url: "https://arxiv.org/pdf/2609.04288v1"
sha256: "259527a8494508d437864efe0b7b2cd5ec413b90024451074340f9d371063b97"
pages: "15"
design_page: "7"
result_page: "10"
---

# Scalable Context Orchestration for Serving LLMs Over Voice

[SOSP 2026](https://doi.org/10.1145/3830418.3843860) · [arXiv:2609.04288v1 (preprint with the same title as the venue paper)](https://arxiv.org/pdf/2609.04288v1)

## Bottleneck

Reprocessing growing voice histories makes cumulative session cost quadratic, while compressing older exchanges can erase constraints needed later. Packet loss can also mimic silence, causing premature replies that contaminate subsequent context.

## Mechanism

llmovoice stores completed exchanges as pages linked into topic threads. It retrieves relevant threads, falls back to individual pages when none match and deduplicates shared pages. It retains current audio while progressively replacing less relevant historical audio with transcripts, summaries or omission until the context fits. The serving model considers this history alongside speaking rate and packet-loss telemetry to propose controls that the runtime validates. If speech resumes during a deferred response, the runtime cancels the pending reply and answers the combined utterance once. [PDF page 7](https://arxiv.org/pdf/2609.04288v1#page=7)

## Reported evidence

Using gpt-realtime-mini on 138 MSP-PODCAST queries, Table 2 reports $0.005634 per turn versus $0.140198 for OpenAI Realtime with full history, a 24.9-fold reduction. GPT-4o judged answer quality at 88.7% of that baseline. On ICASSP packet-loss traces, Table 1 reports false interruptions on 0.9% versus 46.0% for Fixed-500, with median endpoint response latency rising from 1,286.1 to 1,830.7 ms. Hardware is unspecified. [PDF page 10](https://arxiv.org/pdf/2609.04288v1#page=10)

## Limits

The authors report a 14.6% transcript-to-summary failure rate involving incorrect answers where the selected summary omitted a necessary fact available in the transcript.

## What to test

Can callers resume earlier tasks during hour-long sessions with intermittent packet loss without repeating constraints or exceeding the application’s response deadline?
