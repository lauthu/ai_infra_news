---
id: "distributed-training"
---

# Where does communication limit parallel workloads?

## Evidence by date

- **2026-12-11.** NCCL 2.32 adds a startup bandwidth check for NIC paths. An operator can also query the running job through RAS to compare configurations across ranks. [Source note](../sources/2026-12/2026-12-11-7ef6d4e6a23f3948f63dc942-2cd8b46c.md) · [Original source](https://developer.nvidia.com/blog/solve-nccl-communication-issues-faster-with-runtime-diagnostics/)

- **2026-12-10.** OLMoE-7B exposed contention between asynchronous checkpoint copies and all-to-all communication. Changing the checkpoint interval from every iteration to every five iterations reduced measured overhead from 23% to 0.6%. [Source note](../sources/2026-12/2026-12-10-b7661ba904b120237a7025f7-84b34b5f.md) · [Original source](https://arxiv.org/abs/2612.15803v1)

- **2026-12-19.** One late GPU can keep an entire tensor-parallel group waiting. Ho and Zhao let early ranks gather data among themselves, then leave one GPU to send the missing slices to the straggler. On four H100s with sequence parallelism enabled and tensor-parallel communication overlap (TPO) disabled, the authors report an average 8.4% gain over a symmetric ring, peaking at 10.2% at hidden size 8192. They timed transformer blocks in short runs screened for stragglers. The study gives no speedup estimate for a full training run or a balanced workload. [Source note](../sources/2026-12/2026-12-19-27b393928744872ae8e7b332-f55c2118.md) · [Original source](https://arxiv.org/abs/2612.27662v1)

<!-- end of generated evidence -->

## Reader notes
