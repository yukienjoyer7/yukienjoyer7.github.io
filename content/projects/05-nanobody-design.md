+++
title = "CATCHERs: Computationally Assisted Target-specific Cell-based Host Engineered Recognitions"
slug = "nanobody-design"
description = "Screening 95,000+ de novo nanobody designs across five DBTL cycles against E. faecalis, plus the CATCHERs Generator desktop app."
weight = 5

[extra]
num = "05"
short_title = "CATCHERs"
meta = "Computational Biology, iGEM Brawijaya 2026, Dry Lab"
index_meta = "Computational Biology, iGEM Brawijaya 2026"
question = "Can engineered bacterial cells displaying de novo-designed nanobodies turn target recognition into a modular agglutination assay?"
thumb = "assets/projects/nanobody-design.webp"
thumb_alt = "CATCHERs RFdiffusion nanobody backbone denoising visualization"
repo = "https://2026.igem.wiki/ubrawijaya-indonesia/"
repo_label = "igem wiki \u2197"
stack = [{ name = "Python", icon = "python" }, { name = "RFantibody" }, { name = "Surf2Spot" }, { name = "GROMACS" }, { name = "Docker", icon = "docker" }]
index_stack = [{ name = "Python", icon = "python" }, { name = "RFantibody" }, { name = "GROMACS" }, { name = "Docker", icon = "docker" }]
+++

I worked on this project as part of the dry-lab team for iGEM UBrawijaya 2026 (SynBio Universitas Brawijaya), which also took us to Paris. My side of the work focused on the computational screening pipeline across five Design-Build-Test-Learn (DBTL) cycles, molecular dynamics analysis, and co-developing the CATCHERs Generator desktop app.

Conventional point-of-care agglutination tests coat expensive antibodies onto latex beads so target binding produces visible clumping. CATCHERs swaps out the latex beads for engineered *E. coli* displaying *de novo*-designed nanobodies on their outer membrane. In principle, if you want to detect a new pathogen, you keep the same cellular chassis and only redesign the nanobody.

Our target bacterium was *Enterococcus faecalis*, focusing on three surface proteins: Ace (a collagen adhesin, PDB 2Z1P at 2.5 Å), EbpC (pilus shaft D1 domain, 1.99 Å), and Esp (an AlphaFold Monomer v2.0 model for Q0MUV3). The dry-lab bottleneck is scale and honesty: generative protein design models can easily churn out tens of thousands of candidate structures, and most of them will look great on a single summary score while being physically broken or docked to the wrong patch on the antigen.

## I. Starting the loop, and catching our first big surprise

We built the design workflow around RosettaCommons' {{< tip id="rfantibody" num="01" title="RFantibody" note="RosettaCommons' antibody and nanobody design suite bundling RFdiffusion, ProteinMPNN, and RoseTTAFold2." url="https://github.com/RosettaCommons/RFantibody" url_label="github.com/RosettaCommons" />}}, starting from a fixed humanized camelid VHH scaffold (Vincke et al., 2009) and redesigning only the H1, H2, and H3 complementarity-determining loops.

<div class="pipeline">Hotspot selection (FreeSASA / DiscoTope-3.0 / Surf2Spot) -&gt; RFdiffusion -&gt; ProteinMPNN -&gt; blind RF2 -&gt; PRODIGY -&gt; GROMACS MD</div>

In Cycle 1, we picked three hotspot sets per protein (nine sets total) using a three-tier evidence hierarchy: wet-lab mutagenesis first, domain mechanism second, and computational solvent accessibility (FreeSASA) plus epitope prediction (DiscoTope-3.0) third. For each hotspot set we generated 100 {{< tip id="rfdiffusion" num="02" title="RFdiffusion" note="Diffusion model that generates de novo protein backbones and docking orientations by reversing Gaussian noise conditioned on target hotspots." />}} backbones and 10 {{< tip id="proteinmpnn" num="03" title="ProteinMPNN" note="Graph neural network that predicts amino acid sequences likely to fold into a given 3D backbone." />}} sequences per backbone (9,000 candidates total), then ran blind {{< tip id="rf2" num="04" title="RoseTTAFold2" label="RoseTTAFold2 (RF2)" note="Independent structure prediction model used here with hotspot_show = 0.0 (blind) and 10 recycles to check whether a designed sequence actually refolds onto the target." />}} and scored interface binding energy with {{< tip id="prodigy" num="05" title="PRODIGY" note="Contact-based predictor of protein-protein binding free energy (ΔG in kcal/mol) from 3D complex structures." />}}.

Cycle 1 immediately showed how unforgiving raw pass rates are, and talking with Gde Bimananda Mahardika Wisna, Ph.D. changed how we budgeted compute in Cycle 2. ProteinMPNN only proposes sequences to realize a given backbone; ten sequences on a bad backbone is just ten failures. So in Cycle 2 we shifted from 100 backbones × 10 sequences to 200 backbones × 8 sequences across all nine sets (14,400 candidates) and added a hard geometry check rejecting any structure with a consecutive Cα-Cα gap above 4.0 Å (a broken chain that would never exist in real life, even if neural network confidence looked fine).

