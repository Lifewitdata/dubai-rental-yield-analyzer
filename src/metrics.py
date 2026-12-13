"""Business metrics for the Dubai Rental Yield Analyzer.

Every function here is deliberately small and testable. The Streamlit app and
the notebooks call the same logic, so a number shown to a broker can be traced
back to one definition.
"""

from __future__ import annotations

from dataclasses import dataclass


def gross_yield_pct(annual_rent_aed: float, purchase_price_aed: float) -> float:
    """Gross rental yield in percent: annual rent divided by price."""
    if purchase_price_aed <= 0:
        raise ValueError("purchase_price_aed must be positive")
    if annual_rent_aed < 0:
        raise ValueError("annual_rent_aed cannot be negative")
    return annual_rent_aed / purchase_price_aed * 100.0


@dataclass(frozen=True)
class PitchScenario:
    """One broker pitch-calculator scenario, all money values in AED."""

    purchase_price_aed: float
    expected_annual_rent_aed: float
    service_charge_aed: float
    vacancy_pct: float
    management_pct: float
    maintenance_aed: float
    purchase_costs_aed: float

    @property
    def vacancy_loss_aed(self) -> float:
        return self.expected_annual_rent_aed * self.vacancy_pct / 100.0

    @property
    def management_fee_aed(self) -> float:
        return self.expected_annual_rent_aed * self.management_pct / 100.0

    @property
    def total_annual_costs_aed(self) -> float:
        return (
            self.service_charge_aed
            + self.vacancy_loss_aed
            + self.management_fee_aed
            + self.maintenance_aed
        )

    @property
    def net_operating_income_aed(self) -> float:
        return self.expected_annual_rent_aed - self.total_annual_costs_aed

    @property
    def all_in_cost_aed(self) -> float:
        return self.purchase_price_aed + self.purchase_costs_aed

    @property
    def gross_yield_pct(self) -> float:
        return gross_yield_pct(
            self.expected_annual_rent_aed, self.purchase_price_aed
        )

    @property
    def net_yield_pct(self) -> float:
        return self.net_operating_income_aed / self.purchase_price_aed * 100.0

    @property
    def all_in_net_yield_pct(self) -> float:
        return self.net_operating_income_aed / self.all_in_cost_aed * 100.0

    @property
    def payback_years(self) -> float | None:
        """Simple rent-only payback. Ignores price growth and financing."""
        if self.net_operating_income_aed <= 0:
            return None
        return self.all_in_cost_aed / self.net_operating_income_aed


def build_pitch_scenario(
    purchase_price_aed: float,
    expected_annual_rent_aed: float,
    unit_sqft: float,
    service_charge_per_sqft_aed: float,
    vacancy_pct: float,
    management_pct: float,
    maintenance_aed: float,
    purchase_costs_pct: float,
) -> PitchScenario:
    """Build a scenario from broker-friendly inputs.

    Service charges and purchase costs are assumptions entered by the broker.
    They are not fields in the DLD/Ejari aggregate files, so the app labels
    them as assumptions wherever the result is shown.
    """
    if purchase_price_aed <= 0:
        raise ValueError("purchase_price_aed must be positive")
    if unit_sqft <= 0:
        raise ValueError("unit_sqft must be positive")
    for name, value in [
        ("vacancy_pct", vacancy_pct),
        ("management_pct", management_pct),
        ("purchase_costs_pct", purchase_costs_pct),
    ]:
        if not 0 <= value <= 100:
            raise ValueError(f"{name} must be between 0 and 100")

    return PitchScenario(
        purchase_price_aed=float(purchase_price_aed),
        expected_annual_rent_aed=float(expected_annual_rent_aed),
        service_charge_aed=float(unit_sqft * service_charge_per_sqft_aed),
        vacancy_pct=float(vacancy_pct),
        management_pct=float(management_pct),
        maintenance_aed=float(maintenance_aed),
        purchase_costs_aed=float(purchase_price_aed * purchase_costs_pct / 100.0),
    )


def estimated_offplan_ready_counts(
    total_sales: float, offplan_share_pct: float
) -> tuple[float, float]:
    """Split a sales count using the published off-plan share.

    The aggregate source publishes total sales and off-plan share, not the two
    counts directly, so the split is an estimate and is labelled as such.
    """
    if total_sales < 0:
        raise ValueError("total_sales cannot be negative")
    if not 0 <= offplan_share_pct <= 100:
        raise ValueError("offplan_share_pct must be between 0 and 100")
    offplan = total_sales * offplan_share_pct / 100.0
    return offplan, total_sales - offplan


def confidence_label(quality: str, sales_n: float, rents_n: float) -> str:
    """Plain-language confidence for one Community x Bedroom segment."""
    if quality == "ok" and sales_n >= 30 and rents_n >= 30:
        return "Headline benchmark"
    if quality in {"ok", "low"} and sales_n >= 10 and rents_n >= 10:
        return "Use with care"
    return "Thin sample"


def format_aed(value: float | None) -> str:
    if value is None or value != value:  # None or NaN
        return "—"
    return f"AED {value:,.0f}"


def format_pct(value: float | None, decimals: int = 2) -> str:
    if value is None or value != value:
        return "—"
    return f"{value:.{decimals}f}%"
