"""Shared pytest fixtures."""

from __future__ import annotations

import pandas as pd
import pytest

from app.data import generate_synthetic_data


@pytest.fixture(scope="session")
def synthetic_df() -> pd.DataFrame:
    """Small synthetic dataset (20 DMAs) shared across the test session."""
    return generate_synthetic_data(n_dmas=20, seed=0)
