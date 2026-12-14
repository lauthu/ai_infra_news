---
id: "1288fcf6fa14abd0b340a14c"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3696443.3708939"
coverage: "paper"
venue: "CGO"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel"
version: "Public repository copy"
evidence_url: "https://jnamaral.github.io/CDOL/papers/GeorgakoudisCGO25.pdf"
sha256: "a75a90e8736b41678b0790e7ae3037a9cf8668ddbe1b9bab9fecc67511d21f8e"
pages: "16"
design_page: "5"
result_page: "6"
---

# Proteus: Portable Runtime Optimization of GPU Kernel Execution with Just-in-Time Compilation

[CGO 2025](https://doi.org/10.1145/3696443.3708939) · [Public repository copy](https://jnamaral.github.io/CDOL/papers/GeorgakoudisCGO25.pdf)

## Bottleneck

Ahead-of-time compilation of GPU kernels cannot always exploit argument values or thread configurations known only at launch. Conservative register allocation and redundant computation can slow scientific workloads, while compiling specialized kernels at runtime risks consuming the execution time saved.

## Mechanism

An LLVM plugin embeds intermediate code for annotated kernels and redirects their launches to Proteus. The runtime looks up compiled binaries using the source module identifier, kernel symbol, selected argument values and launch bounds. Source changes alter the identifier, preventing stale reuse. On a miss, Proteus resolves device globals to the storage shared with statically compiled kernels, substitutes runtime constants and sets the maximum threads per block from the actual launch. LLVM optimizes the specialized code, and Proteus caches the resulting binary in memory and on disk. [PDF page 5](https://jnamaral.github.io/CDOL/papers/GeorgakoudisCGO25.pdf#page=5)

## Reported evidence

Table 2 reports mean end-to-end execution times for the WSM5 weather benchmark on an AMD MI250X. The ahead-of-time compiled program ran in 9.10 seconds, compared with 3.62 seconds for Proteus with a cold persistent cache and 3.25 seconds with a warm cache. Figure 9 separately attributes a 3.03× kernel speedup to combined specialization that eliminated register spills and reduced the instruction count. [PDF page 6](https://jnamaral.github.io/CDOL/papers/GeorgakoudisCGO25.pdf#page=6)

## Limits

The cache has no eviction policy. Workloads with many distinct argument values risk accumulating binaries with little reuse. On NVIDIA V100, SW4CK slowed from 53.20 seconds to 57.22 seconds with a cold cache.

## What to test

How frequently must each specialization recur for execution savings to recover compilation costs on both GPU architectures?
