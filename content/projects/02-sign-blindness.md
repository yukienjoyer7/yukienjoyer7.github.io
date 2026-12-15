+++
title = "Sign Blindness in Automated Echocardiography"
slug = "sign-blindness"
description = "Why high Dice scores still miss clinically significant ejection fraction errors across 10,524 patients."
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

**Role:** Second author (with Nafis Naufal Rahman and Novanto Yudistira, Universitas Brawijaya). Presented the paper at **ICIIBMS 2026**.

## I. The Metric Disconnect

Automated left-ventricular segmentation papers almost universally optimize and report the **Dice similarity coefficient**. Clinicians, however, do not prescribe treatment from Dice; they act on **ejection fraction (EF)**, a ratio derived from left-ventricular volumes at two separate cardiac phases (end-diastole and end-systole).

In EchoNet-Dynamic, two patients with nearly identical, "expert-level" Dice scores (**0.946** and **0.937**) can end up with EF errors of **1 percentage point** and **23 percentage points** respectively. A 23-point error is large enough to move a patient across a treatment boundary.

## II. Isolating the Mechanism: Sign Blindness

Why does Dice fail to warn us? Because **Dice is blind to the sign of a boundary error**. Over-segmenting by 5% and under-segmenting by 5% yield the exact same Dice score.

When errors at end-diastole (ED) and end-systole (ES) have the *same* sign, they partially cancel in the EF ratio. When they have *opposite* signs (over-estimating one phase while under-estimating the other), they compound violently.

<div class="pipeline">2D U-Net masks (CAMUS + EchoNet-Dynamic, n=10,524) -> Simpson's method of discs -> EF error vs. Dice + unbiased boundary-noise null model</div>

To test this cleanly across **10,524 patients** (CAMUS and EchoNet-Dynamic):

- We trained 2D U-Net segmentation models and computed EF via a Simpson's method of discs pipeline validated against expert contours (**r = 0.971**).
- We built an **unbiased boundary-noise null model** that perturbs expert contours with controlled radial noise, letting us compare identical Dice distributions under same-sign vs. opposite-sign phase errors.

## III. Key Findings

- **Weak correlation:** Dice weakly predicted segmentation-induced EF error (**R² = 0.19** measured; **R² = 0.27** reproduced by the unbiased boundary-noise null model alone).
- **Opposite-sign compounding:** In simulation, opposite-sign ED/ES phase errors produced **2.03x larger EF errors** despite having identical Dice distributions.
- **Hidden risk in the top quartile:** Even in the **best Dice quartile**, **7.5%** of patients still suffered EF errors exceeding 10 percentage points (overall, roughly 1 in 5 cases exceeded 10 points).
- **Image quality drives EF error, not Dice:** Poor echocardiogram quality strongly increased the odds of a large EF error (**adjusted OR 4.89**), even while Dice barely moved.

| Expert quality grade (CAMUS) | Mean Dice | EF error > 10 pts |
| --- | --- | --- |
| Good | 0.899 | 11.5% |
| Medium | 0.890 | 12.7% |
| Poor | 0.870 | 38.3% |

## IV. Limitations

The analysis relies on retrospective datasets where the reference standard is expert echocardiogram contours rather than cardiac MRI (CMR), and automated ED/ES frame selection error is not separated from contour error.
