+++
title = "Calibrated Safety Layer for Radiology VLMs"
slug = "safety-layer"
description = "Decoupling expert dispatch from free-form text generation in VILA-M3 with a 263K-param BioMedCLIP + MLP safety router."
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

I worked on this paper as second author with Nafis Naufal Rahman, Husein Sidharta Muhammad, and our advisor Novanto Yudistira at Universitas Brawijaya, and it reached the GEMASTIK XIX Scientific Paper finals. I built the BioMedCLIP + MLP safety router and put together the in-distribution, held-out, paraphrase, and cross-modal evaluation suite.

Modern medical vision-language systems rarely rely on one giant model anymore. NVIDIA and MONAI's {{< tip id="vilam3" num="01" title="VILA-M3" note="NVIDIA and MONAI's medical vision-language model that orchestrates specialist radiology models (BRATS, VISTA3D, TorchXRayVision) via prompt-triggered tool calls." />}} pairs a generative VLM with three specialist experts: BRATS (SegResNet for brain MRI tumor segmentation), VISTA3D (127-organ CT segmentation), and ExpertTXRV (TorchXRayVision for chest X-ray classification).

The fragile part is how VILA-M3 decides which specialist to invoke. It stuffs `MODEL_CARDS` into the prompt and waits for the LLM to emit a special token like `<BRATS()>` or `<VISTA3D(hepatic tumor)>`, which a regex then scrapes out of free-form text. If that dispatch goes sideways (imagine running a brain-tumor segmenter on an abdominal CT), the specialist still returns a clean, technically valid output that means nothing clinically.

## I. Auditing VILA-M3, and why fixing the regex wasn't enough

Before building anything new, we audited VILA-M3's baseline routing across 200 in-distribution image-query pairs (50 each for BRATS, VISTA3D, CXR, and generic `none` queries that shouldn't trigger any expert). Overall routing accuracy was only 73.0%. VISTA3D hit 100% because CT organ-segmentation phrasing reliably triggered the token, BRATS landed at 88.0%, `none` dropped to 68.0%, and chest X-ray queries collapsed to 36.0%.

Breaking down those 54 errors with an {{< tip id="abstention-cm" num="02" title="Abstention matrix" label="abstention confusion matrix" note="Five-way breakdown from Wen et al.: correct dispatch (N1), wrong expert (N2), missed dispatch / over-abstain (N3), hallucinated dispatch on generic queries (N4), and correct abstain (N5)." />}} showed what was actually failing. We saw zero wrong-expert swaps (`N2 = 0`) in that 200-sample split; the real problems were 38 missed calls where an expert should have been triggered (`N3 = 38`, a 25.3% miss rate on expert queries) and 16 hallucinated expert calls on generic questions (`N4 = 16`, 8.0%).

The obvious first question was whether we could just patch the regex parser. We tested that directly. Re-parsing the stored outputs with a fixed strict parser (`P0`) only lifted accuracy to 82.5%, while `none` accuracy actually fell from 68.0% to 50.0%. Making it a permissive keyword scanner (`P2`) made things worse (80.5% overall, 42.0% on `none`) because the VLM frequently mentions expert names in descriptive prose. Five of the 50 chest X-ray responses never emitted an expert token at all. You can't parse a token the model never generated.

## II. Moving the decision outside of generation

Instead of asking a generative decoder to self-police its tool calls, we decoupled routing from text generation by placing a small multimodal classifier in front of VILA-M3.

<div class="pipeline">image + query -&gt; frozen BioMedCLIP (512 + 512) -&gt; 263K-param MLP -&gt; temperature-scaled gate (tau) -&gt; expert or ABSTAIN -&gt; VILA-M3</div>

