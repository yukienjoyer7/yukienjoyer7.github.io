+++
title = "Cross-Modal Distillation for Drug-Resistant TB"
slug = "tb-distillation"
description = "Testing whether an X-ray model can learn genomic drug-resistance signals across 6,758 patients, plus 133 Indonesian M. tuberculosis genomes."
weight = 3

[extra]
num = "03"
short_title = "TB Distillation"
meta = "Biomedical ML, GEMASTIK XIX Data Mining Finalist"
index_meta = "Biomedical ML, GEMASTIK XIX Finalist"
question = "Can a chest X-ray model learn what genomics knows about drug resistance, for clinics without sequencing?"
thumb = "assets/projects/tb-distillation.webp"
thumb_alt = "Cross-Modal Distillation for Drug-Resistant TB paper preview"
repo = "https://github.com/NafisNaufal/data-mining-gemastik-2026"
stack = [{ name = "Python", icon = "python" }, { name = "PyTorch", icon = "pytorch" }, { name = "RAD-DINO" }, { name = "TB-Profiler" }]
index_stack = [{ name = "Python", icon = "python" }, { name = "PyTorch", icon = "pytorch" }, { name = "RAD-DINO" }]
+++

I led this study as first author with Nafis Naufal Rahman, Ahmad Dzaki Hakiim Fadhlurrohman, and our advisor Rizal Setya Perdana at Universitas Brawijaya, reaching the GEMASTIK XIX Data Mining finals.

Indonesia carries the second-highest tuberculosis burden in the world. Catching rifampicin resistance (the main marker of MDR-TB) requires molecular testing with {{< tip id="genexpert" num="01" title="GeneXpert MTB/RIF" note="Automated rapid PCR test that detects M. tuberculosis and rpoB rifampicin-resistance mutations. Gold standard for triage, but cartridge and machine capacity are limited at primary clinics." />}}, yet primary clinics (puskesmas) rarely have enough capacity to test every presumptive patient.

Recent multimodal TB papers combine chest X-rays with whole-genome sequencing (WGS) to report accuracies above 90%, which looks impressive until you remember that a puskesmas only has an X-ray machine, not a sequencer. So we set out to test a very concrete idea: train a multimodal teacher that sees X-rays, genomics, and clinical notes during training, then distill that knowledge into an X-ray-only student for deployment, and check honestly whether cross-modal knowledge actually crosses over.

## I. Data curation, anti-leakage genomics, and patient-grouped splits

We built the main cohort from {{< tip id="tbportals" num="02" title="TB Portals" note="Open-access global drug-resistant TB database linking clinical metadata, chest radiographs, and bacterial whole-genome sequencing." />}}, pulling 6,758 paired patients (8,310 chest X-ray series) linked by `condition_id`. Rifampicin resistance labels were derived genotypically from curated mutation calls (`rpoB`, 41.5% prevalence), and strain lineages (L1 through L4) were assigned following {{< tip id="tbprofiler" num="03" title="TB-Profiler" note="Bioinformatics pipeline that maps bacterial WGS reads against the WHO v2+ mutation catalogue to call M. tuberculosis lineages and genotypic drug resistance." />}} taxonomy.

To avoid patient or strain leakage, we split the data strictly at the patient level, stratified jointly on lineage and resistance label, into 70% training, 10% calibration (reserved exclusively for conformal prediction), and 20% test. At evaluation time, predictions for patients with multiple X-rays were averaged into a single patient-level probability.

<figure class="post-figure">
  <img src="/assets/projects/tb-genomics.webp" alt="Genomic preprocessing pipeline from WGS FASTQ through TB-Profiler to teacher privileged features with rpoB excluded" loading="lazy">
  <figcaption>Genomic feature pipeline. WGS reads pass through TB-Profiler (WHO v2+ catalogue) to produce lineage calls and resistance mutations. Direct target determinants (such as rpoB for rifampicin) are excluded from the teacher's privileged block to prevent trivial label leakage.</figcaption>
</figure>

The teacher's privileged feature block depended on the target. For rifampicin resistance, the genomic block included lineage, co-resistance to other drugs, and mutation burden, explicitly stripping out `rpoB` so the teacher wouldn't just read the answer off an input column. For treatment outcome (favorable vs unfavorable under WHO definitions, dropping "lost to follow-up" since it reflects programmatic dropout rather than clinical failure), we also gave the teacher a clinical block: HIV and diabetes status, BMI, treatment history (case definition), resistance degree, age, and sex. Missing BMI and age values were imputed with training-split medians plus missingness indicators, and feature scalers were fit strictly on the training split.

## II. Capturing localized cavities with RAD-DINO

For the chest X-ray encoder, we used {{< tip id="raddino" num="04" title="RAD-DINO" note="Vision transformer pretrained with self-supervised DINOv2 specifically on chest radiographs." />}}. Early on we noticed that taking only the global `CLS` token left performance on the table (`0.747 ± 0.007` AUROC across 15 seeds). Drug-resistant TB often shows up as localized structural cues, like thick-walled cavities in the upper lobes, that get diluted by global pooling.

