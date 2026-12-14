---
id: "158e6c6d8ab41e91c1dcb826"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://openreview.net/forum?id=FJFVmeXusW"
coverage: "paper"
venue: "ICLR"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "KV Cache | LLM Serving"
version: "ICLR 2025 proceedings PDF"
evidence_url: "https://proceedings.iclr.cc/paper_files/paper/2025/file/f649556471416b35e60ae0de7c1e3619-Paper-Conference.pdf"
sha256: "200799694546373d1220b0ba59bc577497fcc24e174215f58a58e1fb655ecca4"
pages: "22"
design_page: "5"
result_page: "8"
---

# Not All Heads Matter: A Head-Level KV Cache Compression Method with Integrated Retrieval and Reasoning

[ICLR 2025](https://openreview.net/forum?id=FJFVmeXusW) · [ICLR 2025 proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2025/file/f649556471416b35e60ae0de7c1e3619-Paper-Conference.pdf)

## Bottleneck

Long-context question answering requires retaining evidence under tight cache budgets. Fixed layer quotas restrict how much evidence individual heads can preserve, while exact-copy retrieval scores overlook heads that distinguish a correct answer from a plausible distractor.

## Mechanism

HeadKV-R2 estimates head importance using questions where a contextual clue determines which of two candidate answers is correct. For an answer of N tokens, it accumulates attention mass assigned to the correct span among each head’s top N positions and averages over decoding steps. At initialization, normalized importance scores distribute a shared cache budget across all layers and heads. Even a head scoring zero retains a basic allocation. During prefill, SnapKV preserves the final eight instruction tokens and pools their attention to rank earlier entries separately for each head. The budgets remain fixed across requests while the selected entries change. [PDF page 5](https://proceedings.iclr.cc/paper_files/paper/2025/file/f649556471416b35e60ae0de7c1e3619-Paper-Conference.pdf#page=5)

## Reported evidence

With Llama-3-8B-Instruct at cache size 128, Table 2 reports a mean of 32.00 F1 points across six LongBench question-answering datasets, versus 31.04 for HeadKV-ER using the same scoring rule on retrieval-only examples. Table 1 reports 28.52 for Ada-SnapKV and 32.90 for FullKV. Hardware and batch size are unspecified. [PDF page 8](https://proceedings.iclr.cc/paper_files/paper/2025/file/f649556471416b35e60ae0de7c1e3619-Paper-Conference.pdf#page=8)

## Limits

The 100 calibration examples per model vary just two questions across five lengths and ten insertion depths. Transfer to unfamiliar reasoning tasks remains uncertain.

## What to test

With frozen head budgets, does HeadKV-R2 still outperform Ada-SnapKV at equal cache capacity when answers require synthesizing evidence from multiple passages?
