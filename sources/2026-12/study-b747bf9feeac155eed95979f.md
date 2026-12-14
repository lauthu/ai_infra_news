---
id: "b747bf9feeac155eed95979f"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://sc26.supercomputing.org/proceedings/papers/paper_pages/pap419.html"
coverage: "paper"
venue: "SC"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Collective Communication | Distributed Training"
version: "SC 2026 IEEE Computer Society proceedings PDF"
evidence_url: "https://www.computer.org/csdl/pds/api/csdl/proceedings/download-article/2lkuzWSZwHu/pdf"
sha256: "2b4531a25cf603b0205ce18635589c02efde96cb2c6af0b394bfaccb76726dc0"
pages: "17"
design_page: "6"
result_page: "10"
---

# LRCCL: Rethinking Collective Communication for Long-Haul RDMA Networks

[SC 2026](https://sc26.supercomputing.org/proceedings/papers/paper_pages/pap419.html) · [SC 2026 IEEE Computer Society proceedings PDF](https://www.computer.org/csdl/pds/api/csdl/proceedings/download-article/2lkuzWSZwHu/pdf)

## Bottleneck

On the long-haul ESnet path, negotiating a 1 MB MPI transfer takes about 88 ms against 44 ms for payload delivery. Distributed training repeatedly pays this overhead across dependent collective rounds. Eliminating acknowledgment waits shifts responsibility for reliable delivery into software.

## Mechanism

LRCCL selects existing MPI algorithms according to remote round count, payload growth and timing skew between ranks. Senders issue numbered fragments over unreliable RDMA, complete locally and retain copies for replay. A separate control channel advances the transmission window as receiver buffers become available. Receivers track fragments in a bitmap and deliver only complete messages. If the entire initial window remains unacknowledged through a timeout, the sender probes receiver readiness before retransmitting. Optional Reed–Solomon parity reconstructs missing fragments locally, with selective retransmission when losses exceed repair capacity. [PDF page 6](https://www.computer.org/csdl/pds/api/csdl/proceedings/download-article/2lkuzWSZwHu/pdf#page=6)

## Reported evidence

Figure 9 compares identical 4 MB binomial broadcasts at 16 ranks across four ConnectX-7 nodes on ESnet. LRCCL reduced maximum rank completion time from 614 ms with MPICH over UCX reliable connections to 148 ms, a reported 4.2× speedup. Averaging rank times produced a substantially larger 22.6× speedup because some ranks finish early. [PDF page 10](https://www.computer.org/csdl/pds/api/csdl/proceedings/download-article/2lkuzWSZwHu/pdf#page=10)

## Limits

Controlled loss was injected in software. Larger deployments used emulated network delays, and the language model training proxy simplified computation.

## What to test

Does LRCCL reduce 99th-percentile iteration time during live multisite training with identical collective algorithms and naturally occurring burst loss?
