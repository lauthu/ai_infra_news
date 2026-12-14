---
id: "2683fcadffc1f74fa5d43d08"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/f4fa321568853648f6bac184320a5f84-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/f4fa321568853648f6bac184320a5f84-Paper-Conference.pdf"
sha256: "bbbe9d82c89301d172f1ff86f2eb3621307e91e1c0e062983f18f51926f8249e"
pages: "21"
design_page: "5"
result_page: "8"
---

# DREAM: Drafting with Refined Target Features and Entropy-Adaptive Cross-Attention Fusion for Multimodal Speculative Decoding

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/f4fa321568853648f6bac184320a5f84-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/f4fa321568853648f6bac184320a5f84-Paper-Conference.pdf)

## Bottleneck

Multimodal speculative decoding requires a cheap draft model that preserves enough visual context to predict tokens the target will accept. Processing every image token increases drafting latency, while aggressive compression can increase rejection rates and erase the savings.

## Mechanism

Offline calibration selects the frozen target layer with the lowest average attention entropy for each training example. Its features supervise the first draft block alongside separate losses matching final features and token distributions. At inference, the target processes the complete prompt. The drafter retains all text and the 75% of visual tokens receiving the most attention in the target’s final layer. Draft states query cached target features through cross-attention. Subsequent drafts also attend to preceding draft features. A tree mask separates candidate paths during parallel verification. After rejection, generation resumes from the target’s replacement token. [PDF page 5](https://papers.nips.cc/paper_files/paper/2025/file/f4fa321568853648f6bac184320a5f84-Paper-Conference.pdf#page=5)

## Reported evidence

Table 1 reports results for LLaVA-v1.6-Vicuna-13B on MMT-Bench at temperature zero and batch size one on a single 80 GB NVIDIA A100. Relative to standard autoregressive decoding, DREAM achieved 3.68× speedup in wall-clock time per token versus 2.89× for EAGLE-2. Mean acceptance lengths were 5.58 and 4.05 tokens respectively. [PDF page 8](https://papers.nips.cc/paper_files/paper/2025/file/f4fa321568853648f6bac184320a5f84-Paper-Conference.pdf#page=8)

## Limits

Table 3 shows that retaining only 25% of visual tokens reduced speedup to 2.44× on the same model and benchmark, below 3.53× with full visual input.

## What to test

Does DREAM retain its latency advantage over EAGLE-2 under concurrent requests with mixed image resolutions?
