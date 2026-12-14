---
id: "0cd8d69a668ffd1d2b25f230"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.mlsys.org/paper_files/paper/2026/hash/9c20f16b05f5e5e70fa07e2a4364b80e-Abstract-Conference.html"
coverage: "paper"
venue: "MLSys"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | KV Cache | Collective Communication"
version: "MLSys 2026 proceedings PDF"
evidence_url: "https://proceedings.mlsys.org/paper_files/paper/2026/file/9c20f16b05f5e5e70fa07e2a4364b80e-Paper-Conference.pdf"
sha256: "608c8e81d9da82e5f5a59b55692d08877c42a26ca13a09da961fc18fced17af4"
pages: "16"
design_page: "8"
result_page: "7"
---

# SHIP: SRAM-Based Huge Inference Pipelines for Fast LLM Serving

[MLSys 2026](https://proceedings.mlsys.org/paper_files/paper/2026/hash/9c20f16b05f5e5e70fa07e2a4364b80e-Abstract-Conference.html) · [MLSys 2026 proceedings PDF](https://proceedings.mlsys.org/paper_files/paper/2026/file/9c20f16b05f5e5e70fa07e2a4364b80e-Paper-Conference.pdf)

## Bottleneck

Reading weights and cached keys and values limits small-batch decoding. On-chip SRAM supplies ample bandwidth but has little capacity for long contexts. Spreading inference across many chips introduces collective communication costs and lets short requests stall behind longer ones in the pipeline.

## Mechanism

SHIP distributes layers across synchronous processors and schedules collective transfers as partial results become available. The scheduler divides a fixed batch and context budget into chunks. Runtime masks combine chunks for longer contexts or pack more short requests into the same stage time. Decode takes priority. When cache capacity limits concurrent decodes, prompt tokens sharing cached state fill idle slots. For prefix reuse, the runtime restores matching pages from host memory before processing the unmatched suffix. [PDF page 8](https://proceedings.mlsys.org/paper_files/paper/2026/file/9c20f16b05f5e5e70fa07e2a4364b80e-Paper-Conference.pdf#page=8)

## Reported evidence

Table 2 reports 72,000 GB of host DDR4 versus 69.7 GB of SRAM available after weights for prefix caching on a 72-node gpt-oss-120B deployment. Their respective bandwidths are 18.4 and 10,616 TB/s. Separately, Figure 10 reports lower mean time to first token for 95-stage SHIP than for SGLang 0.5.8 on an eight-GPU B200 DGX across all Qwen3-235B-A22B experiments. Absolute latency values are unavailable in the supplied text. [PDF page 7](https://proceedings.mlsys.org/paper_files/paper/2026/file/9c20f16b05f5e5e70fa07e2a4364b80e-Paper-Conference.pdf#page=7)

## Limits

Long reasoning requests consumed enough compute to restrict prefill chunk sizes and substantially reduce per-user input throughput.

## What to test

At equal provisioned power, which system sustains more requests within both first-token and inter-token latency targets on the reasoning workload?
