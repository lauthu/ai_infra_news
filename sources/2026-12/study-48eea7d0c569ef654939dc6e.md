---
id: "48eea7d0c569ef654939dc6e"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3774934.3786432"
coverage: "abstract"
venue: "PPoPP"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Collective Communication | Distributed Training"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W7125966941"
sha256: "66c961e550b35e80081398ff5e3ba27a323984f176af25d6392c3697f96eb0e4"
pages: "1"
design_page: "1"
result_page: "1"
---

# COCCL: A Collective Communication Library Supporting Easy Integration and Configuration of Customized Compression for Scalable LLM Training

[PPoPP 2026](https://doi.org/10.1145/3774934.3786432) · [OpenAlex abstract](https://api.openalex.org/works/W7125966941)

## Bottleneck

Communication limits scaling when language model training combines data, tensor and pipeline parallelism. Compression can reduce traffic, but computational overhead and error propagation can undermine its benefits.

## Mechanism

COCCL extends NCCL with configurable compression inside communication workflows. Compression-aware collective algorithms address error propagation, while runtime overlap reduces computational overhead. The authors tune compression configurations across the three forms of parallelism. [Abstract](https://api.openalex.org/works/W7125966941)

## Reported evidence

In experiments with GPT and Qwen models of up to 7 billion parameters, the tuned COCCL-3D configuration achieved 1.24× training throughput while maintaining training accuracy. [Abstract](https://api.openalex.org/works/W7125966941)

## Limits

The abstract does not identify the baseline, GPU configuration, accuracy measure or individual model and training scale associated with the reported gain.

## What to test

With identical GPU placement and training data, does COCCL-3D reduce time to a fixed validation loss relative to uncompressed NCCL after including configuration tuning?