<figure class="post-figure">
  <img src="/assets/projects/tb-raddino.webp" alt="RAD-DINO patch grid on a real TB chest X-ray showing upper-lobe cavities pooled via CLS, mean, and max into a 2304-d vector" loading="lazy">
  <figcaption>RAD-DINO representation on a public-domain CDC TB radiograph with bilateral upper-lobe cavities. Concatenating the global CLS token with patch-level mean and max pooling forms a 2,304-d vector that preserves localized cavity cues.</figcaption>
</figure>

Concatenating `CLS`, patch mean, and patch max into a 2,304-dimensional vector bumped the X-ray-only student from `0.747 ± 0.007` to `0.786 ± 0.003` AUROC consistently across 15 seeds.

## III. Distillation setup, and the control that flipped our story

We framed training under {{< tip id="lupi" num="05" title="LUPI" note="Learning Using Privileged Information (Lopez-Paz et al.): extra modalities are available to a teacher at training time, while the student only sees the deployable modality at inference." />}} using Hinton-style knowledge distillation on an end-to-end MobileNetV3 student (chosen as a compact future tablet candidate) so the teacher's signal could shape the student's visual representations directly:

<div class="pipeline">L = L_CE (hard labels) + 1.5 * L_KD (soft logits, T=3.0) + 0.5 * L_feat (teacher image-branch alignment)</div>

We held the recipe fixed (`α = 1.5`, `β = 0.5`, `T = 3.0`) across 15 random seeds and tested two targets with very different information structures. Rifampicin resistance is genomically defined, so the multimodal teacher was nearly an oracle (`0.998` AUROC, saturated soft labels with SD `0.50`). Treatment outcome is weakly predicted by genomics alone (`0.636` tabular AUROC) but strongly predicted by clinical notes (`0.775`), lifting the teacher from `0.747` (image branch alone) to `0.781` (+genomics) to `0.816` (+clinical) with smooth, graded soft labels (SD `0.15`).

Our hypothesis was clean: distillation should fail on rifampicin (where the genetic signal isn't in the X-ray) and work on treatment outcome (where clinical severity complements the X-ray). Half of that came true right away: on rifampicin, the distilled student (`0.771 ± 0.008`) didn't beat hard-label training (`0.767 ± 0.020`, paired `p = 0.35`, `d_z = 0.25`). On treatment outcome, distillation gave a real, repeatable bump from `0.708 ± 0.012` to `0.721 ± 0.013` (+1.3 AUROC points, improving in 11 of 15 seeds, paired `p = 0.008`, Wilcoxon `p = 0.010`, `d_z = 0.80`).

Then we ran the control I'm most glad we didn't skip. We turned the teacher's privileged block completely off, trained an image-only teacher (`0.761` AUROC), and distilled the exact same MobileNetV3 student from it. That image-only teacher hit `0.726 ± 0.012` (`p = 0.004` vs baseline, and statistically indistinguishable from the multimodal teacher at `p = 0.27`). Even though privileged clinical information genuinely boosted the teacher (`0.761 -> 0.816`), none of that cross-modal advantage crossed the radiographic ceiling into the student. The +1.3 point gain was same-modality dark knowledge, not cross-modal transfer.

## IV. Lineage confounding and 133 real Indonesian genomes

Because TB Portals is heavily Eastern European, we ran what appears to be the first lineage-stratified evaluation for image-based DR-TB prediction. In TB Portals, rifampicin resistance prevalence is 55.3% in L2 (Beijing, 3,719 patients) versus 24.5% in L4 (Euro-American, 2,899 patients), while {{< tip id="l1eai" num="06" title="Lineage L1/EAI" note="East African-Indian / Indo-Oceanic lineage of M. tuberculosis. Common across Southeast Asia and Indonesia, but nearly absent from global Western/Eastern European TB cohorts." />}} has fewer than 10 patients (0.08%). Within L2, the student's AUROC dipped to `0.770` below its pooled `0.786` (showing partial prevalence shortcutting), while within L4 it rose to `0.801`.

Rather than citing literature on how underrepresented Indonesia is, we downloaded 133 real Indonesian *M. tuberculosis* WGS samples from NCBI SRA (BioProjects `PRJNA1150781`, `PRJNA633244`, and `PRJNA1433044`, spanning Papua, Jakarta/Java, and active case finding) and called lineages and resistance ourselves with TB-Profiler (WHO v2+).

<figure class="post-figure">
  <img src="/assets/projects/tb-lineage-gap.webp" alt="Comparison of L1/EAI lineage representation (30.1% Indonesia vs 0.08% TB Portals) and rifampicin resistance prevalence by lineage" loading="lazy">
  <figcaption>Empirical gap across 133 Indonesian WGS isolates vs TB Portals. (A) L1/EAI makes up 30.1% of our Indonesian cohort versus 0.08% in TB Portals (~375x). (B) The same L2-high resistance gradient repeats locally, while L1 resistance is rare (2.5%).</figcaption>
</figure>

Three things stood out. First, L1/EAI accounted for 30.1% of our Indonesian cohort versus 0.08% in TB Portals (~375x higher; though regional mix varies widely, with West Java around 5% L1 and Papua L1-rich, so 30.1% is not a flat national average). Second, the exact same lineage-prevalence gradient repeated in Indonesia: L2 at 42.5% resistance, L4 at 13.2%, and L1 at just 2.5%. Third, genomic co-resistance models trained on TB Portals L2/L4 transferred almost seamlessly to Indonesian L2/L4 (`0.995 -> 0.995` HGB; logistic regression `0.984 -> 0.963`), whereas L1 had only 1 resistant sample out of 40 (degenerate AUROC). That exposed a deeper bottleneck: even with local sequencing, positive L1-resistant training labels are inherently scarce because Indonesian L1 strains are overwhelmingly drug-susceptible.

## V. Cost-sensitive triage and lineage-fair conformal prediction

Even though an X-ray student can't replace sequencing, it still adds real value as a triage filter when GeneXpert cartridges are scarce. We benchmarked it against both random prioritization and a realistic pre-test clinical baseline trained only on treatment history, comorbidities, age, and sex (no X-ray, no genomics, and excluding curated resistance degree to avoid leakage; AUROC `0.693`). At 30% GeneXpert capacity (402 tests), the RAD-DINO student caught 51.7% of all resistant cases (1.72x random, beating the clinical baseline's 1.48x). At 10% capacity (134 tests), precision reached 82.8% (2.01x random vs clinical 1.76x).

