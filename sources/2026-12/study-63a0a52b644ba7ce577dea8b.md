---
id: "63a0a52b644ba7ce577dea8b"
updated: "2026-12-14T00:00:00+08:00"
published: ""
source: "proceedings"
url: "https://sc26.supercomputing.org/proceedings/papers/paper_pages/pap435.html"
coverage: "paper"
venue: "SC"
venue_year: "2026"
reviewed_on: "2026-12-14"
model: "GPT-6.3 Astra Ultra"
topics: "LLM Serving"
version: "SC 2026 IEEE Computer Society proceedings PDF"
evidence_url: "https://www.computer.org/csdl/pds/api/csdl/proceedings/download-article/2lkuAT4bZFm/pdf"
sha256: "8418c62340d3cda0040a4ef9e70d4d57b57361eabd9163a5a0e5649b2aaa7b2f"
pages: "15"
design_page: "6"
result_page: "10"
---

# Low-Overhead Silent Error Detection for Large Language Model Inference at Scale

[SC 2026](https://sc26.supercomputing.org/proceedings/papers/paper_pages/pap435.html) · [SC 2026 IEEE Computer Society proceedings PDF](https://www.computer.org/csdl/pds/api/csdl/proceedings/download-article/2lkuAT4bZFm/pdf)

## Bottleneck

Transient arithmetic errors during autoregressive inference can change generated answers without triggering alarms. Monitoring every layer adds latency, while fixed activation bounds trade missed corruption against unnecessary recovery when legitimate inputs produce unusually large activations.

## Mechanism

TRACE profiles each layer’s activation range using 500 clean inputs. At each decoding step it divides the squared observed range by the squared reference range plus a small constant to handle zero spread. It retains each layer’s maximum score across generation. Offline trials receive labels according to whether their outputs differ from clean references, allowing harmless faults to count as masked. A random forest ranks layers, and TRACE adds them incrementally until retrained accuracy and recall both exceed 93%. Online monitoring uses only the selected layers and classifies the completed generation. [PDF page 6](https://www.computer.org/csdl/pds/api/csdl/proceedings/download-article/2lkuAT4bZFm/pdf#page=6)

## Reported evidence

On NVIDIA A100 80 GB GPUs, Tables III and IV report that for FP16 Qwen2-7B on GSM8K with two injected bit flips, TRACE detected 96.30% of corruptions with 0.00% false alarms. The 1.25× range baseline detected 98.67% with 79.18% false alarms. Figure 4 reports 0.56% average monitoring overhead versus uninstrumented inference across 15 models. [PDF page 10](https://www.computer.org/csdl/pds/api/csdl/proceedings/download-article/2lkuAT4bZFm/pdf#page=10)

## Limits

Any output difference counts as corruption regardless of meaning. The reported monitoring overhead excludes recovery costs, and classification occurs after generation finishes.

## What to test

Can a service buffering responses until classification meet its 99th-percentile latency target including retries while detecting consequential answer changes on unfamiliar prompts?
