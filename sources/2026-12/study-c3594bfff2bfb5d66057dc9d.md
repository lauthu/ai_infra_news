---
id: "c3594bfff2bfb5d66057dc9d"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.mlsys.org/paper_files/paper/2026/hash/ea0b5818ae9255ee1fb1e3b4442d2ffe-Abstract-Conference.html"
coverage: "paper"
venue: "MLSys"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving"
version: "MLSys 2026 proceedings PDF"
evidence_url: "https://proceedings.mlsys.org/paper_files/paper/2026/file/ea0b5818ae9255ee1fb1e3b4442d2ffe-Paper-Conference.pdf"
sha256: "2ccae6aad61d95af56a37063fb5d8c01e37ef7a171688469ffae5b3550f73426"
pages: "28"
design_page: "8"
result_page: "10"
---

# DriftBench: Measuring and Predicting Infrastructure Drift in LLM Serving Systems

[MLSys 2026](https://proceedings.mlsys.org/paper_files/paper/2026/hash/ea0b5818ae9255ee1fb1e3b4442d2ffe-Abstract-Conference.html) · [MLSys 2026 proceedings PDF](https://proceedings.mlsys.org/paper_files/paper/2026/file/ea0b5818ae9255ee1fb1e3b4442d2ffe-Paper-Conference.pdf)

## Bottleneck

Changing GPU hardware, numerical precision or serving frameworks can alter individual responses despite fixed prompts and model weights. Aggregate accuracy can conceal offsetting improvements and regressions, while exhaustive testing of every deployment combination is expensive.

## Mechanism

DriftBench runs identical prompts with greedy decoding and evaluates paired outputs using workload-specific criteria. It counts correctness changes in both directions. Open-ended chat uses embedding distance because it lacks binary ground truth. The Portability Risk Index trains gradient-boosted trees on aggregate flip rates relative to an H100 FP16 vLLM baseline, incorporating interactions between configuration and workload features. Holding out entire hardware platforms, precisions, frameworks or models tests whether predictions transfer to unseen categories. [PDF page 8](https://proceedings.mlsys.org/paper_files/paper/2026/file/ea0b5818ae9255ee1fb1e3b4442d2ffe-Paper-Conference.pdf#page=8)

## Reported evidence

Table 4 reports that moving Llama-3.1-8B-Instruct from H100 FP16 to B200 FP8 under SGLang changed 124 of 520 AdvBench safety classifications, or 23.85%. There were 65 regressions and 59 improvements, leaving a net increase of 1.15 percentage points in unsafe classifications. Table 2 reports predictive R² of 0.909 for held-out B200 hardware versus 0.479 for held-out SGLang. [PDF page 10](https://proceedings.mlsys.org/paper_files/paper/2026/file/ea0b5818ae9255ee1fb1e3b4442d2ffe-Paper-Conference.pdf#page=10)

## Limits

Scenario A on page 8 reports 2.3% measured drift on 100 safety prompts when moving from H100 to H200 with FP16 and vLLM unchanged. The SGLang comparison in Scenario C changes both hardware and precision, so their individual effects remain unresolved. The automated safety classifier also missed 21 of 142 manually identified unsafe responses.

## What to test

Can independent human review of the same 520 paired responses reproduce the reported 23.85% flip rate and the breakdown into regressions and improvements?
