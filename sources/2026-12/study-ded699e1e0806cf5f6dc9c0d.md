---
id: "ded699e1e0806cf5f6dc9c0d"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.mlsys.org/paper_files/paper/2026/hash/29416b66c2149872b9d1415a3fd2c5e0-Abstract-Conference.html"
coverage: "paper"
venue: "MLSys"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving | GPU Kernel"
version: "MLSys 2026 proceedings PDF"
evidence_url: "https://proceedings.mlsys.org/paper_files/paper/2026/file/29416b66c2149872b9d1415a3fd2c5e0-Paper-Conference.pdf"
sha256: "08337834871254222d12d78810e1b0f510c36368ce94702f90ffe006e0e68bec"
pages: "19"
design_page: "11"
result_page: "8"
---

# Breaking the Ice: Analyzing Cold Start Latency in vLLM

[MLSys 2026](https://proceedings.mlsys.org/paper_files/paper/2026/hash/29416b66c2149872b9d1415a3fd2c5e0-Abstract-Conference.html) · [MLSys 2026 proceedings PDF](https://proceedings.mlsys.org/paper_files/paper/2026/file/29416b66c2149872b9d1415a3fd2c5e0-Paper-Conference.pdf)

## Bottleneck

Serverless inference workers must initialize quickly during demand spikes. Accelerating checkpoint loading alone may offer little improvement when CPU work dominates startup, making it difficult to predict when additional vLLM workers will become available.

## Mechanism

The study separates engine initialization into framework bootstrapping, tokenizer initialization, model loading, compilation, key-value cache profiling and CUDA graph capture. It fits independent linear regressions for each stage and combines their predictions. Weight loading depends on parameter volume, while compiled graph size approximates the complexity of tracing and loading model operations. Because the first dummy forward pass also triggers compilation, the authors repeat cache profiling with compilation disabled to isolate its intrinsic cost. [PDF page 11](https://proceedings.mlsys.org/paper_files/paper/2026/file/29416b66c2149872b9d1415a3fd2c5e0-Paper-Conference.pdf#page=11)

## Reported evidence

Figure 10 compares vLLM v0.10.1.1 across ten models on AMD EPYC 9354 hosts. The H100 delivered a reported 1.2× CUDA graph capture speedup over the L40S with negligible improvement in overall startup time. In Figure 17, the predictor’s largest error against measured startup times across five held-out models was 2.08 seconds for Llama3-3B. [PDF page 8](https://proceedings.mlsys.org/paper_files/paper/2026/file/29416b66c2149872b9d1415a3fd2c5e0-Paper-Conference.pdf#page=8)

## Limits

The main measurements used cached checkpoints and compiled graphs. The predictor excludes mixture-of-experts models because their cache profiling departs from the linear trend. Remote storage and container retrieval delays remain outside its scope.

## What to test

How accurately does the predictor estimate worker readiness when multiple instances start concurrently with empty compilation caches and shared CPU resources?
