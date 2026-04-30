"""CLI entrypoint for the eBay advertising effectiveness analysis."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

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
from app.visualization import (
    plot_mean_revenue_bar,
    plot_revenue_over_time,
    plot_treatment_period_shading,
)


def cmd_analyse(args: argparse.Namespace) -> None:
    """Load data and run all five regression analyses."""
    if args.data:
        df = clean_ebay_data(load_ebay_data(args.data))
    else:
        logger.info("No data file provided — using synthetic dataset (n_dmas={})", args.dmas)
        df = generate_synthetic_data(n_dmas=args.dmas)

    period = get_treatment_period(df)
    print(f"\nTreatment period: {period}\n")

    print("── Revenue summary ──")
    print(revenue_summary_table(df).to_string(index=False))

    print("\n── Part C: Treatment effect (log revenue) ──")
    print(regression_treatment_effect(df).summary())

    print("\n── Part D: Randomisation check ──")
    print(regression_randomization_check(df).summary())

    print("\n── Part E: Ad effectiveness — log revenue ──")
    print(regression_ad_effectiveness_log(df).summary())

    print("\n── Part F: Ad effectiveness — level revenue ──")
    print(regression_ad_effectiveness_level(df).summary())


def cmd_plot(args: argparse.Namespace) -> None:
    """Generate and save visualisation plots."""
    import matplotlib
    matplotlib.use("Agg")

    if args.data:
        df = clean_ebay_data(load_ebay_data(args.data))
    else:
        logger.info("No data file provided — using synthetic dataset")
        df = generate_synthetic_data()

    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)

    fig = plot_revenue_over_time(df)
    fig.savefig(out / "revenue_over_time.png", dpi=150)
    logger.info("Saved revenue_over_time.png")

    fig = plot_treatment_period_shading(df)
    fig.savefig(out / "revenue_treatment_shaded.png", dpi=150)
    logger.info("Saved revenue_treatment_shaded.png")

    fig = plot_mean_revenue_bar(df)
    fig.savefig(out / "mean_revenue_bar.png", dpi=150)
    logger.info("Saved mean_revenue_bar.png")

    print(f"Plots written to {out}/")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="bia",
        description="eBay advertising effectiveness analysis (DiD regression)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_analyse = sub.add_parser("analyse", help="Run all regression analyses")
    p_analyse.add_argument("--data", metavar="CSV", help="Path to eBayData.csv")
    p_analyse.add_argument(
        "--dmas", type=int, default=100, metavar="N",
        help="Number of synthetic DMAs when --data is omitted (default: 100)",
    )
    p_analyse.set_defaults(func=cmd_analyse)

    p_plot = sub.add_parser("plot", help="Save visualisation plots to disk")
    p_plot.add_argument("--data", metavar="CSV", help="Path to eBayData.csv")
    p_plot.add_argument(
        "--output", default="artifacts", metavar="DIR",
        help="Output directory for plots (default: artifacts/)",
    )
    p_plot.set_defaults(func=cmd_plot)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    sys.exit(main())  # type: ignore[func-returns-value]
