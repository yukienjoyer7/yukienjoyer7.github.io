+++
title = "Pure-Vision Panoptic Segmentation Under Extreme Shift"
slug = "datavidia-panoptic"
description = "Datavidia 11.0 (ARKAVIDIA 2026) Task 4: 4-family DINOv3 + Swin-Large Mask2Former ensemble under strict no-SAM/no-VLM rules (0.408 Public LB, Rank #13)."
weight = 9

[extra]
num = "09"
short_title = "Datavidia Panoptic"
meta = "Computer Vision, Datavidia 11.0 (ARKAVIDIA 2026), Rank #13 Public LB"
index_meta = "Computer Vision, Datavidia 11.0, Rank #13 Public LB"
question = "How do you segment 401 heavily corrupted, mosaic-mixed test images from 302 training photos with zero SAM, CLIP, or generative models allowed?"
thumb = "assets/projects/datavidia-panoptic.webp"
thumb_alt = "Datavidia 11.0 Task 4 OOF and Public LB progression chart"
stack = [{ name = "Python", icon = "python" }, { name = "PyTorch", icon = "pytorch" }, { name = "DINOv3" }, { name = "Mask2Former" }, { name = "DRUNet" }]
index_stack = [{ name = "Python", icon = "python" }, { name = "PyTorch", icon = "pytorch" }, { name = "DINOv3" }, { name = "Mask2Former" }]
+++

