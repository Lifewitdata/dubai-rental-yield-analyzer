"""Top KPI cards."""

from __future__ import annotations

import pandas as pd
import streamlit as st


def render_kpi_cards(
    community_df: pd.DataFrame,
    segment_df: pd.DataFrame,
    data_through: str,
) -> None:
    core = community_df[community_df["is_core_community"]]
    headline = segment_df[
        (segment_df["confidence_label"] == "Headline benchmark")
        & segment_df["source_yield_pct"].notna()
    ]

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Communities covered", f"{community_df['community'].nunique():,}")
    col2.metric("Headline yield segments", f"{len(headline):,}")
    col3.metric(
        "Median core-area gross yield",
        f"{core['source_yield_pct'].median():.2f}%",
    )
    col4.metric("Data through", data_through)
