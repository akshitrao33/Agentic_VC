"""Financial calculation utilities used by CFO and financial engine."""

from __future__ import annotations
import math
from typing import Optional


def calc_runway(total_cash: float, monthly_burn: float) -> float:
    if monthly_burn <= 0:
        return float("inf")
    return round(total_cash / monthly_burn, 1)


def calc_ltv(avg_revenue_per_user: float, gross_margin: float, churn_rate: float) -> float:
    if churn_rate <= 0:
        return avg_revenue_per_user * gross_margin * 120  # cap at 120 months
    return round((avg_revenue_per_user * gross_margin) / churn_rate, 2)


def calc_cac(marketing_spend: float, new_customers: int) -> float:
    if new_customers <= 0:
        return 0.0
    return round(marketing_spend / new_customers, 2)


def calc_ltv_cac_ratio(ltv: float, cac: float) -> float:
    if cac <= 0:
        return 0.0
    return round(ltv / cac, 2)


def calc_gross_margin(revenue: float, cogs: float) -> float:
    if revenue <= 0:
        return 0.0
    return round((revenue - cogs) / revenue * 100, 1)


def calc_break_even_customers(fixed_costs_monthly: float, gross_margin_per_customer: float) -> int:
    if gross_margin_per_customer <= 0:
        return 0
    return math.ceil(fixed_costs_monthly / gross_margin_per_customer)


def calc_payback_period(cac: float, monthly_gross_profit_per_customer: float) -> Optional[float]:
    if monthly_gross_profit_per_customer <= 0:
        return None
    return round(cac / monthly_gross_profit_per_customer, 1)


def compound_growth(initial: float, rate: float, periods: int) -> float:
    return round(initial * (1 + rate) ** periods, 2)


def npv(cash_flows: list[float], discount_rate: float) -> float:
    return round(sum(cf / (1 + discount_rate) ** t for t, cf in enumerate(cash_flows, 1)), 2)
