---
id: "8920a05baa1fe41b5623aa8f"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3767295.3769392"
coverage: "abstract"
venue: "EuroSys"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel | LLM Serving"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W7155540780"
sha256: "8aa18730905cd273f4e78e06763a2490ba5236fa08786dbba60093fb40061c92"
pages: "1"
design_page: "1"
result_page: "1"
---

# Automated End-to-End Model Serving with Cooperative Compilation and Scheduling

[EuroSys 2026](https://doi.org/10.1145/3767295.3769392) · [OpenAlex abstract](https://api.openalex.org/works/W7155540780)

## Bottleneck

Using whole operators as compilation and scheduling units limits GPU utilization when generated kernels fit the hardware poorly or leave too few scheduling choices at runtime.

## Mechanism

Infera compiles multiple kernel variants ahead of execution. Its runtime scheduler then chooses among those variants according to current execution conditions, linking compilation decisions to the work the server must schedule. [Abstract](https://api.openalex.org/works/W7155540780)

## Reported evidence

The abstract reports at least 1.6× the inference throughput of competing model serving systems. It supplies no baseline names, GPU models, workloads or batch sizes. [Abstract](https://api.openalex.org/works/W7155540780)

## Limits

The abstract does not explain how variants differ, which runtime signals guide selection or how much scheduling costs. The contribution of dynamic selection remains unclear.

## What to test

With identical compiled variants and a fixed tail latency target, does dynamic selection outperform the best static choice as batch sizes change?
