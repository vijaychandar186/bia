"""Regression analyses for eBay advertising campaign effectiveness.

Implements Parts B–F from the original study:
  B. Treatment period date bounds
  C. Pre/post revenue comparison within the treatment group
  D. Randomization check (pre-treatment balance)
  E. Ad effectiveness — log revenue model
  F. Ad effectiveness — level revenue model
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from loguru import logger


@dataclass(frozen=True)
class TreatmentPeriod:
    """Date bounds of the advertising treatment period."""

    start: pd.Timestamp
    end: pd.Timestamp

    @property
    def duration_days(self) -> int:
        return (self.end - self.start).days + 1

    def __str__(self) -> str:
        return f"{self.start.date()} → {self.end.date()} ({self.duration_days} days)"


def _with_log_revenue(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["log_revenue"] = np.log(out["revenue"])
    return out


def get_treatment_period(df: pd.DataFrame) -> TreatmentPeriod:
    """Extract start and end dates of the treatment period.

    Args:
        df: Cleaned DataFrame with ``isTreatmentPeriod`` and ``rDate`` columns.

    Returns:
        :class:`TreatmentPeriod` with start/end timestamps.
    """
    period = df[df["isTreatmentPeriod"] == 1]["rDate"]
    start, end = period.min(), period.max()
    logger.info("Treatment period: {}", TreatmentPeriod(start, end))
    return TreatmentPeriod(start=start, end=end)


def regression_treatment_effect(df: pd.DataFrame) -> Any:
    """Part C — log(revenue) ~ treatment period (treatment group only).

    Compares revenue before vs. during the ad-pause window for DMAs that
    had their ads switched off. A negative coefficient on ``isTreatmentPeriod``
    indicates revenue declined when ads were removed.

    Args:
        df: Cleaned full DataFrame.

    Returns:
        Fitted statsmodels OLS result.
    """
    data = _with_log_revenue(df[df["isTreatmentGroup"] == 1])
    model = smf.ols("log_revenue ~ C(isTreatmentPeriod)", data=data).fit()
    coef = model.params.get("C(isTreatmentPeriod)[T.1]", float("nan"))
    pval = model.pvalues.get("C(isTreatmentPeriod)[T.1]", float("nan"))
    logger.info("Treatment effect  coef={:.4f}  p={:.4f}", coef, pval)
    return model


def regression_randomization_check(df: pd.DataFrame) -> Any:
    """Part D — log(revenue) ~ treatment group (pre-treatment period only).

    Validates that treatment and control DMAs had similar revenue *before*
    the experiment. A non-significant coefficient confirms successful
    randomisation.

    Args:
        df: Cleaned full DataFrame.

    Returns:
        Fitted statsmodels OLS result.
    """
    data = _with_log_revenue(df[df["isTreatmentPeriod"] == 0])
    base = smf.ols("log_revenue ~ C(isTreatmentGroup)", data=data)
    # Cluster by DMA when there are enough clusters (≥10 per group): within-DMA
    # errors are correlated across days so naive SEs are artificially small.
    n_clusters = data["dma"].nunique()
    if n_clusters >= 10:
        model = base.fit(cov_type="cluster", cov_kwds={"groups": data["dma"]})
    else:
        model = base.fit()
    coef = model.params.get("C(isTreatmentGroup)[T.1]", float("nan"))
    pval = model.pvalues.get("C(isTreatmentGroup)[T.1]", float("nan"))
    logger.info("Randomisation check  coef={:.4f}  p={:.4f}", coef, pval)
    return model


def regression_ad_effectiveness_log(df: pd.DataFrame) -> Any:
    """Part E — log(revenue) ~ treatment group (post-treatment period only).

    Estimates the causal effect of eBay's ads on revenue (log scale).
    Treatment group = DMAs where ads were paused; control = ads continued.

    Args:
        df: Cleaned full DataFrame.

    Returns:
        Fitted statsmodels OLS result.
    """
    data = _with_log_revenue(df[df["isTreatmentPeriod"] == 1])
    model = smf.ols("log_revenue ~ C(isTreatmentGroup)", data=data).fit()
    coef = model.params.get("C(isTreatmentGroup)[T.1]", float("nan"))
    pval = model.pvalues.get("C(isTreatmentGroup)[T.1]", float("nan"))
    logger.info("Ad effectiveness (log)  coef={:.4f}  p={:.4f}", coef, pval)
    return model


def regression_ad_effectiveness_level(df: pd.DataFrame) -> Any:
    """Part F — revenue ~ treatment group (post-treatment period only).

    Same as :func:`regression_ad_effectiveness_log` but in levels (dollars),
    providing an absolute rather than percentage interpretation.

    Args:
        df: Cleaned full DataFrame.

    Returns:
        Fitted statsmodels OLS result.
    """
    data = df[df["isTreatmentPeriod"] == 1].copy()
    model = smf.ols("revenue ~ C(isTreatmentGroup)", data=data).fit()
    coef = model.params.get("C(isTreatmentGroup)[T.1]", float("nan"))
    pval = model.pvalues.get("C(isTreatmentGroup)[T.1]", float("nan"))
    logger.info("Ad effectiveness (level)  coef={:.2f}  p={:.4f}", coef, pval)
    return model


def revenue_summary_table(df: pd.DataFrame) -> pd.DataFrame:
    """Compute mean revenue by treatment group × period.

    Args:
        df: Cleaned full DataFrame.

    Returns:
        DataFrame with columns ``Group``, ``Period``, ``Mean Revenue ($)``.
    """
    group_labels = {0: "Control", 1: "Treatment"}
    period_labels = {0: "Pre-treatment", 1: "Post-treatment"}

    summary = (
        df.groupby(["isTreatmentGroup", "isTreatmentPeriod"])["revenue"]
        .mean()
        .reset_index()
    )
    summary["isTreatmentGroup"] = summary["isTreatmentGroup"].map(group_labels)
    summary["isTreatmentPeriod"] = summary["isTreatmentPeriod"].map(period_labels)
    return summary.rename(
        columns={
            "isTreatmentGroup": "Group",
            "isTreatmentPeriod": "Period",
            "revenue": "Mean Revenue ($)",
        }
    )
