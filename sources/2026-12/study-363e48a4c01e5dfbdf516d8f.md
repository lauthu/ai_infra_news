---
id: "363e48a4c01e5dfbdf516d8f"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3696443.3708956"
coverage: "paper"
venue: "CGO"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Other Systems | GPU Kernel"
version: "Public repository copy"
evidence_url: "https://www.pure.ed.ac.uk/ws/portalfiles/portal/493345271/BrauckmannEtalCGO2025TENSORIZEFastSynthesisofTensorPrograms.pdf"
sha256: "371cb44b70d1087b1eacdef1db08eb3b3438cf01d56eb45781941ee98ee6d4db"
pages: "17"
design_page: "8"
result_page: "10"
---

# Tensorize: Fast Synthesis of Tensor Programs from Legacy Code using Symbolic Tracing, Sketching and Solving

[CGO 2025](https://doi.org/10.1145/3696443.3708956) · [Public repository copy](https://www.pure.ed.ac.uk/ws/portalfiles/portal/493345271/BrauckmannEtalCGO2025TENSORIZEFastSynthesisofTensorPrograms.pdf)

## Bottleneck

Legacy C and Python loops obscure tensor operations that optimized backends could accelerate. Enumerating equivalent tensor programs becomes exponentially expensive as the target grows, while matching concrete input and output examples cannot establish equivalence across inputs.

## Mechanism

Tensorize translates eligible loops into affine MLIR and symbolically executes them to obtain an algebraic specification. It enumerates short programs from the target grammar, rejects invalid candidates and replaces selected operands with symbolic placeholders. The solver finds expressions that fill those placeholders while preserving equality with the specification. It ranks alternatives by the number of distinct input symbols and the fraction of unmasked tensor elements remaining. The search recursively synthesizes each missing expression and backtracks to the next candidate if it reaches the depth limit. [PDF page 8](https://www.pure.ed.ac.uk/ws/portalfiles/portal/493345271/BrauckmannEtalCGO2025TENSORIZEFastSynthesisofTensorPrograms.pdf#page=8)

## Reported evidence

In Figure 8, Tensorize lifted 96% of 99 C benchmarks across 11 suites within 60 seconds per program on an AMD Ryzen 9 7950X, versus 76% for MlirSynth and 63% for Tenspiler. Separately, Figure 7 reports an 11.7× geometric mean execution speedup over LLVM-O3 on that CPU using the best available tensor backend. [PDF page 10](https://www.pure.ed.ac.uk/ws/portalfiles/portal/493345271/BrauckmannEtalCGO2025TENSORIZEFastSynthesisofTensorPrograms.pdf#page=10)

## Limits

The equivalence guarantee requires a representative symbolic trace and real arithmetic. Floating-point reductions can produce different results, and two transformer fragments used unsupported program structures.

## What to test

Does the lifted covariance computation meet numerical error tolerances on inputs with large means and small variances across production tensor shapes?
