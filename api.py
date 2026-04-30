"""FastAPI backend — serves eBay advertising analysis results as JSON.

Run with:
    uv run uvicorn api:app --reload --port 8000
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from app.analysis import (
    get_treatment_period,
    regression_ad_effectiveness_level,
    regression_ad_effectiveness_log,
    regression_randomization_check,
    regression_treatment_effect,
    revenue_summary_table,
)
from app.data import clean_ebay_data, generate_synthetic_data, load_ebay_data

app = FastAPI(title="eBay Ad Effectiveness API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    # In production nginx proxies everything from the same origin, so CORS
    # headers are only exercised during local development.
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://localhost"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

DATA_PATH = Path("data/eBayData.csv")


def _load_data() -> Any:
    if DATA_PATH.exists():
        logger.info("Loading real dataset from {}", DATA_PATH)
        return clean_ebay_data(load_ebay_data(DATA_PATH))
    logger.info("Using synthetic dataset")
    return generate_synthetic_data(n_dmas=100)


@app.get("/api/treatment-period")
def treatment_period() -> dict[str, object]:
    """Start/end dates and duration of the ad-pause window."""
    df = _load_data()
    period = get_treatment_period(df)
    return {
        "start": str(period.start.date()),
        "end": str(period.end.date()),
        "duration_days": period.duration_days,
    }


@app.get("/api/summary")
def summary() -> dict[str, object]:
    """Mean revenue by treatment group × period (4 cells)."""
    df = _load_data()
    table = revenue_summary_table(df)
    return {"rows": table.to_dict(orient="records")}


@app.get("/api/revenue-timeseries")
def revenue_timeseries() -> dict[str, object]:
    """Daily average revenue for treatment and control groups."""
    df = _load_data()
    df["Group"] = df["isTreatmentGroup"].map({1: "Treatment", 0: "Control"})
    agg = (
        df.groupby(["rDate", "Group"])["revenue"]
        .mean()
        .reset_index()
        .sort_values("rDate")
    )
    treatment = agg[agg["Group"] == "Treatment"]
    control = agg[agg["Group"] == "Control"]

    dates = treatment["rDate"].dt.strftime("%Y-%m-%d").tolist()
    treatment_start = str(df[df["isTreatmentPeriod"] == 1]["rDate"].min().date())
    treatment_end = str(df[df["isTreatmentPeriod"] == 1]["rDate"].max().date())

    return {
        "dates": dates,
        "treatment": treatment["revenue"].round(2).tolist(),
        "control": control["revenue"].round(2).tolist(),
        "treatment_window": {"start": treatment_start, "end": treatment_end},
    }


def _regression_summary(result: Any, coef_key: str) -> dict[str, object]:
    return {
        "coef": round(float(result.params.get(coef_key, float("nan"))), 4),
        "pvalue": round(float(result.pvalues.get(coef_key, float("nan"))), 4),
        "r_squared": round(float(result.rsquared), 4),
        "n_obs": int(result.nobs),
    }


@app.get("/api/regressions")
def regressions() -> dict[str, object]:
    """Key statistics for all four OLS regressions."""
    df = _load_data()
    return {
        "treatment_effect": _regression_summary(
            regression_treatment_effect(df), "C(isTreatmentPeriod)[T.1]"
        ),
        "randomization_check": _regression_summary(
            regression_randomization_check(df), "C(isTreatmentGroup)[T.1]"
        ),
        "effectiveness_log": _regression_summary(
            regression_ad_effectiveness_log(df), "C(isTreatmentGroup)[T.1]"
        ),
        "effectiveness_level": _regression_summary(
            regression_ad_effectiveness_level(df), "C(isTreatmentGroup)[T.1]"
        ),
    }
