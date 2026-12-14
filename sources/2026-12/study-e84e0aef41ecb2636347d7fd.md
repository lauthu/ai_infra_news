---
id: "e84e0aef41ecb2636347d7fd"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://www.usenix.org/conference/nsdi25/presentation/wang-xizheng-simai"
coverage: "paper"
venue: "NSDI"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training | Collective Communication"
version: "NSDI 2025 proceedings PDF"
evidence_url: "https://www.usenix.org/system/files/nsdi25-wang-xizheng-simai.pdf"
sha256: "28ffc435b5be1f5e5e02dae5ce24fca559dc4bc3ed87ac21e161edccfb7ee10f"
pages: "19"
design_page: "5"
result_page: "9"
---

# SimAI: Unifying Architecture Design and Performance Tuning for Large-Scale Large Language Model Training with Scalability and Precision

[NSDI 2025](https://www.usenix.org/conference/nsdi25/presentation/wang-xizheng-simai) · [NSDI 2025 proceedings PDF](https://www.usenix.org/system/files/nsdi25-wang-xizheng-simai.pdf)

## Bottleneck

Predicting distributed language model training time requires capturing how GPU computation overlaps collective communication. Coarse simulations miss network behavior, while detailed simulations can take a day to reproduce a single training iteration on 128 GPUs.

## Mechanism

SimAI runs Megatron or DeepSpeed on one host configured to represent the target cluster and suppresses actual data transfers. It records operations, adds framework-specific dependencies and replays them as discrete events using measured GPU execution times. In Megatron, the feedforward backward pass must wait for both attention backpropagation and AllReduce to finish. A modified NCCL expands collectives into peer transfers using the specified topology. When traffic passes through an intermediate GPU, the simulator represents both legs separately. Each simulated node belongs to one thread, allowing its state to be accessed without global locks. [PDF page 5](https://www.usenix.org/system/files/nsdi25-wang-xizheng-simai.pdf#page=5)

## Reported evidence

Figure 6 reports average intra-host collective bandwidth deviations from hardware of 3.9% for SimAI versus 74.8% for ASTRA-sim on eight-GPU A100 hosts, across messages from 8 MB to 8 GB. On H100 hosts, the corresponding deviations were 2.3% and 51.7%. Figure 9 separately reports training iteration time deviations below 3.9% for SimAI. [PDF page 9](https://www.usenix.org/system/files/nsdi25-wang-xizheng-simai.pdf#page=9)

## Limits

SimAI assumes balanced token routing across experts, which could hide delays caused by overloaded ranks.

## What to test

Does SimAI correctly rank parallel configurations by measured iteration time when token counts vary sharply across experts?
