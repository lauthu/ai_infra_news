---
id: "d1f2dc1724cd5fba64613c42"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/osdi26/presentation/zheng"
coverage: "paper"
venue: "OSDI"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training | Collective Communication | GPU Kernel"
version: "OSDI 2026 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/osdi26-zheng.pdf"
sha256: "9d5ee870c3574fd83833eb41acd5e1e9bc3179f32bb2e853bc7616c8c8b3948b"
pages: "20"
design_page: "12"
result_page: "14"
---

# SDCs in the Wild: Characterizing and Diagnosing SDC-Defective GPUs in Production LLM Training (Operational Systems)

[OSDI 2026](https://www.usenix.org/conference/osdi26/presentation/zheng) · [OSDI 2026 proceedings PDF](https://www.usenix.org/system/files/osdi26-zheng.pdf)

## Bottleneck

The study of 23 defective GPUs found that corruption could depend on the kernel, precision and input values. During distributed language model training, loss can conceal these errors, while inspecting every intermediate tensor can alter whether they recur and prolong recovery.

## Mechanism

SDCHunter fixes random sequences, kernel choices and collective reduction order during training and replay. After an anomaly, it restores the checkpoint and replays identical production inputs on two replicas formed along the data-parallel dimension. Healthy replicas should produce matching hashes at pipeline boundaries. If they disagree, a third replica on spare healthy machines resolves the ambiguity. Training resumes after the suspect group is removed. Offline comparison against a healthy group then identifies the first divergent tensor and maps its producing kernel to a physical GPU. [PDF page 12](https://www.usenix.org/system/files/osdi26-zheng.pdf#page=12)

## Reported evidence

The evaluation used 50B and 150B models on 128 and 512 GPUs. Under fault injection, Table 6 reports 91% detection coverage, three steps of average delay and 3.9% overhead for SDCHunter, versus 100%, zero steps and over 1,000% overhead for Full Data Dump. The table omits configuration-specific results and GPU models. [PDF page 14](https://www.usenix.org/system/files/osdi26-zheng.pdf#page=14)

## Limits

Identically corrupted replicas defeat consensus. Rare faults may also fail to recur during the bounded replay window.

## What to test

How often can fewer than 100 replay steps isolate the correct group for independently confirmed low-frequency faults without removing healthy groups?