Cycle 2 also gave us our strangest visual surprise. When we superposed the top 25 designs generated for the Ace-2 hotspot onto the Ace structure, zero of them actually touched Ace-2. Twenty-four of the twenty-five had drifted over and docked onto the Ace-1 pocket instead.

<figure class="post-figure">
  <img src="/assets/projects/catchers-docking-drift.webp" alt="Predicted nanobody docking positions for Ace-1 and Ace-2 superposed on Ace" loading="lazy">
  <figcaption>Cycle 2 top-ranked designs for Ace-1 (light blue hotspot) and Ace-2 (pink hotspot) superposed on Ace. Among the top 25 Ace-2 designs, 0 contacted Ace-2 and 24 drifted over to Ace-1.</figcaption>
</figure>

## II. Tightening the screen and letting Surf2Spot pick hotspots

Seeing designs silently ignore their target prompt made us rethink the screening cascade in Cycle 3. We focused on Ace-1 (`A180, A182, A193, A195`) with 1,000 backbones × 4 sequences (4,000 candidates) and replaced global PAE with interaction PAE. Global PAE averages the entire 409 × 409 residue matrix, so a confident fold can mask a shaky interface; interaction PAE isolates only the interchain entries (42.8% of the matrix). We also switched to target-aligned antibody RMSD (< 2.0 Å) and target-aligned CDR RMSD (< 2.0 Å), kept `pLDDT >= 0.90` and `PRODIGY ΔG < -10.0 kcal/mol`, moved H3 RMSD to composite ranking only, and required every shortlisted candidate to come from a distinct RFdiffusion backbone. Out of 4,000 Ace-1 designs, 11 survived, all from distinct backbones.

In Cycle 4, instead of choosing alternative Ace patches purely by hand, we ran {{< tip id="surf2spot" num="06" title="Surf2Spot" note="Pretrained Dynamic Graph Convolutional Neural Network (DGCNN) that predicts nanobody-binding surface regions from 3D molecular surface point clouds and ProtT5 sequence embeddings." />}} directly on the Ace crystal structure (PDB 2Z1P, chain A). It surfaced two distinct clusters 23.3 Å apart (angled ~137° from each other): D229 (`A229, A231, A236, A238`) and S295 (`A295, A297, A300, A308, A310, A311`). Under matched 4,000-design budgets, D229 kept 21 of 4,000 designs (0.525%), while S295 kept only 2 (0.050%).

Looking closely at the raw top five for D229 caught another subtle trap: almost all of them were ProteinMPNN variants of the same two RFdiffusion backbones (`design_94` and `design_185`). Enforcing explicit backbone deduplication plus a sequence-identity cap brought the diversity-corrected shortlist down to a maximum pairwise identity of 85.8%.

## III. Scaling to 60,000 designs in Cycle 5

Because D229 nearly doubled Ace-1's pass rate at 4,000 designs (21 vs 11), Cycle 5 scaled both hotspots up to 30,000 candidates each (7,500 RFdiffusion backbones × 4 ProteinMPNN sequences per hotspot, 60,000 in Cycle 5 alone and 95,400 across all five cycles).

<figure class="post-figure">
  <img src="/assets/projects/catchers-cascade.webp" alt="Candidate screening cascade for D229 and original Ace-1 across 30,000 designs per hotspot" loading="lazy">
  <figcaption>Cycle 5 screening cascade at 30,000 designs per hotspot. Under matched budgets, D229 retained 164 survivors (130 distinct backbones) versus 153 (111 distinct backbones) for Ace-1.</figcaption>
</figure>

At scale, the gap between the two hotspots narrowed: D229 yielded 164 final computational survivors across 130 distinct backbones, compared to 153 survivors across 111 distinct backbones for Ace-1. That was a healthy reminder not to over-interpret small-budget pass-rate ratios.

<details class="post-details">
  <summary>Five DBTL cycles &amp; hard-pass screening thresholds</summary>
  <div class="post-details-body">

