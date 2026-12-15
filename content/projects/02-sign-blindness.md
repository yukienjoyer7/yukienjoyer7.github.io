+++
title = "Sign Blindness in Automated Echocardiography"
slug = "sign-blindness"
description = "Why high Dice scores still miss clinically significant ejection fraction errors across 10,524 patients (IEEE ICIIBMS 2026)."
weight = 2

[extra]
num = "02"
short_title = "Sign Blindness"
meta = "Medical Imaging AI, ICIIBMS 2026 IEEE Conference Paper"
index_meta = "Medical Imaging AI, ICIIBMS 2026 IEEE Paper"
question = "How much does Dice, the metric every paper reports, tell us about the ejection fraction clinicians act on?"
thumb = "assets/projects/sign-blindness.webp"
thumb_alt = "Sign Blindness in Automated Echocardiography paper preview"
repo = "https://github.com/yukienjoyer7/sign-blindness-reproducibility"
stack = [{ name = "Python", icon = "python" }, { name = "PyTorch", icon = "pytorch" }, { name = "U-Net" }, { name = "CAMUS" }, { name = "EchoNet-Dynamic" }]
index_stack = [{ name = "Python", icon = "python" }, { name = "PyTorch", icon = "pytorch" }, { name = "U-Net" }, { name = "CAMUS" }]
+++

I worked on this paper as second author with Nafis Naufal Rahman and our advisor Novanto Yudistira at Universitas Brawijaya, and presented it at IEEE ICIIBMS 2026.

Almost every automated left-ventricular segmentation paper optimizes and reports the {{< tip id="dice" num="01" title="Dice coefficient" label="Dice similarity coefficient" note="Set-overlap metric equal to 2|A∩B| / (|A|+|B|). Ranges from 0 to 1, and treats over-segmentation and under-segmentation identically." />}}. Scores above 0.92 on public benchmarks are routinely described as approaching expert agreement. Cardiologists, though, don't prescribe treatment from Dice. They act on {{< tip id="ef" num="02" title="Ejection fraction" label="ejection fraction (EF)" note="Percentage of blood pumped out of the left ventricle each beat: (V_ED - V_ES) / V_ED × 100. Defines heart-failure categories (<40% reduced, 40–49% mildly reduced, >=50% preserved)." />}}, which sets heart-failure categories, defibrillator eligibility, and cardiotoxic chemotherapy monitoring. A 10-point EF error is large enough to move a patient across a treatment boundary.

Look at two patients from EchoNet-Dynamic segmented by the exact same U-Net. The top patient gets a Dice of 0.946 and an EF error of 1.0 point. The bottom patient gets a Dice of 0.937 and an EF error of 23.1 points. A 0.009 difference in Dice, the kind of gap every leaderboard treats as noise, separates a clean reading from a 23-point clinical miss.

<figure class="post-figure">
  <img src="/assets/projects/sign-blindness-example.webp" alt="Two EchoNet-Dynamic patients with nearly identical Dice (0.946 vs 0.937) but EF errors of 1.0 vs 23.1 points" loading="lazy">
  <figcaption>Two EchoNet-Dynamic patients segmented by the same model (expert contours in cyan, predictions in dashed red). Top: Dice 0.946, EF error 1.0 pt. Bottom: Dice 0.937, EF error 23.1 pts.</figcaption>
</figure>

## I. Measuring the disconnect across 10,524 patients

We wanted to test whether that gap was an edge case or a structural property of the metric, across two institutions and 10,524 patients: {{< tip id="camus" num="03" title="CAMUS" note="500-patient European echocardiography dataset with apical 2- and 4-chamber views plus cardiologist-assigned image quality grades (Good, Medium, Poor)." />}} (500 patients) and {{< tip id="echonet" num="04" title="EchoNet-Dynamic" note="10,030 apical 4-chamber echocardiogram videos from a US center with expert end-diastolic and end-systolic tracings and reference EF." />}} (10,030 videos, official 7,465 / 1,288 / 1,277 split).

