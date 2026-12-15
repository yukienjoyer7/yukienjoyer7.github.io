+++
title = "Cross-Modal Distillation for Drug-Resistant TB"
slug = "tb-distillation"
description = "Testing whether a chest X-ray model can learn genomic drug-resistance signals across 6,758 patients."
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
stack = [{ name = "Python", icon = "python" }, { name = "PyTorch", icon = "pytorch" }, { name = "RAD-DINO" }]
+++

**Role:** First author (with Nafis Naufal Rahman, Ahmad Dzaki Hakim Fudhlurohman, and Rizal Setya Perdana, Universitas Brawijaya). I co-designed the teacher-student experiments, patient-grouped splits, 15-seed comparisons, and unimodal-teacher controls, and co-authored the 133-genome Indonesian lineage analysis.

## I. Problem: Triage Without Genomics

Indonesia carries the second-highest tuberculosis burden globally. Confirming rifampicin resistance (the main marker of MDR-TB) requires molecular testing with **GeneXpert MTB/RIF**, but primary clinics (puskesmas) often have limited GeneXpert capacity and cannot test every presumptive patient.

Recent multimodal models combine chest X-rays with whole-genome sequencing (WGS) to reach high accuracy, yet requiring genomics at inference time is unrealistic in primary clinics that only have an X-ray machine. We asked a direct question: **can privileged genomic and clinical information be distilled into an X-ray-only student during training, and when does cross-modal distillation actually work?**

## II. Experimental Design

<div class="pipeline">X-ray + genomics + clinical notes -> multimodal teacher -> knowledge distillation -> X-ray-only RAD-DINO student -> conformal triage</div>

- **Cohort & splits:** **6,758 paired patients** from TB Portals with strict patient-grouped splits and **15-seed** comparisons.
- **Honest controls:** Alongside a full multimodal teacher (X-ray + genomics + clinical notes), we trained an **image-only teacher** control to separate true cross-modal transfer from generic self-distillation ("dark knowledge") gains.
- **Lineage stratification & Indonesian genomes:** We stratified predictions by *Mycobacterium tuberculosis* lineage and independently called **133 real Indonesian *M. tuberculosis* genomes** from NCBI SRA to empirically measure geographic representation gaps.
- **Clinical utility:** Evaluated cost-sensitive triage under constrained GeneXpert capacity with **conformal prediction** for calibrated uncertainty, and explored compact MobileNetV3 students as future tablet candidates.

## III. Results: What Worked, and What Didn't

The X-ray-only RAD-DINO student reached **0.786 AUROC** for rifampicin resistance triage (**1.72x** more resistant cases caught than random prioritization under constrained testing), compared against a **0.998 AUROC** multimodal teacher.

Crucially, our unimodal-teacher control caught a subtle trap:

| Distilled student | AUROC | p-value |
| --- | --- | --- |
| Rifampicin, full multimodal teacher | 0.771 | 0.35 |
| Treatment outcome, full multimodal teacher | 0.721 | 0.008 |
| Treatment outcome, image-only teacher | 0.726 | 0.004 |

- **No cross-modal transfer for rifampicin:** Full-teacher distillation did not significantly outperform the image-only baseline (**p = 0.35**).
- **Same-modality dark knowledge for outcome:** The small but significant gain on treatment outcome (+1.3 AUROC points, p < 0.01) also appeared under the **image-only teacher** (0.726 vs 0.721, p = 0.27 between teachers). The privileged clinical signal boosted the teacher (0.761 -> 0.816) but did not cross the radiographic information ceiling into the student.
- **Severe Indonesian lineage gap:** Lineage-stratified analysis revealed prevalence confounding (L2 55.3% vs L4 24.5%). In our 133 Indonesian genomes, **L1/EAI accounted for 30.1%** of local strains versus just **0.08%** in TB Portals, and L1 resistance was rare (2.5%), showing why global TB models cannot be deployed locally without Indonesian paired X-ray cohorts.

## IV. Limitations

Resistance labels are genotypic rather than phenotypic, TB Portals is heavily skewed toward L2/L4 lineages, and Indonesian L1/EAI strains currently lack paired public chest X-rays.
