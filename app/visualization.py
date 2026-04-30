"""Visualisation utilities for eBay DMA advertising analysis."""

from __future__ import annotations

import matplotlib.figure
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

_PALETTE = {"Treatment Group": "#FF6666", "Control Group": "#333333"}


def _add_group_label(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["Group"] = out["isTreatmentGroup"].map({1: "Treatment Group", 0: "Control Group"})
    return out


def plot_revenue_over_time(
    df: pd.DataFrame,
    figsize: tuple[int, int] = (12, 5),
) -> matplotlib.figure.Figure:
    """Line chart of average daily revenue for treatment vs. control groups.

    Args:
        df: Cleaned DataFrame.
        figsize: Matplotlib figure size ``(width, height)`` in inches.

    Returns:
        Matplotlib :class:`~matplotlib.figure.Figure`.
    """
    plot_df = _add_group_label(df)
    plot_data = plot_df.groupby(["rDate", "Group"])["revenue"].mean().reset_index()

    fig, ax = plt.subplots(figsize=figsize)
    sns.lineplot(
        data=plot_data,
        x="rDate",
        y="revenue",
        hue="Group",
        palette=_PALETTE,
        linewidth=1.5,
        ax=ax,
    )
    ax.set_title("Average Daily Revenue: Treatment vs. Control Group", fontsize=13)
    ax.set_xlabel("Date")
    ax.set_ylabel("Average Revenue ($)")
    ax.legend(title="")
    fig.tight_layout()
    return fig


def plot_treatment_period_shading(
    df: pd.DataFrame,
    figsize: tuple[int, int] = (12, 5),
) -> matplotlib.figure.Figure:
    """Revenue over time with the treatment window shaded in blue.

    Args:
        df: Cleaned DataFrame.
        figsize: Matplotlib figure size ``(width, height)`` in inches.

    Returns:
        Matplotlib :class:`~matplotlib.figure.Figure`.
    """
    plot_df = _add_group_label(df)
    plot_data = plot_df.groupby(["rDate", "Group"])["revenue"].mean().reset_index()

    treatment_start = df[df["isTreatmentPeriod"] == 1]["rDate"].min()
    treatment_end = df[df["isTreatmentPeriod"] == 1]["rDate"].max()

    fig, ax = plt.subplots(figsize=figsize)
    sns.lineplot(
        data=plot_data,
        x="rDate",
        y="revenue",
        hue="Group",
        palette=_PALETTE,
        linewidth=1.5,
        ax=ax,
    )
    ax.axvspan(treatment_start, treatment_end, alpha=0.12, color="#4488FF", label="Treatment window")
    ax.set_title("Average Revenue with Treatment Period Highlighted", fontsize=13)
    ax.set_xlabel("Date")
    ax.set_ylabel("Average Revenue ($)")
    handles, labels = ax.get_legend_handles_labels()
    ax.legend(handles, labels, title="")
    fig.tight_layout()
    return fig


def plot_mean_revenue_bar(
    df: pd.DataFrame,
    figsize: tuple[int, int] = (8, 5),
) -> matplotlib.figure.Figure:
    """Grouped bar chart of mean revenue by group × period.

    Args:
        df: Cleaned DataFrame.
        figsize: Matplotlib figure size ``(width, height)`` in inches.

    Returns:
        Matplotlib :class:`~matplotlib.figure.Figure`.
    """
    plot_df = _add_group_label(df)
    plot_df["Period"] = plot_df["isTreatmentPeriod"].map({0: "Pre-treatment", 1: "Post-treatment"})
    summary = plot_df.groupby(["Group", "Period"])["revenue"].mean().reset_index()

    fig, ax = plt.subplots(figsize=figsize)
    sns.barplot(
        data=summary,
        x="Group",
        y="revenue",
        hue="Period",
        palette="muted",
        ax=ax,
    )
    ax.set_title("Mean Revenue by Group and Period", fontsize=13)
    ax.set_ylabel("Mean Revenue ($)")
    ax.set_xlabel("")
    ax.legend(title="")
    fig.tight_layout()
    return fig
