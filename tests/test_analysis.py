"""Tests for bia.analysis — regression models and summary utilities."""

from __future__ import annotations

import pandas as pd

from app.analysis import (
    TreatmentPeriod,
    get_treatment_period,
    regression_ad_effectiveness_level,
    regression_ad_effectiveness_log,
    regression_randomization_check,
    regression_treatment_effect,
    revenue_summary_table,
)


class TestGetTreatmentPeriod:
    def test_returns_treatment_period(self, synthetic_df: pd.DataFrame) -> None:
        period = get_treatment_period(synthetic_df)
        assert isinstance(period, TreatmentPeriod)

    def test_start_before_end(self, synthetic_df: pd.DataFrame) -> None:
        period = get_treatment_period(synthetic_df)
        assert period.start < period.end

    def test_duration_positive(self, synthetic_df: pd.DataFrame) -> None:
        period = get_treatment_period(synthetic_df)
        assert period.duration_days > 0

    def test_only_treatment_rows_in_period(self, synthetic_df: pd.DataFrame) -> None:
        period = get_treatment_period(synthetic_df)
        in_window = synthetic_df[
            (synthetic_df["rDate"] >= period.start) & (synthetic_df["rDate"] <= period.end)
        ]
        assert (in_window["isTreatmentPeriod"] == 1).all()


class TestRegressions:
    """Smoke-test each regression: fit succeeds, result has expected attributes."""

    def test_treatment_effect_runs(self, synthetic_df: pd.DataFrame) -> None:
        result = regression_treatment_effect(synthetic_df)
        assert hasattr(result, "params")
        assert hasattr(result, "pvalues")
        assert result.nobs > 0

    def test_randomization_check_runs(self, synthetic_df: pd.DataFrame) -> None:
        result = regression_randomization_check(synthetic_df)
        assert hasattr(result, "params")
        assert result.nobs > 0

    def test_ad_effectiveness_log_runs(self, synthetic_df: pd.DataFrame) -> None:
        result = regression_ad_effectiveness_log(synthetic_df)
        assert hasattr(result, "params")
        assert result.nobs > 0

    def test_ad_effectiveness_level_runs(self, synthetic_df: pd.DataFrame) -> None:
        result = regression_ad_effectiveness_level(synthetic_df)
        assert hasattr(result, "params")
        assert result.nobs > 0

    def test_treatment_effect_negative_with_large_shock(self) -> None:
        from app.data import generate_synthetic_data

        df = generate_synthetic_data(n_dmas=200, seed=7, treatment_effect=-0.30)
        result = regression_treatment_effect(df)
        coef = result.params.get("C(isTreatmentPeriod)[T.1]", 0.0)
        assert coef < 0, "Expected negative coefficient with a large negative treatment shock"

    def test_randomization_check_returns_fitted_model(self) -> None:
        from app.data import generate_synthetic_data

        df = generate_synthetic_data(n_dmas=50, seed=8, treatment_effect=0.0)
        result = regression_randomization_check(df)
        assert hasattr(result, "pvalues")
        assert "C(isTreatmentGroup)[T.1]" in result.pvalues
        assert result.nobs > 0


class TestRevenueSummaryTable:
    def test_returns_dataframe(self, synthetic_df: pd.DataFrame) -> None:
        table = revenue_summary_table(synthetic_df)
        assert isinstance(table, pd.DataFrame)

    def test_has_four_rows(self, synthetic_df: pd.DataFrame) -> None:
        table = revenue_summary_table(synthetic_df)
        assert len(table) == 4

    def test_expected_columns(self, synthetic_df: pd.DataFrame) -> None:
        table = revenue_summary_table(synthetic_df)
        assert set(table.columns) == {"Group", "Period", "Mean Revenue ($)"}

    def test_group_labels(self, synthetic_df: pd.DataFrame) -> None:
        table = revenue_summary_table(synthetic_df)
        assert set(table["Group"]) == {"Treatment", "Control"}

    def test_period_labels(self, synthetic_df: pd.DataFrame) -> None:
        table = revenue_summary_table(synthetic_df)
        assert set(table["Period"]) == {"Pre-treatment", "Post-treatment"}

    def test_all_revenues_positive(self, synthetic_df: pd.DataFrame) -> None:
        table = revenue_summary_table(synthetic_df)
        assert (table["Mean Revenue ($)"] > 0).all()
