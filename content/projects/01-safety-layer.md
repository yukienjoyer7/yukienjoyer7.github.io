+++
title = "Calibrated Safety Layer for Radiology VLMs"
slug = "safety-layer"
description = "Teaching a radiology VLM which expert model to call, and when to abstain on mismatched queries."
weight = 1

[extra]
num = "01"
short_title = "Safety Layer"
meta = "Medical Multimodal AI, GEMASTIK XIX Scientific Paper Finalist"
index_meta = "Medical Multimodal AI, GEMASTIK XIX Finalist"
question = "Can a radiology VLM know which expert model to call, and when to call none at all?"
thumb = "assets/projects/safety-layer.webp"
thumb_alt = "Calibrated Safety Layer for Radiology VLMs paper preview"
stack = [{ name = "Python", icon = "python" }, { name = "PyTorch", icon = "pytorch" }, { name = "BioMedCLIP" }]
+++

**Role:** Second author (with Nafis Naufal Rahman, Husein Sidharta Muhammad, and Novanto Yudistira, Universitas Brawijaya). I built the BioMedCLIP + MLP safety router and designed the in-distribution, held-out, paraphrase, and cross-modal mismatch evaluation suite.

## I. Why Routing Fails in Radiology VLMs

NVIDIA and MONAI's **VILA-M3** pairs a medical vision-language model with specialist expert models: **BRATS** (SegResNet for brain MRI tumor segmentation), **VISTA3D** (127-organ CT segmentation), and **ExpertTXRV** (TorchXRayVision for chest X-ray classification).

The catch is how VILA-M3 decides which expert to call. It injects `MODEL_CARDS` into the prompt and relies on the LLM to emit special tokens like `<BRATS()>` or `<VISTA3D(hepatic tumor)>`, which a regex parses out of free-form text. When that dispatch goes wrong, such as invoking a brain-tumor segmenter on an abdominal CT, the system still produces a clean, technically valid mask that is clinically meaningless.

On our 200-sample empirical audit of VILA-M3's baseline routing:

- Overall routing accuracy was only **73%**, dropping to **36%** on chest X-ray (CXR) queries.
- **16 out of 50** generic queries triggered hallucinated expert dispatches (`N4 = 16`).
- Three structural failure modes appeared repeatedly: (1) the strict single-`<...>` regex rule silently disabled routing whenever stray angle brackets appeared in the response; (2) hallucinated arguments (e.g., `"liver"` instead of `"hepatic tumor"`) crashed with `ValueError`; and (3) the generative decoder exposed no calibrated confidence signal to abstain on incompatible image-query pairs.

## II. Architecture: Decoupling Safety from Generation

Instead of asking a generative VLM to self-police its tool calls, we interposed a lightweight multimodal classifier **before** generation:

<div class="pipeline">image + query -> frozen BioMedCLIP -> 263K-param MLP -> temperature-scaled gate (tau) -> expert (BRATS / VISTA3D / CXR) or ABSTAIN</div>

- **Joint embeddings:** Frozen BioMedCLIP extracts both image and query representations, feeding a compact MLP (**263K parameters**, **23.7 ms** per query).
- **Confidence-gated abstention:** Post-hoc temperature scaling calibrates the router's probabilities. If `max(p) >= tau`, the compatible expert is called and VILA-M3 synthesizes the result; if `max(p) < tau`, the system abstains from calling any expert and answers directly.
- **Hard-negative training:** We constructed cross-modal mismatch pairs (e.g., asking a chest X-ray question on a brain MRI) so the router explicitly learns when *no* expert is valid.

## III. Results & Ablations

Across 200 in-distribution samples (3-seed replication), the safety layer eliminated wrong-expert dispatch (8% down to **0%**) and outperformed the best regex/parser upper bound (82.5%) by **+17.5 percentage points**.

| Router input | None accuracy | ECE |
| --- | --- | --- |
| Image only | 0.0% | 0.367 |
| Text only | 100% | 0.649 |
| Image + text | 100% | 0.069 |

The ablation confirmed that **both modalities are architecturally required**: an image-only router cannot recognize generic/non-expert questions (0% on `none`), while a text-only router is dangerously overconfident on cross-modal mismatches (ECE 0.649).

We also tested generalization under unseen templates (**98.5%** accuracy), paraphrases (**88.2%**), and hard cross-modal mismatches. This revealed a genuine deployment tradeoff between hard-negative variants: `v3-A` (Scenario A hard negatives) generalized best on paraphrases (**0.900**) but only reached **0.396** on cross-modal mismatches, whereas `v3-B / v3-AB` (Scenario B hard negatives) reached **1.000** on cross-modal mismatches with a modest dip on paraphrases (**0.873–0.882**).

## IV. Limitations

This study is a technical validation on benchmark cohorts rather than a clinical deployment; no hospital prospective data or radiologist review has been conducted yet. Paraphrased clinical queries (88.2%) remain the weakest split and the clearest target for future work.
