"""bia — eBay Advertising Effectiveness Analysis.

Provides data loading, regression analysis, and visualisation utilities
for evaluating eBay's search-ad campaign using a difference-in-differences
(DiD) framework across Designated Market Areas (DMAs).
"""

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

__all__ = [
    "load_ebay_data",
    "clean_ebay_data",
    "generate_synthetic_data",
    "get_treatment_period",
    "regression_treatment_effect",
    "regression_randomization_check",
    "regression_ad_effectiveness_log",
    "regression_ad_effectiveness_level",
    "revenue_summary_table",
    "plot_revenue_over_time",
    "plot_treatment_period_shading",
    "plot_mean_revenue_bar",
]
