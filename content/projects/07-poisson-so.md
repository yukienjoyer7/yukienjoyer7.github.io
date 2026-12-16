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

We wrote this paper (*Tambangnya atau Uangnya? Pelacakan Aliran DBH Tambang hingga Celah Kemiskinan melalui 2SLS dan Simulasi Monte Carlo di 514 Kabupaten/Kota*) for the POISSON 2026 National Statistics Olympiad at Politeknik Statistika STIS, where it won 2nd Winner and Best Presentation.

Indonesia's national poverty rate fell from 11.2% in 2015 to 8.1% by March 2026 (~23 million people), still short of the SDG 1.2 target (~5.6% by 2030). Roughly 1.7 million poor residents live in 57 districts where mining accounts for at least 20% of regional GDP (PDRB). During the 2022 to 2023 commodity boom, extra {{< tip id="dbhsda" num="01" title="DBH SDA" note="Dana Bagi Hasil Sumber Daya Alam: statutory revenue transfers from Indonesia's central government back to resource-producing regions (32% to producing districts for onshore mining since 2023)." />}} transfers exceeded the entire annual {{< tip id="p1gap" num="02" title="Poverty gap (P1)" note="Total expenditure shortfall needed to lift every poor resident up to the poverty line. Unlike headcount poverty (P0), P1 measures how deep poverty actually is." />}} in 47 of those 57 districts.

<figure class="post-figure">
  <img src="/assets/projects/poisson-dbh-gap.webp" alt="Log-log scatter showing extra 2022-2023 DBH SDA exceeded the annual poverty gap in 47 of 57 mining districts" loading="lazy">
  <figcaption>Across 47 of 57 mining districts (>=20% PDRB from mining in 2019), extra 2022–2023 DBH SDA windfalls exceeded the entire annual poverty gap.</figcaption>
</figure>

Yet the money often sits untouched as unspent regional reserves ({{< tip id="silpa" num="03" title="SiLPA" note="Sisa Lebih Pembiayaan Anggaran: unspent year-end regional budget surplus carried over to the next fiscal year." />}}). Kabupaten Bojonegoro is the starkest case: by late 2025 it held roughly Rp 2.07 trillion in SiLPA while ~135,000 residents lived below the poverty line, around Rp 15 million in idle reserves per poor resident against an annual poverty gap of Rp 0.4 to 0.8 million per person. We wanted to trace where each extra rupiah of mining revenue actually goes across all 514 Indonesian kabupaten/kota.

## I. Separating windfall revenue from local governance

Simply correlating mining transfers with poverty mixes up resource wealth, regional development, and local governance capacity. We harmonized official BPS socio-economic series and DJPK fiscal execution data across all 514 districts (dropping Kota Pasuruan for missing 2024 mining PDRB and Kepulauan Seribu, which records offshore oil/gas without receiving DBH, leaving 512 districts in cross-sectional regressions).

<div class="pipeline">514 districts (BPS + DJPK) -&gt; composite SDG welfare index -&gt; 2SLS (statutory formula x world commodity prices) -&gt; Monte Carlo transfer simulation</div>

To isolate causal fiscal responses, we used {{< tip id="twosls" num="04" title="2SLS / IV" note="Two-Stage Least Squares instrumental variables regression. Isolates exogenous variation in district DBH windfalls by interacting fixed statutory sharing formulas with global commodity price shocks." />}}, instrumenting district DBH SDA windfalls with statutory sharing formulas interacted with exogenous world commodity prices, using province-level jackknife confidence intervals and {{< tip id="holm" num="05" title="Holm correction" note="Step-down multiple-testing correction controlling family-wise error rate across all fiscal and welfare outcomes tested simultaneously." />}} across outcomes.

## II. Where each extra Rp 1 of DBH actually went

