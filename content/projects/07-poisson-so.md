+++
title = "The Mining or the Money? Tracing DBH SDA to Poverty Gaps"
slug = "poisson-so"
description = "2SLS and Monte Carlo analysis of mining revenue sharing, unspent reserves, and poverty across 514 Indonesian districts."
weight = 7

[extra]
num = "07"
short_title = "POISSON 2026"
meta = "Causal Inference & Econometrics, POISSON 2026 (2nd Winner & Best Presentation, STIS)"
index_meta = "Causal Inference & Econometrics, POISSON 2026 (2nd Winner & Best Presentation)"
question = "When commodity booms send extra mining revenue to Indonesian districts, does it reach the poor or sit in unspent reserves?"
thumb = "assets/projects/poisson-so.webp"
thumb_alt = "Tambangnya atau Uangnya? POISSON 2026 paper preview"
stack = [{ name = "Python", icon = "python" }, { name = "2SLS / IV" }, { name = "Monte Carlo" }, { name = "BPS & DJPK Data" }]
index_stack = [{ name = "Python", icon = "python" }, { name = "2SLS / IV" }, { name = "Monte Carlo" }]
+++

**Original title:** *Tambangnya atau Uangnya? Pelacakan Aliran DBH Tambang hingga Celah Kemiskinan melalui 2SLS dan Simulasi Monte Carlo di 514 Kabupaten/Kota* (POISSON 2026 National Statistics Olympiad).

## I. Problem: The Resource Curse at District Scale

Indonesia's national poverty rate fell from 11.2% (2015) to 8.1% (March 2026, ~23 million people), still short of the SDG 1.2 target (~5.6% by 2030). Around **1.7 million poor residents** live in **57 districts** where mining contributes at least 20% of regional GDP (PDRB).

During the 2022–2023 commodity boom, extra Natural Resource Revenue Sharing (**DBH SDA**) exceeded the entire annual poverty gap in **47 of those 57 districts**. Yet local reserves often pile up as unspent regional budgets (**SiLPA**) — most starkly in **Kabupaten Bojonegoro**, which held **~Rp 2.07 trillion** in SiLPA at the end of 2025 while ~135,000 residents remained in poverty (roughly Rp 15M in reserves per poor resident vs. a Rp 0.4–0.8M annual per-capita poverty gap).

## II. Methodology: 2SLS + Monte Carlo Simulation

<div class="pipeline">514 districts (BPS + DJPK) -> composite SDG welfare index -> 2SLS (statutory formula x world commodity prices) -> Monte Carlo transfer simulation</div>

- **District panel (n = 514):** Harmonized official BPS socio-economic indicators and DJPK fiscal execution data across all 514 Indonesian kabupaten/kota (2018–2026) into a composite welfare index with peer-district comparisons.
- **Causal identification (2SLS):** Because mining revenue and local governance are jointly endogenous, we estimated district fiscal and poverty responses via **Two-Stage Least Squares**, instrumenting DBH SDA windfalls with statutory sharing formulas interacted with exogenous world commodity prices (with multiple-testing corrections).
- **Policy counterfactual (Monte Carlo):** Simulated targeted cash transfers in Bojonegoro under varying beneficiary-registry accuracy levels to quantify how inclusion/exclusion errors erode poverty-gap closure.

## III. Findings

Citizen welfare correlated much more strongly with non-mining economic structure than with mining share. Tracking each additional **Rp 1** of windfall DBH SDA through 2023 showed money stalling before reaching poor households:

| Fiscal / welfare outcome | Estimated response |
| --- | --- |
| Unspent regional reserves (SiLPA) per Rp 1 DBH | +Rp 0.42 (only effect remaining significant after multiple-testing correction) |
| Total regional spending per Rp 1 DBH | +Rp 0.25 (social protection spending increase not detected) |
| Poverty depth reduction | Not detected (cannot be ruled out as zero, driven mainly by Kalimantan coal districts) |
| Bojonegoro targeted transfers (Monte Carlo) | Rp 58–144B (3–7% of SiLPA) closes 27–47% of annual poverty gap |

In typical mining districts outside Bojonegoro, the simulated impact was substantially smaller, and in Bojonegoro itself, imperfect beneficiary registries sharply reduced effectiveness.

## IV. Policy Takeaway

Welfare differences across districts depend far more on **where and to whom** funds are spent than on mining output or DBH volume. Priority regions should be targeted using poverty data rather than DBH receipts, and beneficiary registries must be audited before expanding cash transfers.
