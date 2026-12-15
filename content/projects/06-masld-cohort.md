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

I worked on this study as second author alongside Rizal Setya Perdana, Vincenzio Jocelino, Nafis Naufal Rahman, Rachmat Thirdi Maliki, and Syifa Mahdiyah Indrianto at Universitas Brawijaya, funded by the Ditmawa UB 2026 Student Research Grant. I helped shape the study design, manage the project and grant, curate the cohorts, run the analysis, and write the manuscript.

If you skim recent 16S rRNA gut microbiome papers on MASLD (metabolic dysfunction-associated steatotic liver disease, formerly NAFLD), you keep seeing AUROCs between 0.70 and 0.93. On paper that sounds promising. MASLD is projected to affect over half of adults by 2040, liver fat is still reversible before cirrhosis, ultrasound misses mild cases, and nobody wants an invasive biopsy.

The catch is that gut microbiomes vary heavily with geography, diet, primers, and even which sequencer a lab owns. Most of those 0.80+ scores come from a single cohort, or from pooling multiple studies and running standard random cross-validation. When you split pooled data randomly, a model can score high just by recognizing which study a sample came from. We wanted to see what actually holds up when you force a classifier to predict on a cohort it has never seen before.

## I. Starting from raw reads instead of someone else's tables

We didn't want to stitch together pre-processed OTU tables from different papers and pipelines, so we searched NCBI SRA, ENA, Europe PMC, and Qiita for public adult faecal 16S rRNA studies and pulled raw reads from 12 cohorts across 7 countries and 4 continents (Thailand, China, Iran, Spain, Germany, the United States, and Egypt). For every dataset, we checked directly from the raw reads that the amplicon actually covered at least part of the V4 region (515F-806R), then reprocessed everything uniformly in {{< tip id="qiime2" num="01" title="QIIME 2" note="Open-source microbiome bioinformatics platform. We used release 2024.10 to reprocess all 12 cohorts under one roof." url="https://qiime2.org/" url_label="qiime2.org" />}} (release 2024.10) under STORMS and TRIPOD+AI guidelines.

<div class="pipeline">SRA / ENA / Qiita -&gt; cutadapt (0.1 err) -&gt; DADA2 ASVs -&gt; 120-nt V4 (E. coli 534) -&gt; SILVA 138 naive Bayes -&gt; genus table (n=980)</div>

Harmonizing 12 studies turned out to be half the work. Primers were detected from the read starts and stripped with `cutadapt` (0.1 error rate, discarding untrimmed reads), then denoised into amplicon sequence variants (ASVs) with {{< tip id="dada2" num="02" title="DADA2" note="Denoising algorithm that resolves raw 16S reads into exact amplicon sequence variants (ASVs) instead of 97% OTU clusters." url="https://benjjneb.github.io/dada2/" url_label="benjjneb.github.io/dada2" />}} using per-cohort truncation lengths so paired Illumina reads still overlapped before merging. Real public data is never uniform, so three cohorts needed special handling: CN2 had already been deposited as merged, primer-free reads and had to be denoised as single reads; EG read pairs only overlapped by about 10 nt, so we used forward reads alone; and DE used an Ion 16S Metagenomics multi-amplicon kit, so we kept only reads starting with the V4 forward primer and denoised them with DADA2's pyrosequencing error model.

