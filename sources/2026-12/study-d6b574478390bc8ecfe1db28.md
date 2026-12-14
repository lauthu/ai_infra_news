---
id: "d6b574478390bc8ecfe1db28"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3749168"
coverage: "paper"
venue: "SIGMOD"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving"
version: "Public manuscript from an author or institutional website"
evidence_url: "https://cs.nju.edu.cn/tianchen/lunwen/2026/sigmod26-HotPrefix.pdf"
sha256: "8447e417d359623c9cbd6ebc9b06d3a581e823641f4fa7b29aa454c2ded70f32"
pages: "27"
design_page: "14"
result_page: "21"
---

# HotPrefix: Hotness-Aware KV Cache Scheduling for Efficient Prefix Sharing in LLM Inference Systems

[SIGMOD 2026](https://doi.org/10.1145/3749168) · [Public manuscript from an author or institutional website](https://cs.nju.edu.cn/tianchen/lunwen/2026/sigmod26-HotPrefix.pdf)

## Bottleneck

Shuffled few-shot requests reuse long prompt prefixes at uneven intervals. GPU memory cannot hold every prefix, yet reloading evicted keys and values from host memory on demand can take longer than recomputing them during prefill.

## Mechanism

HotPrefix tracks each prefix node’s cumulative access count and resets a periodically decaying clock on reuse. Under memory pressure, it ranks GPU leaves by frequency, recency and token count. An evicted entry reaches host memory only if it clears a frequency threshold and its frequency times clock matches or exceeds the coldest host entry’s score. After prefill, HotPrefix can discard several colder GPU leaves to accommodate one hotter host node. It skips children whose parents face eviction, preserving the prefix path. Transfers overlap decoding because the current batch does not depend on the incoming prefixes. [PDF page 14](https://cs.nju.edu.cn/tianchen/lunwen/2026/sigmod26-HotPrefix.pdf#page=14)

## Reported evidence

On one NVIDIA A6000 with LLaMA-2 13B, HotPrefix completed MMLU and HellaSwag at batch 32 and CEVAL at batch 4 1.65–1.77× faster than SGLang (Figure 14). Compared with offloading every eviction, selective admission reduced transfer time by a factor of 10–65 and accelerated dataset completion by 1.28–3.54× (Figure 13). [PDF page 21](https://cs.nju.edu.cn/tianchen/lunwen/2026/sigmod26-HotPrefix.pdf#page=21)

## Limits

Selective admission lowered the CEVAL hit ratio by 10%. Whole-dataset timings leave the per-request cost of those misses unresolved.

## What to test

Does HotPrefix still beat SGLang on 99th-percentile time to first token when short replies leave little time to hide transfers?
