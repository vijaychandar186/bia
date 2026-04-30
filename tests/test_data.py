"""Tests for bia.data — loading, cleaning, and synthetic generation."""

from __future__ import annotations

import textwrap
from pathlib import Path

import pandas as pd
import pytest

from app.data import (
    REQUIRED_COLUMNS,
    clean_ebay_data,
    generate_synthetic_data,
    load_ebay_data,
)


class TestLoadEbayData:
    def test_load_valid_csv(self, tmp_path: Path) -> None:
        csv = tmp_path / "ebay.csv"
        csv.write_text(
            textwrap.dedent("""\
                date,dma,isTreatmentPeriod,isTreatmentGroup,revenue
                01/15/2012,501,0,1,12000.0
                01/15/2012,502,0,0,11000.0
            """)
        )
        df = load_ebay_data(csv)
        assert set(REQUIRED_COLUMNS).issubset(df.columns)
        assert len(df) == 2

    def test_raises_file_not_found(self, tmp_path: Path) -> None:
        with pytest.raises(FileNotFoundError):
            load_ebay_data(tmp_path / "missing.csv")

    def test_raises_on_missing_columns(self, tmp_path: Path) -> None:
        csv = tmp_path / "bad.csv"
        csv.write_text("date,dma\n01/01/2012,501\n")
        with pytest.raises(ValueError, match="missing required columns"):
            load_ebay_data(csv)


class TestCleanEbayData:
    def _make_raw(self, rows: list[dict[str, object]]) -> pd.DataFrame:
        return pd.DataFrame(rows)

    def test_parses_date_column(self) -> None:
        raw = self._make_raw(
            [{"date": "05/22/2012", "dma": 501, "isTreatmentPeriod": 1, "isTreatmentGroup": 1, "revenue": 5000.0}]
        )
        df = clean_ebay_data(raw)
        assert "rDate" in df.columns
        assert str(df["rDate"].dtype).startswith("datetime64")

    def test_drops_non_positive_revenue(self) -> None:
        raw = self._make_raw(
            [
                {"date": "01/01/2012", "dma": 501, "isTreatmentPeriod": 0, "isTreatmentGroup": 0, "revenue": -100.0},
                {"date": "01/01/2012", "dma": 502, "isTreatmentPeriod": 0, "isTreatmentGroup": 0, "revenue": 0.0},
                {"date": "01/01/2012", "dma": 503, "isTreatmentPeriod": 0, "isTreatmentGroup": 1, "revenue": 9000.0},
            ]
        )
        df = clean_ebay_data(raw)
        assert len(df) == 1
        assert df.iloc[0]["revenue"] == 9000.0

    def test_drops_null_revenue(self) -> None:
        raw = self._make_raw(
            [
                {"date": "01/01/2012", "dma": 501, "isTreatmentPeriod": 0, "isTreatmentGroup": 0, "revenue": None},
                {"date": "01/01/2012", "dma": 502, "isTreatmentPeriod": 0, "isTreatmentGroup": 1, "revenue": 5000.0},
            ]
        )
        df = clean_ebay_data(raw)
        assert len(df) == 1

    def test_output_columns(self) -> None:
        raw = self._make_raw(
            [{"date": "01/01/2012", "dma": 501, "isTreatmentPeriod": 0, "isTreatmentGroup": 0, "revenue": 5000.0}]
        )
        df = clean_ebay_data(raw)
        assert list(df.columns) == ["rDate", "dma", "isTreatmentPeriod", "isTreatmentGroup", "revenue"]


class TestGenerateSyntheticData:
    def test_returns_dataframe(self) -> None:
        df = generate_synthetic_data(n_dmas=10, seed=1)
        assert isinstance(df, pd.DataFrame)

    def test_correct_columns(self) -> None:
        df = generate_synthetic_data(n_dmas=10, seed=1)
        expected = {"rDate", "dma", "isTreatmentPeriod", "isTreatmentGroup", "revenue"}
        assert expected.issubset(df.columns)

    def test_dma_count(self) -> None:
        df = generate_synthetic_data(n_dmas=30, seed=2)
        assert df["dma"].nunique() == 30

    def test_half_treatment_group(self) -> None:
        df = generate_synthetic_data(n_dmas=40, seed=3)
        treatment_dmas = df[df["isTreatmentGroup"] == 1]["dma"].nunique()
        control_dmas = df[df["isTreatmentGroup"] == 0]["dma"].nunique()
        assert treatment_dmas == control_dmas == 20

    def test_all_revenue_positive(self) -> None:
        df = generate_synthetic_data(n_dmas=10, seed=4)
        assert (df["revenue"] > 0).all()

    def test_treatment_effect_direction(self) -> None:
        df = generate_synthetic_data(n_dmas=200, seed=5, treatment_effect=-0.20)
        treatment_post = df[(df["isTreatmentGroup"] == 1) & (df["isTreatmentPeriod"] == 1)]["revenue"].mean()
        treatment_pre = df[(df["isTreatmentGroup"] == 1) & (df["isTreatmentPeriod"] == 0)]["revenue"].mean()
        assert treatment_post < treatment_pre

    def test_reproducible_with_same_seed(self) -> None:
        df1 = generate_synthetic_data(n_dmas=10, seed=99)
        df2 = generate_synthetic_data(n_dmas=10, seed=99)
        pd.testing.assert_frame_equal(df1, df2)