Next came putting V4 and V3-V4 cohorts into the exact same taxonomy space, since EG only covered the first stretch of V4. We trimmed every ASV to a common 120-nt segment starting at *E. coli* position 534, right after the 515F primer (allowing up to two mismatches for V3-V4 reads), merged identical segments, and classified all unique sequences in one run using a naive Bayes classifier trained on full-length {{< tip id="silva" num="03" title="SILVA 138" note="Curated ribosomal RNA reference database used to map our trimmed 16S sequences to genus-level taxonomy." url="https://www.arb-silva.de/" url_label="arb-silva.de" />}} 99%. Counts were summed to genus level, with unnamed genera kept as `unclassified_<family>`, and we dropped 8 samples with fewer than 1,000 genus-assigned reads. That retained 98 to 100% of ASVs and over 99.9% of reads, leaving 980 samples after QC (686 MASLD, 294 controls) across 1,134 genera. We also ran a 200-nt sensitivity check without Egypt to verify that the shorter trim wasn't hiding signal. In hindsight, wrapping all of those QIIME 2 and DADA2 steps in a lightweight {{< tip id="nextflow" num="04" title="Nextflow" note="Workflow manager for reproducible bioinformatics pipelines. Containers plus -resume make re-runs and adding new cohorts much cleaner." url="https://www.nextflow.io/" url_label="nextflow.io" />}} pipeline would have made re-runs and future cohort additions much cleaner, even though the per-cohort primer and sequencer quirks still meant writing custom branching logic rather than dropping in an off-the-shelf `nf-core/ampliseq` run.

Digging into the metadata also caught a few confounds that would have quietly ruined the benchmark. We stripped out disease-control arms (IBD, viral hepatitis, alcoholic liver disease, CKD) so the controls were comparable. In the German cohort, 55 of 131 MASLD cases had been sequenced on an older Ion PGM instrument versus only 1 of 19 controls, so we dropped those runs completely. Even after that, the remaining German Ion multi-amplicon protocol still nearly wiped out *Faecalibacterium* (0.1% mean relative abundance compared to 3.7 to 10.9% everywhere else).

Inside every training fold, zero counts were replaced with half a read, {{< tip id="clr" num="05" title="CLR" note="Centered log-ratio transform. Microbiome counts are compositional (relative proportions), so CLR maps them into unconstrained space before modeling." />}}-transformed, filtered to genera present in at least 10% of training samples and two training cohorts, and standardized using the training cohorts only so nothing leaked from the held-out site.

## II. Eight models, and an untrained metric tied for first

We benchmarked eight classifiers (elastic-net logistic regression, RBF SVM, Random Forest, XGBoost, LightGBM, CatBoost, MLP, and a 1D CNN) across 10 random seeds using nested {{< tip id="loco" num="06" title="LOCO" label="leave-one-cohort-out (LOCO)" note="Cross-validation that trains on 11 cohorts and tests on the 12th completely unseen cohort, exposing batch leakage that random splits hide." />}} validation. Outer folds held out one entire cohort. Inner 3-fold CV kept whole cohorts intact too, and tuned features and hyperparameters by mean per-cohort AUROC instead of pooled AUROC, because pooled AUROC rewards cohort-level score offsets.

<figure class="post-figure">
  <img src="/assets/projects/masld-auroc.webp" alt="Held-out cohort AUROC heatmap across 12 cohorts, 8 classifiers, and untrained negative Shannon index" loading="lazy">
  <figcaption>Held-out cohort AUROC averaged over 10 seeds. Rows (cohorts) swing from 0.31 to 0.82, while columns (algorithms) barely move. An untrained negative Shannon diversity index ties the best ML model at 0.611.</figcaption>
</figure>

Once the heatmap came back, the rows jumped out way more than the columns. Every model scored between 0.64 and 0.82 on CN1, ES1, and EG, then collapsed to 0.31 to 0.55 on ES2 and CN2. Across all 12 cohorts, macro AUROC sat in a narrow band from 0.569 (elastic-net) to 0.611 (RBF SVM), with a Friedman test p-value of 0.26. None of the gradient boosted trees beat SVM or Random Forest, and no pairwise difference survived Holm correction.

Variance decomposition put numbers on what the heatmap already suggested: 83.2% of the variance in AUROC came from which cohort was held out, and only 1.6% came from which algorithm we picked. The remaining 15.2% was residual, and bootstrap resampling indicated that roughly 34% of the between-cohort spread is small-sample noise.

