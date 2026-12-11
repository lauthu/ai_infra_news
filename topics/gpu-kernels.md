---
id: "gpu-kernels"
---

# When does a kernel improvement reach the application?

## Evidence by date

- **2026-11-12.** MegaOps measures the opportunity for inter-kernel overlap at tile granularity. In the eight-H100 prefill study, the speedup over vLLM ranged from 1.01 to 1.48 times across configurations. [Source note](../sources/2026-11/2026-11-12-f5428ab87f76476f964904ed-9b3f6afd.md) · [Original source](https://arxiv.org/abs/2611.16248v1)

- **2026-12-03.** SiblingAttention assigns prefill and decode to different warpgroups within one multiprocessor. Its comparison with POD-Attention isolates a mixed-batch scheduling question. [Source note](../sources/2026-12/2026-12-03-5ae3360f3113cf3fe42d2bd2-bc123f73.md) · [Original source](https://arxiv.org/abs/2612.05716v1)

<!-- end of generated evidence -->

## Reader notes