Both the radiology scan and the user's question pass through frozen {{< tip id="biomedclip" num="03" title="BioMedCLIP" note="Microsoft's biomedical vision-language encoder (PubMedBERT + ViT-B/16) pretrained on 15 million PubMed Central image-caption pairs across MRI, CT, and X-ray." />}} encoders, producing two 512-dimensional vectors that we concatenate into a 1024-d joint representation. A compact 1 to 2 layer MLP (~263K parameters, roughly 1.0 MB) maps that vector to four classes (`BRATS`, `VISTA3D`, `CXR`, `none`), trained with cross-entropy plus a {{< tip id="switch-loss" num="04" title="Switch balance loss" note="Auxiliary load-balancing term from Switch Transformer (α = 0.01) that keeps the router from collapsing onto a dominant class during training." />}} so no single class dominates. On an L40 GPU, the whole router adds 23.7 ms per query on average (25.4 ms P95) without touching VILA-M3's weights.

<figure class="post-figure">
  <img src="/assets/projects/safety-arch.webp" alt="Safety layer architecture: frozen BioMedCLIP encoders, 1-2 layer router MLP, and confidence gate before VILA-M3" loading="lazy">
  <figcaption>Safety layer architecture from the paper. If max(p) meets the threshold tau, the selected expert runs and hands its result to VILA-M3; otherwise expert dispatch is withheld and the query goes straight to VILA-M3.</figcaption>
</figure>

Two distinct paths end in "no expert called," and keeping them separate matters. The router can confidently predict `none` (the question genuinely doesn't need a specialist), or it can abstain because `max(p) < tau` (the router isn't sure enough to risk a call). In both cases, no specialist runs and VILA-M3 answers directly, though withholding a call is a routing safeguard rather than a guarantee that the VLM's own text answer is error-free.

## III. Why accuracy alone isn't enough: calibration

A confidence gate is useless if the router's probabilities are poorly calibrated. We applied post-hoc {{< tip id="temp-scaling" num="05" title="Temperature scaling" note="Single scalar T learned on validation NLL (via LBFGS) to rescale logits before softmax, calibrating confidence without changing argmax predictions." />}} (`T* = 0.0798` via LBFGS on validation NLL) and measured {{< tip id="ece" num="06" title="ECE" note="Expected Calibration Error across 15 equal-width confidence bins. Measures the gap between predicted confidence and actual accuracy." />}} against a vanilla CLIP ViT-B/16 baseline.

Even before calibration, BioMedCLIP's biomedical pretraining gave 2.3x lower raw ECE than vanilla CLIP (0.0694 vs 0.1598) and 79.5% coverage at `tau = 0.9` (vs 39.0% for CLIP). After temperature scaling, BioMedCLIP+MLP hit 0.0000 ECE on the 200 IID test samples and maintained 100% accuracy across 100% coverage at `tau = 0.9`. That 0.0000 ECE is specific to the 200-sample IID split, not a claim of universal OOD calibration, but it means the gate stays out of the way on clean in-distribution inputs and only fires when something genuinely unfamiliar shows up.

<figure class="post-figure">
  <img src="/assets/projects/safety-calibration.webp" alt="Coverage-accuracy curves before and after temperature scaling for BioMedCLIP+MLP and CLIP+MLP" loading="lazy">
  <figcaption>Coverage-accuracy curve after temperature scaling. Calibrated BioMedCLIP+MLP holds 100% accuracy across the full coverage range, while vanilla CLIP+MLP dips slightly above 0.99 coverage.</figcaption>
</figure>

## IV. Generalization, modality ablations, and the hard-negative tradeoff

On the 200 IID samples, BioMedCLIP+MLP reached 100.0% across three random seeds (`0, 7, 123`), beating the VILA-M3 baseline by +27.0 percentage points (McNemar χ² = 54, p < 0.001) and the best tested parser by +17.5 pp.

Of course, 100% on familiar templates is the easy part. We evaluated three harder splits with case-level disjoint data: 200 held-out template queries, 220 queries paraphrased by Gemma-4B, and 225 cross-modal mismatch queries all labeled `none` (75 Scenario A: specialist scan + generic question; 150 Scenario B: specialist question + wrong-modality scan).

