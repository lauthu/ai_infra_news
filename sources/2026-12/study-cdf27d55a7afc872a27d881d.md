---
id: "cdf27d55a7afc872a27d881d"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/osdi26/presentation/sang"
coverage: "paper"
venue: "OSDI"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems"
version: "OSDI 2026 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/osdi26-sang.pdf"
sha256: "2ed9d8f359b54064759326cba48eefd24f7c54bd0c5a77c80725c5649b661f75"
pages: "17"
design_page: "9"
result_page: "12"
---

# Unleash All Cores: Asymmetry-Aware Scalable DNN Inference on Mobile CPUs

[OSDI 2026](https://www.usenix.org/conference/osdi26/presentation/sang) · [OSDI 2026 proceedings PDF](https://www.usenix.org/system/files/osdi26-sang.pdf)

## Bottleneck

Adding LITTLE cores can slow mobile neural network inference because faster threads wait at operator barriers for slower or preempted threads. Smaller tasks reduce these stalls but increase queue access costs. Different core clusters also favor different implementations of the same operator.

## Mechanism

SANI uses a cost model fitted offline to select a kernel for each operator and CPU cluster. It defines common output blocks using the least common multiple of the kernels’ tile dimensions and distributes them across cluster-specific queues. After each round, completion times determine which threads merge adjacent workloads and which split their next workload. When a queue empties, work can migrate from another cluster. A precomputed index map translates the workload into the destination kernel’s layout while preserving its output region. Small workloads skip conversion. [PDF page 9](https://www.usenix.org/system/files/osdi26-sang.pdf#page=9)

## Reported evidence

Figure 13 reports that for FP32 ShuffleNet inference on a Google Pixel 9 using four big cores and one LITTLE core, SANI reduced end-to-end latency by 19.3% against native Arm Compute Library and 15.3% against the latency-first AsyMo implementation ported to that library. [PDF page 12](https://www.usenix.org/system/files/osdi26-sang.pdf#page=12)

## Limits

The split routine in Figure 8 uses integer division and shows no handling for leftover elements when the selected dimension is indivisible by the thread count. The implementation’s treatment of this case is unclear.

## What to test

When splitting and migration coincide on odd-sized feature maps, does SANI compute every output element exactly once and match native inference within floating-point tolerance?
