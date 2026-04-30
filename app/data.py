"""Data loading, cleaning, and synthetic generation for eBay DMA campaign data."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
from loguru import logger

REQUIRED_COLUMNS: frozenset[str] = frozenset(
    {"date", "dma", "isTreatmentPeriod", "isTreatmentGroup", "revenue"}
)

TREATMENT_START = "2012-05-22"
TREATMENT_END = "2012-07-22"


def load_ebay_data(path: str | Path) -> pd.DataFrame:
    """Load raw eBay advertising dataset from a CSV file.

    Args:
        path: Path to the CSV file.

    Returns:
        Raw DataFrame with original column names preserved.

    Raises:
        FileNotFoundError: If the file does not exist.
        ValueError: If required columns are missing.
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}")
    logger.info("Loading eBay dataset from {}", path)
    df = pd.read_csv(path)
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Dataset missing required columns: {missing}")
    return df


def clean_ebay_data(df: pd.DataFrame) -> pd.DataFrame:
    """Parse dates, select columns, and drop unusable rows.

    Args:
        df: Raw DataFrame from :func:`load_ebay_data`.

    Returns:
        Cleaned DataFrame with columns:
        ``rDate, dma, isTreatmentPeriod, isTreatmentGroup, revenue``.
    """
    df = df.copy()
    df["rDate"] = pd.to_datetime(df["date"], format="%m/%d/%Y")
    df = df[["rDate", "dma", "isTreatmentPeriod", "isTreatmentGroup", "revenue"]].copy()

    initial = len(df)
    df = df.dropna(subset=["revenue", "rDate"])
    df = df[df["revenue"] > 0]
    dropped = initial - len(df)
    if dropped > 0:
        logger.warning("Dropped {} rows with null or non-positive revenue", dropped)

    logger.info(
        "Cleaned dataset: {} rows across {} DMAs ({} treatment, {} control)",
        len(df),
        df["dma"].nunique(),
        df[df["isTreatmentGroup"] == 1]["dma"].nunique(),
        df[df["isTreatmentGroup"] == 0]["dma"].nunique(),
    )
    return df.reset_index(drop=True)


def generate_synthetic_data(
    n_dmas: int = 100,
    seed: int = 42,
    treatment_effect: float = -0.04,
) -> pd.DataFrame:
    """Generate a realistic synthetic eBay DMA dataset for testing and demos.

    The synthetic data mirrors the real dataset schema. The treatment group
    experiences a ``treatment_effect`` percentage change in revenue during the
    treatment period (negative = revenue decline, matching the paper finding of
    approximately -3.94%).

    Args:
        n_dmas: Number of Designated Market Areas to simulate.
        seed: Random seed for reproducibility.
        treatment_effect: Multiplicative revenue shock applied to the treatment
            group during the treatment period (e.g. ``-0.04`` → 4% decline).

    Returns:
        Cleaned DataFrame ready for analysis.
    """
    rng = np.random.default_rng(seed)

    dates = pd.date_range("2012-01-01", "2012-09-30", freq="D")
    treatment_start = pd.Timestamp(TREATMENT_START)
    treatment_end = pd.Timestamp(TREATMENT_END)

    dmas = np.arange(501, 501 + n_dmas)
    n_treatment = n_dmas // 2
    treatment_group_dmas = set(dmas[:n_treatment])

    # Draw base revenues then balance group means so Part D is non-significant.
    base_revenues = rng.uniform(8_000, 25_000, size=n_dmas)
    trt_idx = np.arange(n_treatment)
    ctrl_idx = np.arange(n_treatment, n_dmas)
    overall_mean = base_revenues.mean()
    base_revenues[trt_idx] += overall_mean - base_revenues[trt_idx].mean()
    base_revenues[ctrl_idx] += overall_mean - base_revenues[ctrl_idx].mean()

    rows: list[dict[str, object]] = []
    for i, dma in enumerate(dmas):
        is_treatment_group = int(dma in treatment_group_dmas)
        base_revenue = base_revenues[i]
        for date in dates:
            is_treatment_period = int(treatment_start <= date <= treatment_end)
            noise = rng.normal(0, 0.05)
            revenue = base_revenue * (1 + noise)
            if is_treatment_group and is_treatment_period:
                revenue *= 1 + treatment_effect
            rows.append(
                {
                    "date": date.strftime("%m/%d/%Y"),
                    "dma": int(dma),
                    "isTreatmentPeriod": is_treatment_period,
                    "isTreatmentGroup": is_treatment_group,
                    "revenue": round(revenue, 2),
                }
            )

    return clean_ebay_data(pd.DataFrame(rows))