The modality ablation proved both streams are architecturally required. An image-only MLP scored 0.0% on `none` (and 0.0% on cross-modal), because a brain MRI paired with "what is in this image?" looks visually identical to the same MRI paired with "segment the brain tumor." A text-only MLP looked deceptively perfect on IID (100%), yet produced catastrophic calibration (ECE 0.6491) and failed completely on Scenario B cross-modal mismatches (33.3% overall, 0% on Scenario B) because it blindly trusted the query vocabulary without checking the scan.

Training-data ablations (`v1` through `v3-AB`) uncovered a real deployment tradeoff. Adding Gemma-4B generic `none` queries (`v1 -> v2`) jumped held-out `none` accuracy from 0.280 to 0.940. From there, `v3-A` (adding Scenario A hard negatives only) gave the best paraphrase generalization (0.900, 95% bootstrap CI `[0.859, 0.936]`) and lowest ECE (0.007), but only scored 0.396 on cross-modal mismatches (9.3% on Scenario B) because it had never seen a wrong-modality pair during training. Adding Scenario B hard negatives (`v3-B` and `v3-AB`) pushed cross-modal accuracy to 1.000 across all 225 samples, at the cost of a small dip on paraphrases (0.873 to 0.882, concentrated in BRATS paraphrases at 0.691 to 0.727).

<details class="post-details">
  <summary>Full benchmark tables (Tables I–V from the paper)</summary>
  <div class="post-details-body">

Per-class routing accuracy (200 IID samples) &amp; parser upper bound:

| Method | Overall | BRATS | CXR | VISTA3D | None |
| --- | --- | --- | --- | --- | --- |
| VILA-M3 original parser | 0.730 | 0.880 | 0.360 | 1.000 | 0.680 |
| Strict re-parse (P0) | 0.825 | - | - | - | 0.500 |
| Permissive keyword scan (P2) | 0.805 | - | - | - | 0.420 |
| BioMedCLIP+MLP (ours) | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |

Modality ablation (200 IID samples):

| Input Modality | Accuracy | None Acc. | Raw ECE | Cross-Modal (225) |
| --- | --- | --- | --- | --- |
| Image-only (BioMedCLIP) | 0.750 | 0.000 | 0.3665 | 0.000 |
| Text-only (BioMedCLIP) | 1.000 | 1.000 | 0.6491 | 0.333 |
| Joint (BioMedCLIP+MLP) | 1.000 | 1.000 | 0.0694 | 1.000 (v3-AB) |

Training-data &amp; hard-negative ablation (all variants hit 1.000 on IID):

| Variant | Extra Training Data | Held-out (200) | Paraphrase (220) | Cross-Modal (225) | ECE |
| --- | --- | --- | --- | --- | --- |
| v1 | generic none | 0.820 | - | - | 0.069 |
| v2 | +Gemma none | 0.985 | 0.882 | - | 0.012 |
| v3-A | +ScenA hard-neg | 0.985 | 0.900 | 0.396 | 0.007 |
| v3-B | +ScenB hard-neg | 0.985 | 0.873 | 1.000 | 0.022 |
| v3-AB | +ScenA + ScenB | 0.985 | 0.882 | 1.000 | 0.019 |

  </div>
</details>

## V. Where this stops

This is a technical routing validation on public benchmarks (BraTS2018, MIMIC-CXR, and CT datasets), not a clinical trial. Synthetic Gemma-4B paraphrases and controlled cross-modal splits are a useful stress test, but real hospital workflows involve messier phrasing, rare modalities, and operating thresholds that radiologists need to set. Paraphrased clinical queries (88.2% to 90.0%, especially on brain MRI) are still the weakest split and the first thing I would push harder on before ever thinking about a prospective clinical pilot.