An untrained ecological metric also tied our best ML model. Ranking patients purely by negative Shannon alpha diversity (zero training, zero parameters) got 0.611 macro AUROC and stayed above 0.50 in all 12 cohorts. Within cohorts, ML scores correlated only weakly with Shannon (median Spearman 0.24 to 0.37), and rank-averaging the two nudged macro AUROC up modestly to 0.61 to 0.65. Calibration didn't transfer either: Youden thresholds tuned on inner folds landed at 0.48 to 0.60 macro sensitivity and 0.52 to 0.62 specificity, and 20 to 40 out of 120 cohort-seed runs per model produced negative calibration slopes.

<details class="post-details">
  <summary>Full 8-classifier LOCO results &amp; validation scheme comparison (Tables 3 &amp; 4)</summary>
  <div class="post-details-body">

| Algorithm | Macro AUROC (95% CI) | Mean Rank | Pooled | Within-cohort | Brier | Cal. slope |
| --- | --- | --- | --- | --- | --- | --- |
| SVM (RBF) | 0.611 (0.533–0.690) | 3.42 | 0.625 | 0.614 | 0.216 | 0.55 |
| Random Forest | 0.607 (0.552–0.662) | 3.83 | 0.623 | 0.599 | 0.211 | 0.84 |
| 1D CNN | 0.600 (0.545–0.656) | 4.42 | 0.583 | 0.568 | 0.259 | 0.41 |
| CatBoost | 0.594 (0.509–0.679) | 4.00 | 0.622 | 0.594 | 0.240 | 0.20 |
| LightGBM | 0.592 (0.500–0.684) | 4.17 | 0.613 | 0.591 | 0.255 | 0.19 |
| MLP | 0.580 (0.519–0.641) | 5.50 | 0.594 | 0.571 | 0.228 | 0.30 |
| XGBoost | 0.573 (0.488–0.659) | 5.17 | 0.602 | 0.574 | 0.247 | 0.15 |
| Elastic-net LR | 0.569 (0.493–0.646) | 5.50 | 0.589 | 0.574 | 0.292 | 0.23 |
| -Shannon (untrained) | 0.611 (0.555–0.667) | - | 0.542 | 0.602 | - | - |

Fixed pipelines under different validation schemes (pooled / within-cohort / macro AUROC, 10 seeds):

| Pipeline | LOCO | LOCO (per-cohort std.) | Within-cohort CV | Random 5-fold CV |
| --- | --- | --- | --- | --- |
| Random Forest, PCA 40 | 0.626 / 0.598 / 0.613 | 0.610 / 0.627 / 0.663 | 0.700 | 0.762 / 0.678 / 0.690 |
| SVM, PCA 40 | 0.656 / 0.621 / 0.628 | 0.628 / 0.651 / 0.666 | 0.713 | 0.771 / 0.676 / 0.689 |
| LightGBM, all genera | 0.643 / 0.603 / 0.612 | 0.598 / 0.615 / 0.631 | 0.732 | 0.774 / 0.693 / 0.697 |
| Cohort case proportion only | - | - | - | 0.666 / 0.500 / 0.500 |

  </div>
</details>

## III. Why random splits look so much better than reality

The Bray-Curtis ordination makes the bottleneck easy to see. Color the 980 samples by continent or amplified primer region and distinct clusters show up right away. Color the exact same points by MASLD diagnosis and cases and controls sit directly on top of each other. In {{< tip id="permanova" num="07" title="PERMANOVA" note="Permutational multivariate analysis of variance. Measures how much of the pairwise distance between microbiome samples comes from cohort vs diagnosis." />}}, cohort membership explained 16.3% of Bray-Curtis variance (17.1% under Aitchison distance), while diagnosis explained 0.54% (0.56% Aitchison).

<figure class="post-figure">
  <img src="/assets/projects/masld-pcoa.webp" alt="Bray-Curtis PCoA coloured by continent, amplified region, and diagnosis" loading="lazy">
  <figcaption>Principal coordinates of Bray-Curtis dissimilarity across 980 samples. Cohort membership explains 16.3% of community variation (17.1% Aitchison), while diagnosis explains 0.54% (0.56% Aitchison).</figcaption>
