---
id: "distributed-training"
---

# Where does communication limit parallel workloads?

## Evidence by date

- **2026-12-11.** NCCL 2.32 adds a startup bandwidth check for NIC paths. An operator can also query the running job through RAS to compare configurations across ranks. [Source note](../sources/2026-12/2026-12-11-7ef6d4e6a23f3948f63dc942-2cd8b46c.md) · [Original source](https://developer.nvidia.com/blog/solve-nccl-communication-issues-faster-with-runtime-diagnostics/)

- **2026-12-10.** OLMoE-7B exposed contention between asynchronous checkpoint copies and all-to-all communication. Changing the checkpoint interval from every iteration to every five iterations reduced measured overhead from 23% to 0.6%. [Source note](../sources/2026-12/2026-12-10-b7661ba904b120237a7025f7-84b34b5f.md) · [Original source](https://arxiv.org/abs/2612.15803v1)

<!-- end of generated evidence -->

## Reader notes
