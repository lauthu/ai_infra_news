---
id: "bfd3925a3cdff5e8e04ccf5a"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://proceedings.mlsys.org/paper_files/paper/2026/hash/096b1019463f34eb241e87cfce8dfe16-Abstract-Conference.html"
coverage: "paper"
venue: "MLSys"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving"
version: "MLSys 2026 proceedings PDF"
evidence_url: "https://proceedings.mlsys.org/paper_files/paper/2026/file/096b1019463f34eb241e87cfce8dfe16-Paper-Conference.pdf"
sha256: "ccf70e8aa286e7b8d2184c7103640d008de8d26b679e3329ae3d972abe2aef86"
pages: "18"
design_page: "5"
result_page: "10"
---

# HELIOS : Adaptive Model And Early-Exit Selection for Efficient LLM Inference Serving

[MLSys 2026](https://proceedings.mlsys.org/paper_files/paper/2026/hash/096b1019463f34eb241e87cfce8dfe16-Abstract-Conference.html) · [MLSys 2026 proceedings PDF](https://proceedings.mlsys.org/paper_files/paper/2026/file/096b1019463f34eb241e87cfce8dfe16-Paper-Conference.pdf)

## Bottleneck

In batched early-exit decoding, one low-confidence token can delay requests that finish at shallower layers. Future tokens may require full-depth attention over preceding tokens, so conventional frameworks retain every layer’s weights and cache, limiting batch size.

## Mechanism

HELIOS profiles exit depths, throughput and perplexity using five requests per candidate model. Different models often exit early on complementary tokens, and deeper layers frequently leave low-confidence predictions unchanged. HELIOS loads the selected model only through a frequently used exit and makes all tokens in a decoding step exit together. Freed memory supports additional requests. More than 50 confidence breaches in 100 consecutive tokens trigger a cost comparison between loading the remaining layers and switching to another partially loaded model. By default, profiles refresh every 150 requests. [PDF page 5](https://proceedings.mlsys.org/paper_files/paper/2026/file/096b1019463f34eb241e87cfce8dfe16-Paper-Conference.pdf#page=5)

## Reported evidence

On ShareGPT, Table 8 reports 138.5 tokens per second at perplexity 1.62 for default HELIOS, versus 98.5 at 1.61 for standalone early-exit OPT-1.3B and 67.2 at 1.58 for OPT-6.7B. The node contained four 40 GB A100 GPUs, with each OPT model using one GPU. Table 8 omits batch size. [PDF page 10](https://proceedings.mlsys.org/paper_files/paper/2026/file/096b1019463f34eb241e87cfce8dfe16-Paper-Conference.pdf#page=10)

## Limits

The paper leaves unclear how newly loaded layers or replacement models obtain historical attention states for ongoing requests. Perplexity measures model confidence and cannot establish answer correctness.

## What to test

When mathematical requests trigger depth changes during generation, does HELIOS preserve exact-answer accuracy and throughput after accounting for any cache reconstruction?