First, welfare tracked non-mining economic structure far more closely than mining output (`R²` 0.44 to 0.71 across welfare indicators, VIF below 1.7). Second, tracing each additional Rp 1 of 2022–2023 DBH windfall through 2023 showed money piling up in reserves before reaching households: SiLPA jumped by +Rp 0.42 and total spending rose by +Rp 0.25 (including +Rp 0.14 in capital spending), while social protection spending showed no detectable increase (at most ~Rp 0.03). After Holm multiple-testing correction, only the +Rp 0.42 SiLPA increase remained statistically significant (`p = 0.006`).

<figure class="post-figure">
  <img src="/assets/projects/poisson-silpa-flow.webp" alt="2SLS estimates of fiscal and poverty responses per Rp 1 of extra DBH SDA across full sample and robustness exclusions" loading="lazy">
  <figcaption>2SLS response per additional Rp 1 of DBH SDA (95% province-jackknife intervals). Extra revenue flows first into SiLPA (+Rp 0.42) and capital spending (+Rp 0.14), while social protection and poverty depth (P1) show no clear shift.</figcaption>
</figure>

The timing made the bottleneck even clearer: in 2022, SiLPA absorbed 59% of the DBH windfall while spending didn't move at all; spending only started catching up in 2023, and aggregate SiLPA across 48 mining districts with complete records ticked down from Rp 18.0 trillion at end-2023 to Rp 14.7 trillion at end-2024. Meanwhile, poverty depth (P1) fell at a median of 15% in mining districts versus 12% in peer districts, with no statistically clear windfall effect.

Sensitivity checks kept us honest about leverage: roughly 82% of the full-sample 2SLS weight came from East Kalimantan coal districts. Dropping East Kalimantan or Mahakam Hulu shifted the point estimates toward higher spending (Rp 0.38 to 0.69) and smaller SiLPA (Rp 0.24 to 0.25), meaning the aggregate result primarily reflects Kalimantan coal booms rather than every mining district uniformly.

## III. Simulating targeted transfers in Bojonegoro

If idle reserves already exist, how much would it actually take to close the poverty gap? We ran a {{< tip id="montecarlo" num="06" title="Monte Carlo simulation" note="Stochastic counterfactual simulation sampling household expenditure distributions and registry targeting errors thousands of times to estimate poverty-gap closure under realistic imperfect targeting." />}} for Bojonegoro under realistic beneficiary-registry inclusion and exclusion errors.

Spending Rp 58 to 144 billion (just 3 to 7% of Bojonegoro's SiLPA) on targeted cash transfers closed 27 to 47% of the district's annual poverty gap. Two caveats showed up right away: imperfect beneficiary registries sharply eroded efficiency, and outside extreme surplus districts like Bojonegoro, the simulated closure in typical mining districts was much smaller.

<details class="post-details">
  <summary>Summary of 2SLS estimates &amp; Monte Carlo counterfactuals</summary>
  <div class="post-details-body">

| Outcome | Estimated Response | Notes |
| --- | --- | --- |
| Unspent reserves (SiLPA) per Rp 1 DBH (to 2023) | +Rp 0.42 | Only effect surviving Holm correction (`p = 0.006`) |
| Total regional spending per Rp 1 DBH (to 2023) | +Rp 0.25 | Capital spending +Rp 0.14; social protection &lt;= Rp 0.03 |
| Without East Kalimantan / Mahakam Hulu | Spending +Rp 0.38–0.69 | SiLPA +Rp 0.24–0.25 (82% full-sample leverage from Kaltim) |
| Poverty depth (P1) reduction | Not detected | Cannot rule out zero; median -15% vs -12% in peer districts |
| Bojonegoro targeted transfers (Monte Carlo) | Rp 58–144B (3–7% SiLPA) | Closes 27–47% of annual poverty gap; sensitive to registry error |

  </div>
</details>

## IV. Policy takeaway

District welfare differences track where and to whom money is spent far more than how much ore is in the ground. Because DBH is allocated by extraction location rather than poverty need, priority districts should be identified directly from poverty-depth data, and local beneficiary registries need to be cleaned up before scaling targeted transfers out of idle reserves.
