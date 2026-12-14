---
id: "ff0a230e70fe24103d1afb3e"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://papers.nips.cc/paper_files/paper/2025/hash/d8bb4be0e26f0d819043d33a945e8c0d-Abstract-Conference.html"
coverage: "paper"
venue: "NeurIPS"
venue_year: "2025"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "Adjacent Research"
version: "NeurIPS 2025 proceedings PDF"
evidence_url: "https://papers.nips.cc/paper_files/paper/2025/file/d8bb4be0e26f0d819043d33a945e8c0d-Paper-Conference.pdf"
sha256: "f55e3bf22d77263507dfb87c2fa817d6b3be977649c615cce6243330180863d4"
pages: "24"
design_page: "5"
result_page: "20"
---

# VTON-VLLM: Aligning Virtual Try-On Models with Human Preferences

[NeurIPS 2025](https://papers.nips.cc/paper_files/paper/2025/hash/d8bb4be0e26f0d819043d33a945e8c0d-Abstract-Conference.html) · [NeurIPS 2025 proceedings PDF](https://papers.nips.cc/paper_files/paper/2025/file/d8bb4be0e26f0d819043d33a945e8c0d-Paper-Conference.pdf)

## Bottleneck

Virtual try-on images can score well on perceptual similarity while distorting lettering, garment shape or clothing boundaries. When a person is paired with a different garment, no ground-truth photograph of the desired result exists to guide correction.

## Mechanism

Fifteen annotators reviewed machine assessments of 40,000 synthesized images. The authors fine-tuned Pixtral-12B on this feedback to assess four garment attributes, boundary artifacts and pose. VTON-VLLM compares the generated image with the reference garment and writes a correction. VRM-Instruct learns from paired low-quality and high-quality examples to inpaint the person half of a composite image while keeping the garment reference fixed. The evaluator reassesses each output and updates the instruction until quality criteria are met or the iteration limit is reached. [PDF page 5](https://papers.nips.cc/paper_files/paper/2025/file/d8bb4be0e26f0d819043d33a945e8c0d-Paper-Conference.pdf#page=5)

## Reported evidence

On 100 challenging VITON-HD pairs with ten OOTDiffusion candidates each, VTON-VLLM achieved a 74.17% human preference win rate against untuned Pixtral-12B for image selection in Appendix A.2. Separately, Table 3 reports that CAT-VTON’s structural similarity rose from 0.870 to 0.885 with VRM-Instruct and to 0.891 with iterative refinement. Hardware and inference latency are unspecified. [PDF page 20](https://papers.nips.cc/paper_files/paper/2025/file/d8bb4be0e26f0d819043d33a945e8c0d-Paper-Conference.pdf#page=20)

## Limits

The same evaluator guides refinement and supplies preference scores. The human selection experiment does not independently establish that additional refinement passes improve user satisfaction.

## What to test

Do blinded reviewers prefer iterative refinement over one pass when held objects obscure unusual garment patterns?
