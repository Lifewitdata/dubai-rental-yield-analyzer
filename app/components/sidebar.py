"""Sidebar filters shared across dashboard tabs."""

from __future__ import annotations

import pandas as pd
import streamlit as st


def render_sidebar(
    community_df: pd.DataFrame, segment_df: pd.DataFrame
) -> dict:
    st.sidebar.header("Filters")

    core_only = st.sidebar.toggle("Dacha core areas only", value=True)

    all_communities = sorted(community_df["community"].dropna().unique())
    core_communities = sorted(
        community_df.loc[community_df["is_core_community"], "community"].unique()
    )
    default_communities = core_communities if core_only else all_communities[:15]

    selected_communities = st.sidebar.multiselect(
        "Communities",
        options=all_communities,
        default=[c for c in default_communities if c in all_communities],
    )

    bedroom_options = [
        b for b in ["Studio", "1 B/R", "2 B/R", "3 B/R", "4 B/R", "5 B/R"]
        if b in set(segment_df["bedroom_code"])
    ]
    selected_bedrooms = st.sidebar.multiselect(
        "Bedroom count",
        options=bedroom_options,
        default=bedroom_options[:4],
    )

    min_sales = st.sidebar.slider(
        "Minimum segment sales behind a yield", 0, 500, 30, step=10
    )
    min_rents = st.sidebar.slider(
        "Minimum rent contracts behind a yield", 0, 1000, 30, step=10
    )
    headline_only = st.sidebar.toggle("Headline benchmarks only", value=False)

    st.sidebar.caption(
        "Yield is a segment benchmark from registered sales and rents. "
        "Sample-size filters stop thin segments looking precise."
    )

    return {
        "core_only": core_only,
        "communities": selected_communities,
        "bedrooms": selected_bedrooms,
        "min_sales": min_sales,
        "min_rents": min_rents,
        "headline_only": headline_only,
    }
