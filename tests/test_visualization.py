"""Tests for bia.visualization — smoke-tests for plot functions."""

from __future__ import annotations

import matplotlib
import matplotlib.figure
import pandas as pd

matplotlib.use("Agg")

from app.visualization import (
    plot_mean_revenue_bar,
    plot_revenue_over_time,
    plot_treatment_period_shading,
)


class TestPlotRevenue:
    def test_returns_figure(self, synthetic_df: pd.DataFrame) -> None:
        fig = plot_revenue_over_time(synthetic_df)
        assert isinstance(fig, matplotlib.figure.Figure)
        matplotlib.pyplot.close(fig)

    def test_has_legend(self, synthetic_df: pd.DataFrame) -> None:
        import matplotlib.pyplot as plt

        fig = plot_revenue_over_time(synthetic_df)
        ax = fig.axes[0]
        legend = ax.get_legend()
        assert legend is not None
        assert len(legend.get_texts()) == 2
        plt.close(fig)


class TestPlotTreatmentShading:
    def test_returns_figure(self, synthetic_df: pd.DataFrame) -> None:
        fig = plot_treatment_period_shading(synthetic_df)
        assert isinstance(fig, matplotlib.figure.Figure)
        matplotlib.pyplot.close(fig)


class TestPlotMeanRevenueBar:
    def test_returns_figure(self, synthetic_df: pd.DataFrame) -> None:
        fig = plot_mean_revenue_bar(synthetic_df)
        assert isinstance(fig, matplotlib.figure.Figure)
        matplotlib.pyplot.close(fig)
