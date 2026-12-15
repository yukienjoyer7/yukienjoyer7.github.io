+++
title = "CATCHERs: Computationally Assisted Target-specific Cell-based Host Engineered Recognitions"
slug = "nanobody-design"
description = "Modular nanobody-display agglutination platform against *E. faecalis*, screening ~70,000 de novo designs plus the CATCHERs Generator app."
weight = 5

[extra]
num = "05"
short_title = "CATCHERs"
meta = "Computational Biology, iGEM Brawijaya 2026, Dry Lab"
index_meta = "Computational Biology, iGEM Brawijaya 2026"
question = "Can engineered bacterial cells displaying de novo-designed nanobodies turn target recognition into an accessible, modular agglutination assay?"
thumb = "assets/projects/nanobody-design.webp"
thumb_alt = "CATCHERs RFdiffusion nanobody backbone denoising visualization"
repo = "https://2026.igem.wiki/ubrawijaya-indonesia/"
repo_label = "igem wiki \u2197"
stack = [{ name = "Python", icon = "python" }, { name = "RFdiffusion" }, { name = "ProteinMPNN" }, { name = "GROMACS" }, { name = "PyRosetta" }]
index_stack = [{ name = "Python", icon = "python" }, { name = "RFdiffusion" }, { name = "ProteinMPNN" }, { name = "GROMACS" }]
+++

**Role:** Dry lab member (iGEM UBrawijaya 2026, SynBio Universitas Brawijaya). Built the Python screening pipeline for ~70,000 AI-generated nanobody designs, refined candidate selection across five DBTL cycles, ran replicated all-atom GROMACS simulations, and co-developed the **CATCHERs Generator** desktop application.

## I. Problem: Modular Detection Without Latex Beads

Conventional point-of-care agglutination assays coat costly antibodies onto latex particles so target binding produces visible clumping. **CATCHERs** replaces latex beads with engineered *E. coli* displaying *de novo*-designed nanobodies on their cell surface, turning molecular recognition into programmable bacterial cell-to-cell adhesion. By swapping only the nanobody, the same cellular chassis can be adapted to new targets.

Our target organism was *Enterococcus faecalis* (surface proteins **Ace**, **Esp**, and **EbpC**). The dry-lab bottleneck is scale: generative protein design models easily produce tens of thousands of candidate structures, far more than any wet lab can synthesize and test.

## II. Pipeline & Five DBTL Cycles

<div class="pipeline">RFdiffusion -> ProteinMPNN -> RFantibody -> structural & hotspot filters -> PyRosetta -> 100 ns GROMACS MD -> CATCHERs Generator</div>

We screened approximately **70,000 AI-generated nanobody designs** across **five Design-Build-Test-Learn (DBTL) cycles**:

- **Hard structural & interaction filters:** Enforced structural confidence thresholds, C-alpha chain-break checks, low interaction pAE, and backbone-diversity limits so the shortlist didn't collapse onto minor variants of one fold.
- **Hotspot refinement (Surf2Spot):** Early DBTL cycles revealed that some top-scoring designs had strong global metrics while their CDR loops weren't actually facing the intended binding hotspot. Later cycles added **Surf2Spot** (a geometric deep-learning surface model) to tighten hotspot alignment.
- **Physics-based ranking:** Surviving candidates were scored with **PyRosetta** and subjected to **100 ns replicated all-atom molecular dynamics simulations** using **GROMACS 2024.5** on an A100 GPU cluster, assessing RMSD equilibration and **MM-PBSA / MM-GBSA** binding free energy to rank wet-lab candidates.
- **CATCHERs Generator software:** Co-developed a free, cross-platform desktop application (Electron + computational backend) that guides a user from a target protein **PDB ID** all the way to a synthesis-ready nanobody insert, audited against Nielsen's usability heuristics and WCAG 2.2.

## III. Results & Filter Funnel

| Stage | Keeps designs that... |
| --- | --- |
| Structure | fold cleanly with high confidence and no C-alpha chain breaks |
| Interaction | bind the intended hotspot with low interaction pAE |
| Diversity | contribute a distinct nanobody backbone |
| Simulation | stay stable across 100 ns replicated all-atom MD and rank well on MM-PBSA / MM-GBSA |

The dry-lab pipeline delivered a prioritized wet-lab shortlist across all three *E. faecalis* targets ranked by binding free energy rather than raw generation score, alongside two modular iGEM parts collections (**Ready** and **Tunable** toolkits) and the open CATCHERs Generator app.

## IV. Scope

This write-up covers my dry-lab computational screening and software contributions; full wet-lab constructs, protocols, and the CATCHERs Generator walkthrough live on the [iGEM UBrawijaya 2026 wiki](https://2026.igem.wiki/ubrawijaya-indonesia/).
