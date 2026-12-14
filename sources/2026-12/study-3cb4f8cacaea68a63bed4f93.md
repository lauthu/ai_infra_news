---
id: "3cb4f8cacaea68a63bed4f93"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://openreview.net/forum?id=650J0YFjnV"
coverage: "paper"
venue: "MLSys"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training | Other Systems"
version: "MLSys 2025 proceedings PDF"
evidence_url: "https://proceedings.mlsys.org/paper_files/paper/2025/file/53d3f45797970d323bd8a0d379c525aa-Paper-Conference.pdf"
sha256: "73e64dc63c0236fc61d1984cd4f645b18e6ae98634bd911011df036885f1605d"
pages: "13"
design_page: "5"
result_page: "8"
---

# PipeFill: Using GPUs During Bubbles in Pipeline-parallel LLM Training

[MLSys 2025](https://openreview.net/forum?id=650J0YFjnV) · [MLSys 2025 proceedings PDF](https://proceedings.mlsys.org/paper_files/paper/2025/file/53d3f45797970d323bd8a0d379c525aa-Paper-Conference.pdf)

## Bottleneck

With a fixed global minibatch, adding pipeline replicas reduces the microbatches available to each replica. GPUs spend more time waiting for activations or gradients. Independent jobs could use these gaps, but training retains most device memory and must resume promptly.

## Mechanism

PipeFill inserts explicit instructions at expected pipeline bubbles. During profiling, it doubles an artificial delay until training throughput drops and measures available memory. A scheduler matches pending jobs to devices using these profiles. Each device's executor chooses a batch size and greedily partitions the computation graph in dependency order within successive time and memory budgets. If the next operation cannot fit, execution resumes in a later bubble. The pipeline engine releases unused buffers before signaling the executor, whose separate memory cap isolates allocation failures. [PDF page 5](https://proceedings.mlsys.org/paper_files/paper/2025/file/53d3f45797970d323bd8a0d379c525aa-Paper-Conference.pdf#page=5)

## Reported evidence

Figure 7c reports approximately 7.39 additional TFLOPS per GPU over GPipe training alone when PipeFill targeted 68% of each bubble's duration. Training slowdown stayed below 2%. This physical experiment used a 5B-parameter model across 16 V100 GPUs with mixed training and batch inference jobs. The 40B-model results at 8K GPUs come from simulation. [PDF page 8](https://proceedings.mlsys.org/paper_files/paper/2025/file/53d3f45797970d323bd8a0d379c525aa-Paper-Conference.pdf#page=8)

## Limits

Filling more of each bubble substantially increased training overhead. The hardware experiment used one pipeline replica, leaving timing variability across synchronized replicas untested.

## What to test

Can PipeFill recover comparable throughput while keeping training slowdown below 2% across multiple physical replicas with variable synchronization delays?
