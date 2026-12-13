"""Plotly charts for the Streamlit dashboard."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

TEAL = "#0f766e"
GOLD = "#c59a3d"
SLATE = "#475569"


def yield_heatmap(segment_df: pd.DataFrame) -> go.Figure:
    """Community x bedroom gross-yield heatmap."""
    plot_df = segment_df.dropna(subset=["source_yield_pct"]).copy()
    pivot = plot_df.pivot_table(
        index="community",
        columns="bedroom_code",
        values="source_yield_pct",
        aggfunc="first",
    )
    order = [c for c in ["Studio", "1 B/R", "2 B/R", "3 B/R", "4 B/R", "5 B/R"]
             if c in pivot.columns]
    pivot = pivot[order]
    fig = px.imshow(
        pivot,
        text_auto=".2f",
        aspect="auto",
        color_continuous_scale=["#fef3c7", "#5eead4", "#0f766e"],
        labels={"x": "Bedrooms", "y": "Community", "color": "Gross yield %"},
        title="Gross rental yield by community and bedroom count (%)",
    )
    fig.update_layout(height=max(360, 42 * len(pivot)), margin=dict(l=10, r=10, t=50, b=10))
    return fig


def yield_ranking_bar(community_df: pd.DataFrame, top_n: int = 15) -> go.Figure:
    plot_df = (
        community_df.dropna(subset=["source_yield_pct"])
        .nlargest(top_n, "source_yield_pct")
        .sort_values("source_yield_pct")
    )
    fig = px.bar(
        plot_df,
        x="source_yield_pct",
        y="community",
        orientation="h",
        color="is_core_community",
        color_discrete_map={True: GOLD, False: TEAL},
        labels={"source_yield_pct": "Gross yield %", "community": ""},
        title=f"Top {top_n} communities by gross yield (gold = Dacha core areas)",
        hover_data=["sales_n", "rent_contracts_n", "offplan_share_pct"],
    )
    fig.update_layout(height=520, showlegend=False, margin=dict(l=10, r=10, t=50, b=10))
    return fig


def psf_trend_chart(monthly_df: pd.DataFrame, community: str) -> go.Figure:
    plot_df = monthly_df[
        (monthly_df["community"] == community)
        & monthly_df["psf_median_aed"].notna()
    ].sort_values("month_start")
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=plot_df["month_start"],
            y=plot_df["psf_q3_aed"],
            line=dict(width=0),
            showlegend=False,
            hoverinfo="skip",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=plot_df["month_start"],
            y=plot_df["psf_q1_aed"],
            fill="tonexty",
            fillcolor="rgba(15,118,110,0.15)",
            line=dict(width=0),
            name="Middle 50% (Q1-Q3)",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=plot_df["month_start"],
            y=plot_df["psf_median_aed"],
            mode="lines",
            line=dict(color=SLATE, width=1, dash="dot"),
            name="Monthly median",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=plot_df["month_start"],
            y=plot_df["psf_rolling_3m_aed"],
            mode="lines",
            line=dict(color=TEAL, width=3),
            name="3-month rolling median",
        )
    )
    fig.update_layout(
        title=f"{community}: median price per sq ft (AED)",
        xaxis_title="Month",
        yaxis_title="AED per sq ft",
        height=460,
        margin=dict(l=10, r=10, t=50, b=10),
    )
    return fig


def offplan_ready_stack(community_df: pd.DataFrame) -> go.Figure:
    plot_df = community_df.sort_values("offplan_share_pct", ascending=True)
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=plot_df["est_ready_sales_n"],
            y=plot_df["community"],
            orientation="h",
            name="Estimated ready sales",
            marker_color=TEAL,
        )
    )
    fig.add_trace(
        go.Bar(
            x=plot_df["est_offplan_sales_n"],
            y=plot_df["community"],
            orientation="h",
            name="Estimated off-plan sales",
            marker_color=GOLD,
        )
    )
    fig.update_layout(
        barmode="stack",
        title="Estimated off-plan vs ready sales mix (last 12 complete months)",
        xaxis_title="Registered sales (estimated split from published share)",
        yaxis_title="",
        height=max(360, 44 * len(plot_df)),
        margin=dict(l=10, r=10, t=50, b=10),
    )
    return fig


def offplan_yield_scatter(community_df: pd.DataFrame) -> go.Figure:
    plot_df = community_df.dropna(subset=["source_yield_pct", "offplan_share_pct"])
    fig = px.scatter(
        plot_df,
        x="offplan_share_pct",
        y="source_yield_pct",
        size="sales_n",
        color="is_core_community",
        color_discrete_map={True: GOLD, False: TEAL},
        hover_name="community",
        labels={
            "offplan_share_pct": "Off-plan share of sales (%)",
            "source_yield_pct": "Gross yield (%)",
            "is_core_community": "Core area",
        },
        title="Off-plan share vs gross yield (bubble = sales volume)",
    )
    fig.update_layout(height=480, margin=dict(l=10, r=10, t=50, b=10))
    return fig


def pipeline_units_chart(pipeline_df: pd.DataFrame) -> go.Figure:
    plot_df = pipeline_df[pipeline_df["status"] == "Active"].copy()
    plot_df = plot_df.nlargest(15, "total_units").sort_values("total_units")
    fig = px.bar(
        plot_df,
        x="total_units",
        y="community",
        orientation="h",
        color="median_completion_pct",
        color_continuous_scale=["#fef3c7", "#0f766e"],
        labels={
            "total_units": "Units in active registered projects",
            "community": "",
            "median_completion_pct": "Median completion %",
        },
        title="Active project pipeline by community (top 15 by units)",
        hover_data=["projects_n", "median_completion_pct"],
    )
    fig.update_layout(height=520, margin=dict(l=10, r=10, t=50, b=10))
    return fig