<div class="pipeline">2D U-Net masks (CAMUS + EchoNet-Dynamic, n=10,524) -&gt; Simpson's method of discs -&gt; EF error vs. Dice + unbiased boundary-noise null model</div>

Before blaming any neural network, we validated our {{< tip id="simpson" num="05" title="Simpson's method" label="Simpson's method of discs" note="Clinical standard for computing ventricular volume from 2D contours by slicing along the anatomical mitral-annulus-to-apex long axis." />}} pipeline directly on expert contours so measurement bugs wouldn't masquerade as model error. On EchoNet, our monoplane 21-line reconstruction matched the dataset's reference EF at `r = 0.971` (MAE 1.05 EF points); on CAMUS, our biplane pipeline with anatomical long-axis alignment hit `r = 0.977`.

On 2,564 held-out EchoNet-Dynamic patients, our U-Net achieved a mean absolute EF error of 6.69 points (95% CI `[6.44, 6.98]`), with 21.5% of patients exceeding a 10-point error. Regressing EF error on Dice gave `R² = 0.194` (Spearman `ρ = -0.308`). Even inside the top Dice quartile (the cleanest 25% of segmentations), 7.5% of patients still received EF errors above 10 points.

<figure class="post-figure">
  <img src="/assets/projects/sign-blindness-decoupling.webp" alt="EF error vs Dice scatter (R2=0.194), catastrophic EF rate by Dice quartile, and overlapping Dice distributions" loading="lazy">
  <figcaption>Held-out EchoNet-Dynamic results (n=2,564). (a) Weak Dice-to-EF relationship (R² = 0.194). (b) Even the best Dice quartile fails by >10 pts in 7.5% of patients. (c) Dice distributions for usable vs unusable EF overlap heavily.</figcaption>
</figure>

## II. Why it happens: Dice is blind to sign

The reason turned out to be algebraic, not a quirk of our U-Net. Dice is a set-overlap metric, so over-segmenting a ventricle by 5% and under-segmenting it by 5% produce the exact same score. Ejection fraction, `(V_ED - V_ES) / V_ED × 100`, is sensitive to sign. Over-segmenting end-diastole inflates `V_ED` and pushes EF up, while over-segmenting end-systole inflates `V_ES` and pushes EF down. When errors at both cardiac phases share the same sign, they partially cancel in the ratio. When they have opposite signs, they compound.

To verify that this mechanism alone explains `R² ≈ 0.2`, we threw away the trained neural network completely and built a null model. We took expert contours, perturbed each phase independently with zero-mean Gaussian morphological dilation or erosion, and recomputed both Dice and EF. With zero learning and zero image content, pure signed boundary noise reproduced the decoupling (`R² = 0.269` simulated vs `0.194` measured). Opposite-sign perturbations produced 2.03x larger EF errors than same-sign perturbations (mean 23.7 vs 11.7 points) while having identical Dice distributions by construction.

<figure class="post-figure">
  <img src="/assets/projects/sign-blindness-mechanism.webp" alt="Null model R2=0.269, 2.03x opposite-sign vs same-sign EF error boxplot, and across-model 0.47% Dice vs 36.6% catastrophic EF spread" loading="lazy">
  <figcaption>The mechanism. (a) Unbiased boundary noise on expert contours reproduces R² = 0.269 with no trained model. (b) Opposite-sign ED/ES errors double EF error (2.03x) at identical Dice. (c) Across four U-Nets spanning 4x capacity, Dice varies by 0.47% while >10-pt EF errors vary by 36.6%.</figcaption>
</figure>

We also separated within-model and across-model claims by training four U-Nets spanning 4x capacity (widths 8 to 32) and 6x training length (6 to 35 epochs). Across all four models, mean Dice barely budged, varying by just 0.47% relative (`0.9189` to `0.9232`), while the rate of EF errors above 10 points swung by 36.6% (`19.9%` to `27.2%`). The largest, longest-trained model (`w32, 35 ep`) had the worst clinical error rate despite sitting in the middle on Dice.

## III. Benchmarking against human variability, not zero

