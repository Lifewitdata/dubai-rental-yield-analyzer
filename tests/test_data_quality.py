"""Data-quality and metric tests.

Run from the project root:
    python -m pytest tests -q
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.config import CORE_COMMUNITIES, PROCESSED_DIR  # noqa: E402
from src.metrics import (  # noqa: E402
    build_pitch_scenario,
    estimated_offplan_ready_counts,
    gross_yield_pct,
)


@pytest.fixture(scope="module")
def segments() -> pd.DataFrame:
    return pd.read_parquet(PROCESSED_DIR / "segment_yield_mart.parquet")


@pytest.fixture(scope="module")
def communities() -> pd.DataFrame:
    return pd.read_parquet(PROCESSED_DIR / "community_mart.parquet")


@pytest.fixture(scope="module")
def monthly() -> pd.DataFrame:
    return pd.read_parquet(PROCESSED_DIR / "monthly_trend_mart.parquet")


def test_core_communities_present(communities: pd.DataFrame) -> None:
    present = set(communities["community"])
    for community in CORE_COMMUNITIES:
        assert community in present


def test_no_negative_prices_or_rents(segments: pd.DataFrame) -> None:
    for column in ["price_median_aed", "psf_median_aed", "rent_median_aed"]:
        values = segments[column].dropna()
        assert (values > 0).all(), column


def test_yields_inside_review_band(segments: pd.DataFrame) -> None:
    yields = segments["source_yield_pct"].dropna()
    assert yields.between(2.0, 15.0).all()


def test_headline_segments_have_enough_evidence(segments: pd.DataFrame) -> None:
    headline = segments[segments["confidence_label"] == "Headline benchmark"]
    assert not headline.empty
    assert (headline["sales_n"] >= 30).all()
    assert (headline["rents_n"] >= 30).all()
    assert (headline["quality"] == "ok").all()


def test_offplan_share_is_a_percentage(communities: pd.DataFrame) -> None:
    shares = communities["offplan_share_pct"].dropna()
    assert shares.between(0, 100).all()


def test_estimated_split_adds_back_to_total(communities: pd.DataFrame) -> None:
    total = (
        communities["est_offplan_sales_n"] + communities["est_ready_sales_n"]
    )
    pd.testing.assert_series_equal(
        total, communities["sales_n"].astype(float), check_names=False
    )


def test_monthly_trend_is_chronological(monthly: pd.DataFrame) -> None:
    for _, group in monthly.groupby("community"):
        months = pd.to_datetime(group["month_start"]).sort_values()
        assert months.is_monotonic_increasing


def test_gross_yield_formula() -> None:
    assert gross_yield_pct(90_000, 1_500_000) == pytest.approx(6.0)
    with pytest.raises(ValueError):
        gross_yield_pct(90_000, 0)


def test_pitch_scenario_net_below_gross() -> None:
    scenario = build_pitch_scenario(
        purchase_price_aed=1_450_000,
        expected_annual_rent_aed=95_000,
        unit_sqft=750,
        service_charge_per_sqft_aed=14,
        vacancy_pct=5,
        management_pct=5,
        maintenance_aed=3_000,
        purchase_costs_pct=6,
    )
    assert scenario.gross_yield_pct == pytest.approx(6.5517, abs=0.001)
    assert scenario.net_operating_income_aed == pytest.approx(72_000)
    assert scenario.net_yield_pct < scenario.gross_yield_pct
    assert scenario.all_in_net_yield_pct < scenario.net_yield_pct
    assert scenario.payback_years is not None


def test_offplan_ready_split() -> None:
    offplan, ready = estimated_offplan_ready_counts(1_000, 58.2)
    assert offplan == pytest.approx(582)
    assert ready == pytest.approx(418)
    with pytest.raises(ValueError):
        estimated_offplan_ready_counts(1_000, 101)
