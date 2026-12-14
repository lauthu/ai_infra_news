---
id: "ba383eb44a3d7001b1a5f86e"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/nsdi25/presentation/khare"
coverage: "paper"
venue: "NSDI"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving"
version: "NSDI 2025 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/nsdi25-khare.pdf"
sha256: "75b1369a7b5491efbf67365a4fbae5c0a39d9e9326f6fd62b80a9a251fc41f20"
pages: "21"
design_page: "8"
result_page: "11"
---

# SuperServe: Fine-Grained Inference Serving for Unpredictable Workloads

[NSDI 2025](https://www.usenix.org/conference/nsdi25/presentation/khare) · [NSDI 2025 proceedings PDF](https://www.usenix.org/system/files/nsdi25-khare.pdf)

## Bottleneck

Bursty image classification and language inference workloads force a fixed model to sacrifice accuracy during quiet periods or miss deadlines during peaks. Keeping multiple variants resident consumes GPU memory, while loading a replacement can take longer than inference itself.

## Mechanism

SuperServe keeps one trained supernetwork resident. SubNetAct selects blocks and slices their shared weights to activate a particular depth and width. For convolutional models, it retrieves separate batch normalization statistics for each subnet because sharing those statistics can sharply reduce accuracy. SlackFit profiles subnet and batch size combinations offline and groups them by latency. When a GPU becomes available, it selects the closest latency bucket below the earliest request deadline’s remaining slack and favors the largest batch within that bucket. Growing queues therefore trigger faster subnets and larger batches. [PDF page 8](https://www.usenix.org/system/files/nsdi25-khare.pdf#page=8)

## Reported evidence

In Figure 9, eight RTX 2080 Ti GPUs served an ImageNet ResNet supernetwork under synthetic bursts with a 36 ms deadline. At 99.99% deadline attainment, SuperServe achieved 4.33% higher mean serving accuracy than the Clipper+ and INFaaS baselines. [PDF page 11](https://www.usenix.org/system/files/nsdi25-khare.pdf#page=11)

## Limits

Serving accuracy averages profiled subnet accuracies over timely requests. This can conceal errors concentrated during bursts. INFaaS also received no accuracy threshold and consequently selected its cheapest model.

## What to test

When difficult images cluster during bursts, does SuperServe deliver more correct predictions within 36 ms than the best fixed Clipper+ configuration?
