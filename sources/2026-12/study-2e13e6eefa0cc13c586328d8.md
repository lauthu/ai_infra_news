---
id: "2e13e6eefa0cc13c586328d8"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://sc26.supercomputing.org/proceedings/papers/paper_pages/pap1104.html"
coverage: "paper"
venue: "SC"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "GPU Kernel"
version: "SC 2026 IEEE Computer Society proceedings PDF"
evidence_url: "https://www.computer.org/csdl/pds/api/csdl/proceedings/download-article/2lkuAtwihRm/pdf"
sha256: "f6498621a78624136aea6330c931ef6ed0f9589c1a944d9b8d3459acfffd988d"
pages: "16"
design_page: "5"
result_page: "8"
---

# Pushing the Limits of Structured Sparse GEMM on Hopper GPUs via Analytical Modeling

[SC 2026](https://sc26.supercomputing.org/proceedings/papers/paper_pages/pap1104.html) · [SC 2026 IEEE Computer Society proceedings PDF](https://www.computer.org/csdl/pds/api/csdl/proceedings/download-article/2lkuAtwihRm/pdf)

## Bottleneck

Hopper matrix multiplication with two nonzeros per four elements must coordinate compressed values, dense tiles and position metadata. A single barrier delays metadata decoding until bulk transfers finish. Larger tiles improve reuse but can leave multiprocessors idle on small problems.

## Mechanism

The tuner rejects configurations exceeding hardware limits and ranks survivors using estimated compute time, memory traffic, L2 reuse, pipeline overhead and tile distribution across multiprocessors. It benchmarks 30 candidates per round and retains the fastest ten. The host pairs rows eight apart and packs metadata in warp lane order. A producer warpgroup transfers operands asynchronously. Separate barriers let consumers decode positions while values arrive, with multiplication gated on data readiness. The three-stage E4M3 kernel releases its buffer between two sparse multiply instructions and permits one outstanding instruction across iterations. [PDF page 5](https://www.computer.org/csdl/pds/api/csdl/proceedings/download-article/2lkuAtwihRm/pdf#page=5)

## Reported evidence

On an NVIDIA H800 PCIe, Figure 7a reports 1,220 versus 891 TFLOPS for E4M3 multiplication at M = 4,096, N = 8,192 and K = 6,144, a 37.0% gain over the faster cuSPARSELt baseline algorithm. At K = 1,024, the kernel fell 12% behind. [PDF page 8](https://www.computer.org/csdl/pds/api/csdl/proceedings/download-article/2lkuAtwihRm/pdf#page=8)

## Limits

Listing 1 releases the buffer before dispatching the second instruction that reads it. The argument about latching operands at dispatch leaves protection of that second read unclear.

## What to test

Under rapid buffer reuse, does early release produce identical outputs to a version that waits for both reads across the application’s matrix shapes?
