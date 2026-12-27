---
id: "gpu-kernels"
---

# When does a kernel improvement reach the application?

## Evidence by date

- **2026-11-12.** MegaOps measures the opportunity for inter-kernel overlap at tile granularity. In the eight-H100 prefill study, the speedup over vLLM ranged from 1.01 to 1.48 times across configurations. [Source note](../sources/2026-11/2026-11-12-f5428ab87f76476f964904ed-9b3f6afd.md) · [Original source](https://arxiv.org/abs/2611.16248v1)

- **2026-12-03.** SiblingAttention assigns prefill and decode to different warpgroups within one multiprocessor. Its comparison with POD-Attention isolates a mixed-batch scheduling question. [Source note](../sources/2026-12/2026-12-03-5ae3360f3113cf3fe42d2bd2-bc123f73.md) · [Original source](https://arxiv.org/abs/2612.05716v1)

- **2026-12-12.** The TensorRT-LLM batch attention backend now allocates a contiguous default output and checks storage layouts and scale placement before launching. The release candidate also widens KDA kernel address calculations and changes how the W4A16 MoE tuner times candidates. [Source note](../sources/2026-12/2026-12-12-79a654a893f27f22a5066c14-19462fce.md) · [Original source](https://github.com/flashinfer-ai/flashinfer/releases/tag/v0.7.8rc3)

- **2026-12-12.** The Llama 4 FP8 routing kernel was paying to pad an index array that this path never reads. Removing that work returned a one-token B200 microbenchmark to its earlier timing. The same candidate also restores native SM107 builds of the XQA attention kernel. [Source note](../sources/2026-12/2026-12-12-4a38f755a8a175c2e5097c4a-ac148506.md) · [Original source](https://github.com/flashinfer-ai/flashinfer/releases/tag/v0.7.8rc2)

- **2026-12-16.** The authors withdrew GC-MoE on SM120 on December 11, 2026, citing unresolved questions about their data and results. This entry covers only the authors’ withdrawal notice in arXiv v2. The work targeted overlap between token dispatch and expert computation during MoE decoding. The notice leaves open which comparisons or numerical checks the issues affect and gives no corrected results. [Source note](../sources/2026-12/2026-12-16-edc72ded686cbe7d87d7dede-757b1943.md) · [Original source](https://arxiv.org/abs/2611.16219v2)

- **2026-12-16.** FlashInfer v0.7.8rc4 adds parallel precompilation for sparse MLA decode and revises Blackwell MoE tile scheduling. On a B200, the authors cut cold planning and compilation across 15 batch sizes from 91.5 to 40.7 seconds with one process and 128 heads. In a separate B300 benchmark, the MoE changes delivered a 3.02% geometric mean speedup across 418 cases with simulated parallelism. These tests measure startup work and local operators. Neither measures serving throughput. [Source note](../sources/2026-12/2026-12-16-0885fd178291fa0eb1f15722-39145b1c.md) · [Original source](https://github.com/flashinfer-ai/flashinfer/releases/tag/v0.7.8rc4)

- **2026-12-26.** The Tensor-Core Beamformer library accelerates beamforming computations on GPU tensor cores, achieving over 600 TeraOps/s in 16-bit mode on an AMD MI300X GPU and exceeding 3 PetaOps/s in 1-bit mode on an NVIDIA A100 GPU. [Source note](../sources/2026-12/2026-12-26-1cb62e55e9cbaba2eaa5e706-08d78a1f.md) · [Original source](https://arxiv.org/abs/2505.03269v2)

- **2026-12-27.** The study demonstrates that the choice of programming language fundamentally shapes which implementation decisions large language models make or delegate to compilers. [Source note](../sources/2026-12/2026-12-27-26528c4c01103bf0572d38f2-08d78a1f.md) · [Original source](https://arxiv.org/abs/2612.39995v1)

<!-- end of generated evidence -->

## Reader notes
