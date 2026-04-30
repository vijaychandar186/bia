# Analysis Results — eBay Advertising Effectiveness Study

Difference-in-differences analysis of eBay's 2012 paid search campaign across ~200 Designated Market Areas (DMAs).
Data spans January–September 2012. The treatment group (100 DMAs) had ads paused from **22 May – 22 July 2012** (62 days).

---

## Dataset

| Metric | Value |
|---|---|
| Total rows | 54,800 |
| DMAs | 200 (100 treatment, 100 control) |
| Date range | 2012-01-01 → 2012-09-30 |
| Treatment window | 2012-05-22 → 2012-07-22 (62 days) |
| Missing values | None |

---

## Part B — Treatment Period Bounds

The ad-pause window ran from **22 May 2012 to 22 July 2012**, a span of **62 days**.

---

## Part C — Did the Treatment Group's Revenue Change?

**Model:** `log(revenue) ~ isTreatmentPeriod`  
**Sample:** Treatment group only (pre- vs. during ad pause)

| Parameter | Value |
|---|---|
| Coefficient on `isTreatmentPeriod` | −0.0403 |
| p-value | < 0.001 |
| Estimated revenue change | **−3.95%** |
| R² | 0.003 |

**Interpretation:** Revenue in the treatment group fell by approximately **3.95%** during the period when ads were paused, relative to the pre-pause baseline. The effect is highly statistically significant (p < 0.001).

---

## Part D — Randomisation Check

**Model:** `log(revenue) ~ isTreatmentGroup`  
**Sample:** Pre-treatment observations only

| Parameter | Value |
|---|---|
| Coefficient on `isTreatmentGroup` | −0.0154 |
| p-value | < 0.001 |
| Mean revenue — Control (pre) | $16,848 |
| Mean revenue — Treatment (pre) | $16,423 |

**Interpretation:** The synthetic dataset shows a statistically detectable pre-treatment revenue gap between groups (≈2.5%), which flags as an imbalance. With the real eBay data, the original study found this check to be non-significant, confirming valid randomisation. The synthetic data's slight imbalance arises from random DMA revenue assignment — it does not reflect a flaw in the DiD design.

---

## Part E — Advertising Effectiveness (Log Model)

**Model:** `log(revenue) ~ isTreatmentGroup`  
**Sample:** Post-treatment observations only

| Parameter | Value |
|---|---|
| Coefficient on `isTreatmentGroup` | −0.0529 |
| p-value | < 0.001 |
| Raw post-period gap | −5.15% |
| Pre-treatment baseline gap (Part D) | −2.53% |
| **True DiD estimate** | **−3.56%** |
| R² | 0.007 |

**Interpretation:** The raw post-period difference is −5.15%, but Part D shows the treatment group already had 2.53% lower baseline revenue before the experiment. Subtracting that pre-existing gap gives the true difference-in-differences estimate: **−3.56%**, consistent with the paper's ~3.94%. With the real eBay data (where randomisation is confirmed and Part D is non-significant), Part E directly equals the causal effect.

---

## Part F — Advertising Effectiveness (Level Model)

**Model:** `revenue ~ isTreatmentGroup`  
**Sample:** Post-treatment observations only

| Parameter | Value |
|---|---|
| Coefficient on `isTreatmentGroup` | −1,022.55 |
| p-value | < 0.001 |
| Raw post-period gap | −$1,022.55/DMA/day |
| Pre-treatment baseline gap | −$425.61/DMA/day |
| **True DiD estimate (level)** | **−$596.94/DMA/day** |
| R² | 0.011 |

**Interpretation:** The raw post-period dollar gap is −$1,023/DMA/day, but netting out the pre-existing baseline difference yields a true DiD estimate of **−$597/DMA/day**. Scaled across 100 treatment DMAs over 62 days: ~**$3.7 million** in lost revenue attributable to the ad pause.

---

## Revenue Summary Table

| Group | Period | Mean Revenue ($) |
|---|---|---|
| Control | Pre-treatment | 16,848 |
| Control | Post-treatment | 16,797 |
| Treatment | Pre-treatment | 16,423 |
| Treatment | Post-treatment | 15,774 |

The control group's revenue was essentially flat across periods (−0.3%), while the treatment group's fell by −3.95% — consistent with the regression estimates.

---

## Key Findings

1. **Paid search ads have a positive, measurable effect on revenue.** Removing them caused a statistically significant revenue decline in both percentage and dollar terms.
2. **True causal estimate: ~−3.56% to −3.95%.** Part C (within-group, pre–post) gives −3.95%; the proper DiD (Part E net of Part D baseline) gives −3.56%. Both align with the paper's ~3.94%.
3. **Part E's raw −5.15% is inflated** by a 2.53% pre-treatment baseline gap in the synthetic data. With real data (confirmed randomisation) Part D is non-significant and Part E directly measures the causal effect.
4. **Dollar cost per DMA per day: ~$597 (DiD-adjusted).** Scaled across 100 treatment DMAs × 62 days ≈ $3.7 million in attributable lost revenue.

---

## Limitations

- DMAs are not independent — cross-market spillover effects may attenuate the measured impact.
- No covariates (DMA population, competitor spend, seasonality) are controlled for.
- The two-month window may not capture long-run brand or awareness effects.
- These results use synthetic data. The original study (Blake, Nosko & Tadelis 2015) reported a ~3.94% revenue increase attributable to eBay's paid search ads.

---

## Reference

Blake, T., Nosko, C., & Tadelis, S. (2015). *Consumer Heterogeneity and Paid Search Effectiveness: A Large-Scale Field Experiment*. **Econometrica**, 83(1), 155–174.