| Cycle | Scope &amp; Sampling | Raw Designs | Key Change / Outcome |
| --- | --- | --- | --- |
| Cycle 1 | Ace, EbpC, Esp (9 hotspots × 100 bb × 10 seq) | 9,000 | Baseline RFantibody + blind RF2 + PRODIGY funnel |
| Cycle 2 | 9 hotspots × 200 bb × 8 seq | 14,400 | Added Cα-Cα &lt; 4.0 Å chain-break filter; caught 24/25 Ace-2 designs drifting to Ace-1 |
| Cycle 3 | Ace-1 only (1,000 bb × 4 seq) | 4,000 | Switched to interaction PAE &lt; 10 + target-aligned RMSD; 11 survivors (11 distinct backbones) |
| Cycle 4 | Surf2Spot D229 vs S295 (1,000 bb × 4 seq each) | 8,000 | D229: 21/4,000 (0.525%) vs S295: 2/4,000 (0.050%); added backbone deduplication |
| Cycle 5 | D229 vs Ace-1 (7,500 bb × 4 seq each) | 60,000 | D229: 164 survivors (130 bb) vs Ace-1: 153 survivors (111 bb); MD + hotspot-drift analysis |

Hard-pass filter cascade (Cycle 3 onwards):
- `interaction_pae < 10` (interchain PAE entries only)
- `target_aligned_antibody_rmsd < 2.0 Å` and `target_aligned_cdr_rmsd < 2.0 Å`
- `pred_lddt >= 0.90` and `prodigy_dg < -10.0 kcal/mol`
- Geometry checks: consecutive Cα-Cα `<= 4.0 Å` and min CDR-to-target Cα `<= 10.0 Å`
- Ranking only: `framework_aligned_H3_rmsd` (composite weight 0.20), plus distinct-backbone selection

  </div>
</details>

## IV. What molecular dynamics actually told us

To check whether the top-ranked D229 complexes stayed stable beyond static snapshots, we ran all-atom molecular dynamics in {{< tip id="gromacs" num="07" title="GROMACS" note="GPU-accelerated molecular dynamics engine used to simulate nanobody-antigen complexes in explicit solvent over time." url="https://www.gromacs.org/" url_label="gromacs.org" />}}.

<figure class="post-figure">
  <img src="/assets/projects/catchers-md.webp" alt="GROMACS molecular dynamics trajectories for the top five Cycle 4 D229 nanobody candidates" loading="lazy">
  <figcaption>MD trajectories for the top five D229 candidates. Structural metrics (RMSD, Rg, RMSF) show all five fold stably without separating them; interface H-bonds and minimum distance begin to separate ranks 1–3 from 4–5.</figcaption>
</figure>

The honest takeaway from MD was how little global structural metrics separate good candidates from each other. Across the top five nanobodies, backbone RMSD stayed around 0.14 to 0.20 nm and radius of gyration (Rg) hovered between 1.378 and 1.403 nm. All five folded cleanly, and RMSF mainly highlighted the flexible CDR loops, which tells you nothing about binding.

Interface metrics were more informative. Hydrogen bond counts tracked closely for the first 40 ns, then rank 3 peaked at 15 H-bonds after 50 ns while rank 1 declined late in the run. Minimum nanobody-Ace distance also stayed tighter for ranks 1 to 3 (0.164 to 0.167 nm) than for ranks 4 and 5. Even then, in silico trajectories don't guarantee wet-lab affinity, and inspecting placements exposed hotspot drift in several candidates, which motivated adding explicit CDR-to-hotspot distance checks to later selection steps.

## V. Packaging the pipeline into CATCHERs Generator

Running six bioinformatics tools across mismatched conda environments is painful enough for a dry-lab team, let alone a wet-lab biologist who just wants a nanobody insert for a new target. So we co-developed CATCHERs Generator (an Electron desktop app backed by a single Docker image, `rachmatthirdi/igem_brawijaya`) that walks a user through four tabs: Target, Design, Screening, and Construct.

You type in a 4-letter PDB ID (like `2Z1P`), and the app downloads chain A from RCSB, renders it in an embedded Mol\* 3D viewer, and runs InterPro, FreeSASA, and DiscoTope-3.0 in parallel so you can click residues to pick hotspots. On the Design tab, it strips `REMARK` lines (which RFantibody's parser can mistake for CDR labels), renames chain A to chain T, and runs RFdiffusion, ProteinMPNN, RF2, and PRODIGY inside Docker. It detects NVIDIA GPUs at runtime (`--gpus all`) and falls back to CPU if none is present, fetching the 281 MB RF2 weights on first run so we respect its license.

From there, five threshold sliders filter and rank candidates by composite score. On the Construct tab, {{< tip id="codontransformer" num="08" title="CodonTransformer" note="Context-aware neural network for multispecies codon optimization, turning designed amino acid sequences into E. coli-ready DNA." />}} optimizes the DNA sequence for *E. coli*, fuses it to an Intimin (Int660) or Lpp-OmpA surface-display anchor (with an optional PelB leader), removes any internal NdeI or XhoI restriction sites by synonymous codon substitution, and writes a synthesis-ready `pET-28a(+)` or `pET-22b(+)` FASTA file.

This write-up covers my dry-lab computational screening and software work; the full wet-lab parts collections, assay protocols, and complete wiki live on the [iGEM UBrawijaya 2026 wiki](https://2026.igem.wiki/ubrawijaya-indonesia/).
