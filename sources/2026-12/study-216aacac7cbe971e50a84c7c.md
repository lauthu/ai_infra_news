---
id: "216aacac7cbe971e50a84c7c"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1109/HPCA61900.2025.00107"
coverage: "abstract"
venue: "HPCA"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel | Other Systems"
version: "OpenAlex abstract"
evidence_url: "https://api.openalex.org/works/W4409248728"
sha256: "e3aa5a9c065a9cf5c2ed280f11c30231bda3c2575d990b3606546909bd81d531"
pages: "1"
design_page: "1"
result_page: "1"
---

# Cooperative Warp Execution in Tensor Core for RISC-V GPGPU

[HPCA 2025](https://doi.org/10.1109/HPCA61900.2025.00107) · [OpenAlex abstract](https://api.openalex.org/works/W4409248728)

## Bottleneck

Increasing tensor core compute capacity does not consistently accelerate matrix multiplication on the Vortex RISC-V GPU. Tensor core utilization depends on its configuration and interactions with the surrounding GPU architecture.

## Mechanism

The authors integrate a tensor core into Vortex and provide intrinsics for generating matrix multiplication kernels. They introduce hardware support for warps to cooperate inside the tensor core, reducing the memory requirements of matrix multiplication. [Abstract](https://api.openalex.org/works/W4409248728)

## Reported evidence

On the Vortex GPU design, cooperative warp execution improves matrix multiplication performance by up to 3× over the baseline tensor core implementation. [Abstract](https://api.openalex.org/works/W4409248728)

## Limits

The abstract does not identify which memory resource is saved, the matrix dimensions or numerical formats tested, or whether results come from simulation or physical hardware.

## What to test

At fixed tensor core capacity and memory bandwidth, which matrix shapes achieve both lower memory use and higher throughput with warp cooperation enabled?
