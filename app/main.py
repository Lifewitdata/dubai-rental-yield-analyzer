"""Dubai Rental Yield & Off-Plan vs Ready Market Analyzer.

Run from the project root:
    streamlit run app/main.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
APP_DIR = Path(__file__).resolve().parent
for path in (str(PROJECT_ROOT), str(APP_DIR)):
    if path not in sys.path:
        sys.path.insert(0, path)

from charts import (  # noqa: E402
    offplan_ready_stack,
    offplan_yield_scatter,
    pipeline_units_chart,
    psf_trend_chart,
    yield_heatmap,
    yield_ranking_bar,
)
from components.kpi_cards import render_kpi_cards  # noqa: E402
from components.pitch_calculator import render_pitch_calculator  # noqa: E402
from components.sidebar import render_sidebar  # noqa: E402
from src.config import DATA_THROUGH, PROCESSED_DIR, SOURCE_NAME  # noqa: E402

st.set_page_config(
    page_title="Dubai Rental Yield Analyzer",
    page_icon="🏙️",
    layout="wide",
)


@st.cache_data
def load_marts() -> dict[str, pd.DataFrame]:
    files = {
        "segments": "segment_yield_mart.parquet",
        "communities": "community_mart.parquet",
        "monthly": "monthly_trend_mart.parquet",
        "pipeline": "project_pipeline_mart.parquet",
        "projects": "project_detail_mart.parquet",
        "market_bedrooms": "market_bedroom_mart.parquet",
    }
    return {
        name: pd.read_parquet(PROCESSED_DIR / filename)
        for name, filename in files.items()
    }


def filter_segments(df: pd.DataFrame, filters: dict) -> pd.DataFrame:
    out = df.copy()
    if filters["communities"]:
        out = out[out["community"].isin(filters["communities"])]
    if filters["bedrooms"]:
        out = out[out["bedroom_code"].isin(filters["bedrooms"])]
    out = out[out["sales_n"] >= filters["min_sales"]]
    out = out[out["rents_n"] >= filters["min_rents"]]
    if filters["headline_only"]:
        out = out[out["confidence_label"] == "Headline benchmark"]
    return out


def main() -> None:
    st.title("Dubai Rental Yield & Off-Plan vs Ready Analyzer")
    st.write(
        "Broker decision support from registered Dubai sales and Ejari rents: "
        "where rent covers price best, how much of each market is off-plan, "
        "and what one asking price really yields after costs."
    )
    st.caption(
        f"Source: {SOURCE_NAME}, based on Dubai Land Department open data, "
        f"data through {DATA_THROUGH}. Aggregates under CC BY 4.0; "
        "not an official DLD product."
    )

    marts = load_marts()
    communities = marts["communities"]
    segments = marts["segments"]
    monthly = marts["monthly"]
    pipeline = marts["pipeline"]

    filters = render_sidebar(communities, segments)
    selected_communities = filters["communities"] or sorted(
        communities["community"].unique()
    )
    community_view = communities[
        communities["community"].isin(selected_communities)
    ].copy()
    segment_view = filter_segments(segments, filters)

    render_kpi_cards(communities, segments, DATA_THROUGH)

    tab_overview, tab_trend, tab_offplan, tab_pitch, tab_method = st.tabs(
        [
            "Yield overview",
            "Community trend",
            "Off-plan vs ready",
            "Broker Pitch Calculator",
            "Method & limits",
        ]
    )

    with tab_overview:
        if segment_view["source_yield_pct"].notna().any():
            st.plotly_chart(
                yield_heatmap(segment_view), width='stretch'
            )
        else:
            st.info("No yield segments match the current filters.")

        ranking_source = communities.copy()
        if filters["core_only"]:
            ranking_source = ranking_source[
                ranking_source["is_core_community"]
                | ranking_source["community"].isin(selected_communities)
            ]
        st.plotly_chart(
            yield_ranking_bar(ranking_source, top_n=15),
            width='stretch',
        )

        st.markdown("#### Segment evidence table")
        table = segment_view.sort_values(
            ["community", "bedroom_sort"]
        )[
            [
                "community",
                "bedroom_label",
                "sales_n",
                "price_median_aed",
                "psf_median_aed",
                "rent_median_aed",
                "rents_n",
                "source_yield_pct",
                "confidence_label",
            ]
        ].rename(
            columns={
                "community": "Community",
                "bedroom_label": "Segment",
                "sales_n": "Sales",
                "price_median_aed": "Median price (AED)",
                "psf_median_aed": "Median AED/sq ft",
                "rent_median_aed": "Median annual rent (AED)",
                "rents_n": "Rent contracts",
                "source_yield_pct": "Gross yield %",
                "confidence_label": "Confidence",
            }
        )
        st.dataframe(table, hide_index=True, width='stretch')

    with tab_trend:
        trend_community = st.selectbox(
            "Community", selected_communities, index=0
        )
        st.plotly_chart(
            psf_trend_chart(monthly, trend_community),
            width='stretch',
        )
        row = communities[communities["community"] == trend_community]
        if not row.empty:
            r = row.iloc[0]
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Median price", f"AED {r['price_median_aed']:,.0f}")
            c2.metric("Median AED/sq ft", f"{r['psf_median_aed']:,.0f}")
            c3.metric("Price/sq ft YoY", f"{r['psf_yoy_pct']:+.1f}%")
            c4.metric("Gross yield", f"{r['source_yield_pct']:.2f}%")
        st.caption(
            "Monthly medians move with the mix of homes sold. The 3-month "
            "rolling line and Q1-Q3 band stop one unusual month becoming "
            "the story."
        )

    with tab_offplan:
        st.plotly_chart(
            offplan_ready_stack(community_view), width='stretch'
        )
        st.plotly_chart(
            offplan_yield_scatter(communities), width='stretch'
        )
        st.plotly_chart(
            pipeline_units_chart(pipeline), width='stretch'
        )
        st.info(
            "Honest limit: the aggregate files publish off-plan share and "
            "project pipeline, not separate off-plan and ready price medians. "
            "This tab therefore compares market mix and future supply. An "
            "off-plan price premium needs row-level DLD transactions and is "
            "not claimed here."
        )

    with tab_pitch:
        render_pitch_calculator(segments)

    with tab_method:
        st.markdown(
            """
            #### How to read this dashboard

            - **Gross yield** is median annual Ejari rent divided by median
              registered sale price **inside the same community and bedroom
              segment**. Community yield is then summarised across segments,
              so studios are never mixed with villas.
            - **Segment benchmark, not a promise.** Sales and rent contracts
              are different properties. The yield describes a typical unit in
              the segment, not the exact flat a broker is selling.
            - **Sample sizes travel with every yield.** Thin segments are
              labelled instead of being hidden or dressed up as precise.
            - **Net yield needs assumptions.** Service charges, vacancy,
              management and purchase costs are broker inputs in the
              calculator. They are not DLD/Ejari fields.
            - **Off-plan share is a mix measure.** It shows how much current
              sales activity is off-plan and how much supply is in the
              registered pipeline. It does not by itself prove off-plan is
              cheaper or better value.

            #### Data grain

            Inputs in `data/sample/` are cleaned aggregates derived from
            Dubai Land Department open data: registered sales, Ejari rent
            contracts and the project registry. SQL in `sql/` rebuilds the
            segment, community, monthly-trend and pipeline marts in DuckDB;
            Streamlit reads the exported Parquet files.
            """
        )


if __name__ == "__main__":
    main()
