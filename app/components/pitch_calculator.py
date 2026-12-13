"""Broker Pitch Calculator tab."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from src.metrics import build_pitch_scenario, format_aed, format_pct


def _segment_options(segment_df: pd.DataFrame) -> pd.DataFrame:
    usable = segment_df.dropna(
        subset=["price_median_aed", "rent_median_aed", "sqft_median"]
    ).copy()
    usable = usable[
        (usable["price_median_aed"] > 0)
        & (usable["rent_median_aed"] > 0)
        & (usable["sqft_median"] > 0)
    ]
    return usable.sort_values(
        ["is_core_community", "community", "bedroom_sort"],
        ascending=[False, True, True],
    )


def render_pitch_calculator(segment_df: pd.DataFrame) -> None:
    st.subheader("Broker Pitch Calculator")
    st.write(
        "Pick a market segment to load its registered-price and rent "
        "benchmarks, then replace the price with the actual asking price. "
        "Service charges, vacancy, management and purchase costs are broker "
        "assumptions, not DLD/Ejari fields."
    )

    usable = _segment_options(segment_df)
    if usable.empty:
        st.warning("No segment has price, rent and size benchmarks together.")
        return

    labels = (
        usable["community"] + " — " + usable["bedroom_label"]
        + " (" + usable["confidence_label"] + ")"
    ).tolist()
    chosen_label = st.selectbox("Benchmark segment", labels, index=0)
    row = usable.iloc[labels.index(chosen_label)]

    st.caption(
        f"Benchmark evidence: {int(row['sales_n']):,} segment sales, "
        f"{int(row['rents_n']):,} rent contracts, "
        f"source gross yield {format_pct(row['source_yield_pct'])}."
    )

    left, right = st.columns(2)
    with left:
        purchase_price = st.number_input(
            "Asking / purchase price (AED)",
            min_value=50_000.0,
            value=float(row["price_median_aed"]),
            step=10_000.0,
        )
        expected_rent = st.number_input(
            "Expected annual rent (AED)",
            min_value=0.0,
            value=float(row["rent_median_aed"]),
            step=1_000.0,
        )
        unit_sqft = st.number_input(
            "Unit size (sq ft)",
            min_value=100.0,
            value=float(row["sqft_median"]),
            step=10.0,
        )
    with right:
        service_per_sqft = st.number_input(
            "Assumed service charge (AED/sq ft/year)",
            min_value=0.0,
            value=14.0,
            step=1.0,
        )
        vacancy_pct = st.slider("Assumed vacancy (%)", 0.0, 30.0, 5.0, 0.5)
        management_pct = st.slider("Assumed management fee (% of rent)", 0.0, 20.0, 5.0, 0.5)
        maintenance = st.number_input(
            "Assumed maintenance (AED/year)", min_value=0.0, value=3_000.0, step=500.0
        )
        purchase_costs_pct = st.slider(
            "Assumed purchase costs (% of price)", 0.0, 15.0, 6.0, 0.5
        )

    scenario = build_pitch_scenario(
        purchase_price_aed=purchase_price,
        expected_annual_rent_aed=expected_rent,
        unit_sqft=unit_sqft,
        service_charge_per_sqft_aed=service_per_sqft,
        vacancy_pct=vacancy_pct,
        management_pct=management_pct,
        maintenance_aed=maintenance,
        purchase_costs_pct=purchase_costs_pct,
    )

    st.markdown("#### Investor summary")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Gross yield", format_pct(scenario.gross_yield_pct))
    c2.metric("Net yield", format_pct(scenario.net_yield_pct))
    c3.metric("Net yield on all-in cost", format_pct(scenario.all_in_net_yield_pct))
    c4.metric(
        "Rent-only payback",
        f"{scenario.payback_years:.1f} years" if scenario.payback_years else "—",
    )

    summary = pd.DataFrame(
        [
            ["Expected annual rent", format_aed(scenario.expected_annual_rent_aed)],
            ["Service charges (assumed)", format_aed(-scenario.service_charge_aed)],
            ["Vacancy allowance (assumed)", format_aed(-scenario.vacancy_loss_aed)],
            ["Management fee (assumed)", format_aed(-scenario.management_fee_aed)],
            ["Maintenance (assumed)", format_aed(-scenario.maintenance_aed)],
            ["Net operating income", format_aed(scenario.net_operating_income_aed)],
            ["Purchase price", format_aed(scenario.purchase_price_aed)],
            ["Purchase costs (assumed)", format_aed(scenario.purchase_costs_aed)],
            ["All-in cash cost", format_aed(scenario.all_in_cost_aed)],
        ],
        columns=["Item", "AED"],
    )
    st.dataframe(summary, hide_index=True, width='stretch')

    st.markdown("#### Sensitivity: net yield if vacancy or service charges move")
    rows = []
    for vacancy in [0.0, 5.0, 10.0, 15.0]:
        record = {"Vacancy %": vacancy}
        for service in [8.0, 14.0, 20.0, 26.0]:
            alt = build_pitch_scenario(
                purchase_price_aed=purchase_price,
                expected_annual_rent_aed=expected_rent,
                unit_sqft=unit_sqft,
                service_charge_per_sqft_aed=service,
                vacancy_pct=vacancy,
                management_pct=management_pct,
                maintenance_aed=maintenance,
                purchase_costs_pct=purchase_costs_pct,
            )
            record[f"Service AED {service:.0f}/sq ft"] = round(
                alt.all_in_net_yield_pct, 2
            )
        rows.append(record)
    st.dataframe(pd.DataFrame(rows), hide_index=True, width='stretch')
    st.caption(
        "Net yield excludes financing, tax, rent growth and price growth. "
        "It is a cash-flow scenario, not a total-return forecast."
    )
