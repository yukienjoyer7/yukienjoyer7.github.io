+++
title = "Gut Microbiome-Based Prediction of MASLD Across World Cohorts"
slug = "masld-cohort"
description = "Benchmarking 8 ML classifiers across 12 cohorts (980 samples, 7 countries) under strict leave-one-cohort-out validation."
weight = 6

[extra]
num = "06"
short_title = "MASLD Microbiome"
meta = "Computational Biology, iGEM Brawijaya 2026"
index_meta = "Computational Biology, iGEM Brawijaya 2026"
question = "How well do 16S rRNA gut microbiome ML classifiers actually generalize to unseen cohorts around the world?"
thumb = "assets/projects/masld-cohort.webp"
thumb_alt = "Gut Microbiome-Based Prediction of MASLD research paper preview"
repo = "https://github.com/yukienjoyer7/masld-cohort-analysis-ml"
stack = [{ name = "Python", icon = "python" }, { name = "PyTorch", icon = "pytorch" }, { name = "scikit-learn", icon = "scikitlearn" }, { name = "QIIME 2 / DADA2" }]
index_stack = [{ name = "Python", icon = "python" }, { name = "PyTorch", icon = "pytorch" }, { name = "scikit-learn", icon = "scikitlearn" }, { name = "QIIME 2" }]
+++

**Role:** Second author (with Rizal Setya Perdana, Vincenzio Jocelino, Nafis Naufal Rahman, Rachmat Thirdi Maliki, and Syifa Mahdiyah Indrianto, Universitas Brawijaya).

## I. Problem: Do Microbiome Biomarkers Travel?

Metabolic dysfunction-associated steatotic liver disease (**MASLD**, formerly NAFLD) is the most common chronic liver disease worldwide, projected to affect over half of adults by 2040. Early diagnosis matters because progression is reversible before cirrhosis, yet ultrasound misses mild steatosis and liver biopsy is invasive.

16S rRNA gut microbiome profiling is frequently proposed as a non-invasive alternative. However, single-study ML classifiers often report high AUROCs under random cross-validation that collapse on external populations. We set out to measure how much real MASLD signal survives strict cross-cohort and cross-continent transfer.

## II. Data & Uniform Reprocessing

<div class="pipeline">12 world cohorts (SRA / ENA) -> identical QIIME 2 / DADA2 pipeline -> common V4 genus table (n=980) -> nested LOCO (8 classifiers) + meta-analysis</div>

- **Global dataset:** Screened NCBI SRA, ENA, Europe PMC, and Qiita under STORMS and TRIPOD+AI reporting guidelines, assembling **12 public adult cohorts** from **7 countries across 4 continents** (Thailand, China, Iran, Spain, Germany, the United States, and Egypt).
- **Strict QC & confound removal:** Excluded disease-control arms (IBD, viral hepatitis, alcoholic liver disease, CKD) and instrument-confounded runs (e.g., Ion PGM runs in the German cohort where 55/131 cases vs 1/19 controls used an older sequencer). After QC, **980 samples** remained (**686 MASLD, 294 controls**) harmonized to a common **V4 genus-level** table.
- **Validation design:** Benchmarked **8 classifiers** (from elastic-net logistic regression to gradient boosting and neural networks) under **nested leave-one-cohort-out (LOCO)** and continent-level holdouts, keeping feature selection, scaling, and thresholding isolated from held-out cohorts, and compared directly against random and within-cohort CV.

## III. Key Findings

A consistent MASLD-associated microbiome signal recurred across all twelve cohorts, **but it was overwhelmed by between-cohort variation**, and no ML algorithm meaningfully beat an untrained alpha-diversity baseline on unseen populations.

| Finding | Measured result |
| --- | --- |
| Held-out cohort macro AUROC (8 classifiers) | 0.569 to 0.611 (Friedman P = 0.26, no winner) |
| Untrained Shannon diversity index macro AUROC | 0.611 (matches best ML classifier) |
| Variance in performance explained | 83.2% held-out cohort vs. 1.6% algorithm |
| Random CV AUROC inflation | +0.12 to +0.14 in fixed pipelines |
| Beta-diversity variation explained (PERMANOVA) | 0.5% diagnosis vs. 16–17% cohort |
| Alpha diversity across all 12 cohorts | Lower in MASLD (Hedges' g = -0.38, 95% CI -0.55 to -0.22, I² = 0%) |
| Consistently depleted genus (primary test) | *Clostridia UCG-014* (g = -0.46, q = 0.011) |

## IV. Takeaway

Microbiome-based MASLD classifiers are not ready for clinical screening and should always be benchmarked on held-out cohorts rather than random splits. Closing the generalization gap will require uniform clinical metadata and broader representation from underrepresented populations such as Indonesia.