Raw error numbers in medical AI are easy to sensationalize if you compare them against zero instead of against how much human clinicians disagree. On EchoNet, {{< tip id="bland-altman" num="06" title="Bland-Altman" note="Standard clinical agreement plot showing mean bias and 95% limits of agreement (bias ± 1.96 SD), capturing individual-patient worst cases that MAE hides." />}} analysis showed a small mean bias (-1.83 EF points), but 95% limits of agreement spanning 37 points (`[-20.4, +16.7]`), wider than the entire mildly-reduced heart-failure category (40 to 49%). Categorically, 19.5% of patients landed in the wrong heart-failure group, and the mildly-reduced band was recovered only 42% of the time (38% promoted to preserved, 20% demoted to reduced).

Yet published human echocardiography-versus-CMR differences sit around 6 to 7 EF points (right next to our model's 6.69 MAE), and human inter-observer variability reaches roughly 14 points. So the takeaway is not that automated models are uniquely broken. The problem is that unlike a human sonographer who knows when an acoustic window is blurry, Dice gives no warning about *which* patient's EF is off by 20 points.

## IV. Image quality drives clinical failure, and CAMUS is underpowered

CAMUS let us test this directly because every view carries an expert cardiologist quality grade (Good, Medium, Poor). Out of fold across all 500 patients, dropping from Good to Poor acoustic windows barely moved mean Dice (`0.899 -> 0.890 -> 0.870`, a 3.5% relative drop), while the rate of EF errors above 10 points jumped 3.3-fold from 11.5% to 38.3%.

Since sicker patients are harder to image (mean EF was 39.5 in the Poor stratum vs 46.0 in Good), we fit a logistic regression adjusting for reference EF. The quality effect actually strengthened (`adjusted OR 4.89`, `p < 10^-4`, vs unadjusted `OR 4.59`), while reference EF itself wasn't significant (`p = 0.43`). Image quality, not disease severity, drove the jump in large EF errors.

<details class="post-details">
  <summary>Across-model comparison &amp; CAMUS quality breakdown (Tables I &amp; II)</summary>
  <div class="post-details-body">

Across-model comparison on EchoNet-Dynamic test split (4 U-Nets spanning 4x capacity):

| Model | Mean Dice | EF MAE | EF error &gt; 10 pts |
| --- | --- | --- | --- |
| tiny (w8, 6 ep) | 0.9189 | 6.85 | 21.4% |
| small (w12, 12 ep) | 0.9230 | 6.69 | 21.4% |
| mid (w20, 20 ep) | 0.9232 | 6.75 | 19.9% |
| large (w32, 35 ep) | 0.9195 | 8.00 | 27.2% |
| relative spread | 0.47% | 19.6% | 36.6% |

CAMUS out-of-fold degradation by expert quality grade (500 patients):

| Quality Grade | Mean Dice | EF MAE (95% CI) | EF error &gt; 10 pts |
| --- | --- | --- | --- |
| Good | 0.899 | 5.02 [4.49, 5.60] | 11.5% |
| Medium | 0.890 | 5.23 [4.49, 6.01] | 12.7% |
| Poor | 0.870 | 7.35 [5.76, 8.96] | 38.3% |

Good &amp; Medium vs. Poor: unadjusted OR 4.59 (Fisher p = 1.6e-5); disease-severity adjusted OR 4.89 (p &lt; 1e-4).

  </div>
</details>

We also ran a statistical power analysis on CAMUS and hit an uncomfortable result: proving a method improves poor-quality robustness requires 207 poor-quality patients per arm, while CAMUS only has 47 poor-quality patients total. On top of that, automated image-quality classifiers didn't transfer cleanly between CAMUS and EchoNet.

## V. Scope and what I'd report instead

Both datasets are retrospective and use expert echocardiogram contours rather than cardiac MRI (CMR) as ground truth, and we didn't separate automated ED/ES frame-selection error from contour error. Still, the practical fix for the field is simple: keep reporting Dice if you want, but always pair it with clinical-endpoint error (Bland-Altman limits of agreement, category misclassification, and error stratified by image quality) measured against a human-variability reference band.