I built this pipeline with Aditya Akbar and Muhammad Faris El Hakim as team *Tembok Ratapan Reborn* (Universitas Brawijaya) for Datavidia 11.0 (ARKAVIDIA 2026) Task 4, finishing at 0.408 Public LB (Rank #13 Public LB) and 0.43151 verified 3-fold OOF Macro-PQ. Aditya led the Stage-1 4-family training, the `DINOv3FusionEncoder` + LoRA architecture, the EXIF-6 audit, and the initial `seam_v1` splitter. I built the paired test-statistics transfer pipeline (`val2_fold0.npz`, `train_v2`, `train_v2_plus`), the multi-gap `seam_v2` mosaic detector, the conditional pure-L1 `DRUNet` and `hi_1184` inference views with per-category `protect_gama`, the Stage-2 `v2` pseudo-labeling trainer, and the offline streaming submission notebook.

The competition setup was brutally constrained. We had 302 labeled training images, 401 unlabeled test images, and four anonymous classes (`Alfa` as stuff; `Beta`, `Gama`, and `Delta` as things) evaluated by {{< tip id="pq" num="01" title="Panoptic Quality" label="Panoptic Quality (PQ)" note="Joint segmentation and recognition metric combining mask IoU (>0.5 match) with F1 across both stuff (background regions) and thing (countable instances) classes." />}}. On top of that, the rules banned promptable foundation models (SAM, SAM2), vision-language models (CLIP, SigLIP, VLMs, LLMs), generative models (GANs, diffusion), and external labeled data. Everything had to be pure vision.

## I. Data forensics before touching a model

Looking closely at the training and test images paid off more than any single architecture tweak. First, an audit of {{< tip id="exif6" num="02" title="EXIF Orientation" label="EXIF Orientation = 6" note="Camera metadata flag telling viewers to rotate a JPEG 90°/180°. When image loaders and mask loaders disagree on EXIF orientation, ground-truth masks silently flip upside down." />}} flags caught 25 flagged training images; checking Sobel edge alignment between image and mask (`score(rot180) - score(orig) > 0.08`) confirmed 24 training masks were stored upside down (`gain +0.175` to `+0.552`), while 1 was already aligned (`+0.016`). Fixing those 24 masks alone lifted Fold-0 clean validation PQ from 0.5309 to 0.5711.

Inspecting the 401 test images exposed a second surprise: massive, unannounced distribution shift. Nearly half of the test set (`198/401`, 49.4%) carried heavy sensor noise (max-channel `noise_meas >= 16.0`, median 15.23, P95 54.95) compared to just `7/302` (2.3%) in training (median 1.84, P95 9.46), alongside blur and color tinting. Even stranger, `80/401` test images were `1024×1024` squares (versus `1/302` in training), and most of them turned out to be 2×2 photo collages stitched into one frame.

A clean validation split couldn't measure progress against that test set. So I built a leak-free paired test-statistics transfer pipeline using {{< tip id="hungarian" num="03" title="Hungarian matching" note="Optimal one-to-one assignment algorithm used here to pair training photos with test noise, blur, and color-quantile statistics without leaking labels." />}} to match quantile, blur, and noise distributions from the unlabeled test set onto training folds. That pulled adversarial validation AUC down from 0.78 to roughly 0.60 and gave us a frozen, honest test-like validation benchmark (`val2_fold0.npz`: 180 images, 139 singles + 41 mosaics, evaluated via 3-fold source-photo-grouped OOF) plus synthetic domain-shifted training copies (`train_v2` and `train_v2_plus`).

## II. Four complementary pure-vision families

From mask geometry and density across the 302 training scenes, the four anonymous classes mapped cleanly to indoor campus scenes: `Alfa` (299 stuff masks: walls, floors, ceilings), `Beta` (9,265 dense thing instances: chairs, desks, cabinets), `Gama` (983 thing instances: doors, windows, glass partitions), and `Delta` (4,092 small thing instances: ceiling lights, monitors, boards).

To stay 100% pure-vision while getting strong representations, we paired two backbones with two pretrained {{< tip id="mask2former" num="04" title="Mask2Former" note="Universal mask-classification transformer architecture that handles both stuff and thing segments in a single panoptic decoder." />}} decoders, forming four families (after dropping a fifth `swinl_mapillary` candidate that lagged at 0.402 combined PQ). The first backbone was a custom `DINOv3FusionEncoder` fusing frozen {{< tip id="dinov3" num="05" title="DINOv3" note="Meta's self-supervised pure-vision foundation models (ConvNeXt-Base + ViT-B/16 pretrained on LVD-1689M), adapted here with LoRA r=16 and a lightweight fusion adapter." />}} ConvNeXt-Base and ViT-B/16 features with LoRA (`r=16`); the second was Swin-Large.

<figure class="post-figure">
  <img src="/assets/projects/datavidia-complementarity.webp" alt="Per-class clean validation PQ comparing COCO-instance and ADE20K-panoptic decoders across DINOv3 and Swin-Large backbones" loading="lazy">
  <figcaption>Clean Fold-0 validation PQ by class. Across both DINOv3 and Swin-Large backbones, COCO-instance decoders consistently beat ADE20K on Beta and Delta, while ADE20K panoptic decoders beat COCO on Alfa and Gama.</figcaption>
</figure>

The complementarity was remarkably consistent: regardless of whether the backbone was DINOv3 or Swin-Large, the COCO-instance decoder beat ADE20K on dense furniture and small fixtures (`Beta` and `Delta`), while the ADE20K panoptic decoder beat COCO on structural surfaces and architectural openings (`Alfa` and `Gama`).

## III. Closing the domain gap with Stage-2 pseudo-labeling

After Stage-1 training across all four families (`0.4103` OOF, `0.3898` Public LB), we generated ensemble {{< tip id="pseudo" num="06" title="Pseudo-labeling" note="Using a calibrated Stage-1 ensemble's predictions on the 401 unlabeled test images as soft/hard training targets for Stage-2 fine-tuning, permitted explicitly by competition rules." />}} (`pseudo_wave1_v2.json`) across the 401 test images using a 10-model Stage-1 ensemble, then fine-tuned six Stage-2 `v2` checkpoints (`dinov3_coco` folds 0–2, `dinov3_ade` fold 0, `swinl_ade` fold 0, `swinl_coco` fold 0) on `train_v2 + train_v2_plus + pseudo_wave1_v2.json` (`max_instances = 185`, gradient checkpointing on Swin-Large so everything fit inside 12 GB RTX 3060 VRAM, taking ~6.75 GPU-hours total across one Colab A100 run and five local 3060 runs).

<figure class="post-figure">
  <img src="/assets/projects/datavidia-progression.webp" alt="OOF and Public LB progression across 5 milestones alongside Stage-1 to Stage-2 single-model PQ gains per family" loading="lazy">
  <figcaption>(a) Steady climb across five milestones from 0.3851 to 0.4315 OOF and 0.361 to 0.408 Public LB. (b) Every single model family gained +0.011 to +0.033 OOF PQ from Stage-2 v2 fine-tuning, with Swin-Large benefiting most.</figcaption>
</figure>

Every family jumped on `val2_fold0.npz` after Stage-2 fine-tuning: `dinov3_coco` (+0.0114), `dinov3_ade` (+0.0131), `swinl_coco` (+0.0236), and `swinl_ade` (+0.0330). Because `dinov3_coco` had three folds while the other three families had one fold each, naive averaging would have let `dinov3_coco` dominate at 54.0% of the vote. Adding `--balance-families` split its family weight across its three folds, keeping effective family vote shares balanced at 28.1% (`dinov3_coco`), 27.0% (`dinov3_ade`), 22.5% (`swinl_ade`), and 22.5% (`swinl_coco`).

## IV. Inference craft: multi-gap seams, conditional DRUNet, and protecting Gama

A lot of the jump from `0.4103` to `0.4315` OOF happened at inference time through controlled ablations on `val2_fold0.npz`:

<div class="pipeline">seam_v2 (1,3,7,13px) -&gt; global 960+hflip + quad 832 + hi_1184 + conditional DRUNet (nz&gt;=16) -&gt; per-class tot_w[cat] protect_gama -&gt; 6-Gate panoptic assembly</div>

First, the initial 1-pixel gradient seam detector (`seam_v1`) only caught 21 to 23 of the 80 square test images because blur and heavy noise smeared out the 2×2 collage borders. Writing a multi-gap seam detector (`seam_v2`, checking gradient jumps across `1, 3, 7, 13 px` gaps with `require_square = True`) recovered 61 of 80 test mosaics with 0 false positives across the 321 non-square test images (`require_square` was essential; turning it off caused 108/321 false positives). Splitting detected mosaics into 832px quadrants gave small `Delta` fixtures four times the pixel resolution, while tuning quadrant stuff weight down (`q_stuff = 0.35`, `q_thing = 1.25`) stopped quadrant seams from chopping `Alfa` walls into fragments.

Second, for the 198 noisy test images (`noise_meas.max() >= 16.0`), we added a conditional denoised view using {{< tip id="drunet" num="07" title="DRUNet" note="Non-generative, pure-L1 residual U-Net denoiser (Zhang et al., TPAMI 2021, MIT License) conditioned on estimated noise sigma. Compliant with the competition's strict no-generative-model rule." />}} (`w = 1.2`, `dn_stuff = 1.0`), paired with a high-resolution `1184px` view (`w = 0.75`, `hi_stuff = 0.0`) for dense `Beta` furniture and small `Delta` objects.

Third, ablating those two extra views caught a subtle bug. Denoising and extreme upscaling helped `Beta` and `Delta`, yet hurt `Gama` (glass partitions and door frames get over-smoothed), dropping `Gama` PQ from 0.404 to 0.390. When I first tried excluding `Gama` from `DRUNet` and `hi_1184`, OOF actually dropped (`0.4193 -> 0.4183`) because the ensemble was still dividing `Gama`'s confidence by the global view weight `tot_w` instead of a per-category denominator. Switching to per-category normalization (`tot_w[cat]`) with `protect_gama = True` restored `Gama` to `0.403` and jumped OOF to `0.4219` in one step.

<details class="post-details">
  <summary>Verified milestone progression &amp; inference ablations (val2_fold0.npz)</summary>
  <div class="post-details-body">

Milestone progression (3-fold source-photo-grouped OOF on 180 test-like images &amp; Public LB):

| Milestone | OOF All | OOF Single | OOF Mosaic | Public LB |
| --- | --- | --- | --- | --- |
| 1. Single DINOv3-M2F + EXIF-6 fix (v5) | 0.3851 | 0.4192 | 0.3124 | 0.3609 |
| 2. Single DINOv3-M2F + Stage-2 v2 + pseudo | 0.3938 | 0.4285 | 0.3201 | 0.3832 |
| 3. 4-family Stage-1 + seam_v1 (wave1_7m) | 0.4103 | 0.4408 | 0.3489 | 0.3898 |
| 4. + seam_v2 + DRUNet + hi_1184 + protect_gama + 1xS2 | 0.4246 | 0.4534 | 0.3698 | 0.4003 |
| 5. Final Pure 6-Model 4-Family Stage-2 v2 | 0.4315 | 0.4603 | 0.3788 | 0.4080 |

Key inference ablations on `val2_fold0.npz`:

| Change | OOF PQ | Single | Mosaic | Per-class `[A, B, G, D]` |
| --- | --- | --- | --- | --- |
| Base (`seam_v2`, `q_stuff=1.25`) | 0.4119 | 0.4413 | 0.3548 | `[0.567, 0.284, 0.400, 0.396]` |
| `q_stuff=0.35, sup_a=0.45` | 0.4157 | 0.4443 | 0.3616 | `[0.583, 0.284, 0.400, 0.396]` |
| `+ DRUNet(nz>=16, w=1.2)` | 0.4178 | 0.4461 | 0.3654 | `[0.586, 0.292, 0.394, 0.399]` |
| `1xS2 + DRUNet + hi_1184` (no protect_gama) | 0.4193 | 0.4490 | 0.3653 | `[0.584, 0.298, 0.390, 0.405]` |
| `protect_gama` with global `tot_w` bug | 0.4183 | 0.4489 | 0.3640 | `[0.582, 0.297, 0.390, 0.404]` |
| `protect_gama` with per-cat `tot_w[cat]` | 0.4219 | 0.4530 | 0.3659 | `[0.582, 0.297, 0.403, 0.405]` |

Final 6-model submission stats (401/401 test rows, 0 pixel overlaps): 61 mosaics split, 198 images denoised via DRUNet, predicted segments: `Alfa 401`, `Beta 6,823`, `Gama 977`, `Delta 2,739`.

  </div>
</details>

## V. Reproducibility and scope

To make the final submission reproducible offline under the competition's inference-only notebook rule, I packaged all six Stage-2 checkpoints, `drunet_color.pth`, and local frozen DINOv3/Mask2Former configs into a single streaming notebook that loads one model at a time (running comfortably inside 8 GB VRAM with zero internet or `HF_TOKEN` needed) and finishes with a 6-Gate verification check guaranteeing zero pixel overlaps across all 401 test masks. Raw competition photos and annotations remain private per Datavidia 11.0 rules.