</figure>

That gap explains why random cross-validation inflates microbiome benchmarks so much. Across three fixed pipelines (Random Forest with PCA 40, SVM with PCA 40, and LightGBM on all genera), random 5-fold CV overstated pooled AUROC by +0.12 to +0.14 compared to LOCO, jumping from roughly 0.64 to 0.77. To check how much of that was pure cohort leakage, we ran a dummy baseline that ignores the microbiome completely and only predicts each cohort's training case proportion. Under random 5-fold splits, that baseline alone reached 0.666 pooled AUROC.

One practical trick did help a bit: label-free per-cohort standardization. If you standardize a new site's microbiome features using its own unlabeled mean and standard deviation, pooled AUROC drops (since you remove cohort-level score offsets), but macro AUROC went up by +0.019 to +0.050 across all three pipelines.

## IV. What actually survived across all 12 cohorts

Even though individual-level prediction capped out around 0.60 AUROC, the population-level meta-analysis wasn't empty.

Shannon alpha diversity was lower in MASLD in all 12 cohorts (pooled Hedges' g = -0.38, 95% CI -0.55 to -0.22, I² = 0%, HKSJ P < 0.001). Sequencing depth didn't differ between cases and controls (g = 0.02), and the estimate held across 20 rarefactions and sensitivity exclusions.

At the genus level, we tested 154 genera present in at least 6 cohorts. Only one survived our primary Hartung-Knapp-Sidik-Jonkman (HKSJ) meta-analysis after Benjamini-Hochberg correction: *Clostridia UCG-014* (g = -0.46, 95% CI -0.63 to -0.30, I² = 0%, q = 0.011). It was lower in MASLD in every single cohort, held under a common log-ratio reference, and stayed significant even after adjusting for Shannon diversity.

Under the looser DerSimonian-Laird model, 22 genera reached q < 0.05, which is where looking at cohort-by-cohort forest plots matters. Only four of those 22 kept the same direction in every cohort: *Clostridia UCG-014* and *Faecalibacterium* were depleted, while *Fusobacterium* and *Weissella* were enriched. Frequently cited taxa like *Ruminococcus* and *Christensenellaceae R-7 group* flipped direction in 2 to 4 cohorts even though their pooled effect looked significant.

<figure class="post-figure">
  <img src="/assets/projects/masld-genera.webp" alt="Cohort-specific Hedges g forest plots for eight genera with DerSimonian-Laird q below 0.05" loading="lazy">
  <figcaption>Cohort-specific CLR effect sizes for eight DerSimonian-Laird significant genera. Top row: consistent sign across every estimable cohort. Bottom row: pooled effects that hide opposing cohort-level directions.</figcaption>
</figure>

Biologically, the depleted genera are mostly butyrate and short-chain fatty acid producers involved in gut-barrier integrity along the gut-liver axis, while the enriched ones skew Gram-negative or pro-inflammatory. The caveat is that most of these studies compared MASLD patients against healthy controls rather than metabolically matched ones, so a good chunk of this signal may reflect broader metabolic dysbiosis (obesity, insulin resistance, type 2 diabetes) rather than a liver-specific signature on its own.

## V. What is still missing

A lot of the remaining ceiling comes from the source datasets themselves. Cohorts mixed NAFLD, MAFLD, and CAP ultrasound cutoffs (in the US), grouped simple steatosis together with MASH and fibrosis, and lacked uniform BMI, medication, diet, and alcohol metadata. Geographically, 7 of the 12 cohorts came from Asia, Africa had one small cohort, and Indonesia still has no open-access MASLD 16S cohort on public repositories.

Working through this changed how I read microbiome ML papers. Whenever I see an 0.85+ AUROC now, the first things I check are whether cohorts were kept separate during validation and whether anyone bothered to compare their model against simple diversity. Until we have held-out cohort validation, metabolically matched controls, and standardized clinical metadata (including local cohorts), swapping in heavier models on 16S genus tables won't move the needle much.
