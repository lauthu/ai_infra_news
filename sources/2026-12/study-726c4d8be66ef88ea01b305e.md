---
id: "726c4d8be66ef88ea01b305e"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://doi.org/10.1145/3669940.3707255"
coverage: "paper"
venue: "ASPLOS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Distributed Training | Other Systems"
version: "Public repository copy"
evidence_url: "https://michalfman.github.io/files/PCCheck.pdf"
sha256: "525a5296668db6dce2ddba305271f1f1a341f3a0baac643d8b430b5f063e0d55"
pages: "17"
design_page: "8"
result_page: "11"
---

# PCcheck: Persistent Concurrent Checkpointing for ML

[ASPLOS 2025](https://doi.org/10.1145/3669940.3707255) · [Public repository copy](https://michalfman.github.io/files/PCCheck.pdf)

## Bottleneck

Frequent checkpoints reduce lost training work after preemption, but systems allowing only one outstanding checkpoint stall the GPU when the next snapshot arrives before persistence finishes. Concurrent writes introduce storage contention and risk publishing older training state after newer state.

## Mechanism

PCcheck assigns each snapshot an increasing counter and a free storage slot. GPU copy engines transfer model and optimizer state into host buffers in chunks while multiple CPU threads persist earlier chunks. Buffers become reusable after persistence. The system reserves an extra storage slot to protect the latest valid checkpoint. Once all data and metadata are durable, an atomic pointer update publishes the checkpoint. A late writer relinquishes its slot if a newer checkpoint has already won. Distributed workers report checkpoint identifiers to rank zero before advancing their shared recovery point. [PDF page 8](https://michalfman.github.io/files/PCCheck.pdf#page=8)

## Reported evidence

For OPT-1.3B training on WikiText with one 40 GB A100 and a 1 TB SSD, Figure 8d reports 0.5 iterations/s for PCcheck versus 0.256 for CheckFreq without failures at ten-iteration checkpoint intervals. Figure 9d’s preemption trace simulation yielded 1.77× the goodput despite PCcheck repeating 550 iterations versus CheckFreq’s 257. [PDF page 11](https://michalfman.github.io/files/PCCheck.pdf#page=11)

## Limits

The simulation excludes disk reattachment time. Distributed experiments observed identical checkpoint identifier ordering across workers, leaving divergent completion orders untested.

## What to test

If pipeline stages finish overlapping checkpoints in opposite orders and a worker fails during coordination, can every stage recover the same training iteration?