Finally, we layered split {{< tip id="conformal" num="07" title="Conformal prediction" label="conformal prediction (LAC)" note="Least Ambiguous set-valued Classifiers calibrated on a held-out 10% calibration split to guarantee distribution-free marginal coverage >= 1 - α." />}} on top using our held-out 10% calibration split at `α = 0.1`. On the test set, it hit 0.898 empirical coverage with an average prediction set size of 1.44: roughly 56% of patients got an actionable single-class decision, while the other 44% received an explicit `{0, 1}` abstention set flagging them for confirmatory GeneXpert. Coverage stayed virtually identical across lineages (L2 `0.894`, L4 `0.899`), meaning the uncertainty guarantee didn't silently degrade on either genetic subgroup.

<details class="post-details">
  <summary>Full distillation, control, lineage, and triage tables (Tables I–VI)</summary>
  <div class="post-details-body">

Patient-level rifampicin AUROC on TB Portals test split (15 seeds where ± shown):

| Model | Modality | Overall AUROC | L2 / L4 |
| --- | --- | --- | --- |
| Multimodal teacher | CXR + Genomics | 0.998 | 1.000 / 0.996 |
| RAD-DINO student (CLS only) | CXR | 0.747 ± 0.007 | - |
| RAD-DINO student (CLS + mean + max) | CXR | 0.786 ± 0.003 | 0.770 / 0.801 |
| MobileNetV3 baseline | CXR | 0.767 ± 0.020 | - |
| MobileNetV3 distilled | CXR | 0.771 ± 0.008 | - |

Distillation contrast &amp; unimodal-teacher control (MobileNetV3, 15 seeds):

| Target &amp; Setup | Test AUROC | p vs. baseline |
| --- | --- | --- |
| Rifampicin, baseline | 0.767 ± 0.020 | - |
| Rifampicin, multimodal teacher | 0.771 ± 0.008 | 0.35 (n.s.) |
| Treatment outcome, baseline | 0.708 ± 0.012 | - |
| Treatment outcome, multimodal teacher (0.816) | 0.721 ± 0.013 | 0.008 |
| Treatment outcome, image-only teacher control (0.761) | 0.726 ± 0.012 | 0.004 (p=0.27 vs multi) |

Cost-sensitive GeneXpert triage (student AUROC 0.786 vs clinical baseline 0.693):

| Capacity | Tested | Student Sens. | Lift vs. Random | Clinical Lift |
| --- | --- | --- | --- | --- |
| 10% | 134 | 0.201 | 2.01x | 1.76x |
| 20% | 268 | 0.369 | 1.84x | 1.60x |
| 30% | 402 | 0.517 | 1.72x | 1.48x |
| 50% | 670 | 0.745 | 1.49x | 1.34x |

  </div>
</details>

## VI. Limitations and what comes next

Resistance labels here are genotypic (TB-Profiler) rather than phenotypic culture DST, significance tests are across 15 seeds on one held-out split rather than across external hospital cohorts, and our 133 Indonesian genomes don't yet have paired public chest X-rays. Until paired Indonesian L1/EAI radiographs exist and the MobileNetV3 student is benchmarked on actual clinic tablets, this stays a deployment-readiness study rather than a replacement for GeneXpert.
