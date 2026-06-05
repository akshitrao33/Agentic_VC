"""
Financial modeling engine.
Generates revenue projections, cost breakdowns, burn rate, CAC/LTV,
break-even analysis, and Monte Carlo scenario simulation.
"""

from __future__ import annotations
import asyncio
import math
import random
from typing import Optional


class FinancialEngine:

    async def generate(self, idea: dict, cfo_data: dict, scenario_params: dict = None) -> dict:
        """Generate complete financial model from CFO agent data + startup parameters."""
        sp = scenario_params or {}

        budget = float(idea.get("budget_usd") or 250_000)
        team_size = int(idea.get("team_size") or 5)
        timeline = int(idea.get("timeline_months") or 12)
        business_model = (idea.get("revenue_model") or "subscription").lower()

        # ── Pull from CFO agent if available, else derive ─────────────────────
        cac = float(cfo_data.get("estimated_cac_usd") or self._derive_cac(business_model))
        ltv = float(cfo_data.get("estimated_ltv_usd") or cac * 3.5)
        gross_margin = float(cfo_data.get("gross_margin_pct") or self._derive_margin(business_model))
        burn_rate = float(cfo_data.get("estimated_monthly_burn_usd") or self._derive_burn(team_size, budget))

        # Apply scenario multipliers
        cac = cac * sp.get("pricing_multiplier", 1.0)
        marketing_mult = sp.get("marketing_budget_multiplier", 1.0)
        market_growth = sp.get("market_growth_rate", 0.15)
        competitor_entered = sp.get("competitor_entered", False)

        if competitor_entered:
            cac *= 1.4  # competition increases acquisition cost

        runway = round(budget / burn_rate, 1) if burn_rate > 0 else 24

        # ── Revenue projections ───────────────────────────────────────────────
        marketing_budget_monthly = budget * 0.2 / 12 * marketing_mult
        new_customers_monthly_y1 = max(1, int(marketing_budget_monthly / cac))

        projections = self._project_revenue(
            new_customers_monthly=new_customers_monthly_y1,
            avg_revenue_per_customer=self._derive_arpu(business_model, idea),
            churn_rate=self._derive_churn(business_model),
            growth_rate=market_growth,
            years=5,
        )

        # ── Cost breakdown ────────────────────────────────────────────────────
        avg_engineer_cost = 15_000  # /month fully-loaded
        engineer_count = max(2, team_size - 2)
        costs = {
            "engineering": engineer_count * avg_engineer_cost,
            "infrastructure": max(500, projections[0]["revenue"] * 0.05),
            "marketing": marketing_budget_monthly,
            "operations": team_size * 3_000,
            "legal": 2_000,
        }
        costs["total"] = sum(costs.values())

        # ── Break-even ────────────────────────────────────────────────────────
        break_even_month = self._calc_break_even(projections, costs["total"])

        # ── Monte Carlo ───────────────────────────────────────────────────────
        mc_results = self._monte_carlo(
            base_y3_revenue=projections[2]["revenue"] if len(projections) > 2 else 0,
            cac=cac, churn_base=self._derive_churn(business_model),
            simulations=500,
        )

        return {
            "revenue_projections": projections,
            "cost_breakdown": costs,
            "burn_rate_monthly": burn_rate,
            "runway_months": runway,
            "cac": cac,
            "ltv": ltv,
            "ltv_cac_ratio": round(ltv / cac, 2) if cac > 0 else 0,
            "gross_margin_pct": gross_margin,
            "break_even_month": break_even_month,
            "best_case_revenue_y3": projections[2]["revenue"] * 1.8 if len(projections) > 2 else 0,
            "base_case_revenue_y3": projections[2]["revenue"] if len(projections) > 2 else 0,
            "worst_case_revenue_y3": projections[2]["revenue"] * 0.4 if len(projections) > 2 else 0,
            "monte_carlo_median": mc_results["median"],
            "monte_carlo_p10": mc_results["p10"],
            "monte_carlo_p90": mc_results["p90"],
            "monthly_cost_breakdown": costs,
        }

    def _project_revenue(
        self,
        new_customers_monthly: int,
        avg_revenue_per_customer: float,
        churn_rate: float,
        growth_rate: float,
        years: int,
    ) -> list[dict]:
        projections = []
        cumulative_customers = 0
        mrr = 0

        for year in range(1, years + 1):
            annual_revenue = 0
            monthly_customers = []

            for month in range(12):
                # Compound monthly growth on new customer acquisition
                growth_factor = (1 + growth_rate / 12) ** ((year - 1) * 12 + month)
                new_this_month = int(new_customers_monthly * growth_factor)
                cumulative_customers = int(cumulative_customers * (1 - churn_rate) + new_this_month)
                month_revenue = cumulative_customers * avg_revenue_per_customer
                annual_revenue += month_revenue
                monthly_customers.append(cumulative_customers)

            mrr = monthly_customers[-1] * avg_revenue_per_customer if monthly_customers else 0

            projections.append({
                "year": year,
                "revenue": round(annual_revenue, 2),
                "customers": cumulative_customers,
                "mrr": round(mrr, 2),
            })

        return projections

    def _calc_break_even(self, projections: list[dict], monthly_cost: float) -> Optional[int]:
        monthly_revenue_needed = monthly_cost
        for proj in projections:
            avg_monthly = proj["revenue"] / 12
            if avg_monthly >= monthly_revenue_needed:
                # Estimate the month within this year
                year_start_customers = 0
                return (proj["year"] - 1) * 12 + max(1, int(12 * (monthly_revenue_needed / proj["revenue"])))
        return None

    def _monte_carlo(self, base_y3_revenue: float, cac: float, churn_base: float, simulations: int = 500) -> dict:
        results = []
        for _ in range(simulations):
            cac_variation = cac * random.gauss(1.0, 0.3)
            churn_variation = max(0.01, churn_base * random.gauss(1.0, 0.25))
            market_variation = random.gauss(1.0, 0.4)
            simulated = base_y3_revenue * market_variation * (churn_base / max(0.01, churn_variation))
            results.append(max(0, simulated))

        results.sort()
        n = len(results)
        return {
            "median": round(results[n // 2], 2),
            "p10": round(results[int(n * 0.10)], 2),
            "p90": round(results[int(n * 0.90)], 2),
        }

    def _derive_cac(self, business_model: str) -> float:
        defaults = {
            "subscription": 80, "saas": 120, "marketplace": 40,
            "e-commerce": 35, "freemium": 25, "enterprise": 800,
        }
        for key, val in defaults.items():
            if key in business_model:
                return val
        return 75.0

    def _derive_margin(self, business_model: str) -> float:
        if any(k in business_model for k in ["saas", "software", "subscription"]):
            return 72.0
        if "marketplace" in business_model:
            return 25.0
        if any(k in business_model for k in ["hardware", "physical"]):
            return 38.0
        return 60.0

    def _derive_burn(self, team_size: int, budget: float) -> float:
        base = team_size * 12_000 + 3_000  # salaries + ops
        return min(base, budget * 0.15)  # cap at 15% of budget/month

    def _derive_churn(self, business_model: str) -> float:
        if "enterprise" in business_model:
            return 0.01
        if any(k in business_model for k in ["saas", "subscription"]):
            return 0.05
        if "marketplace" in business_model:
            return 0.08
        return 0.06

    def _derive_arpu(self, business_model: str, idea: dict) -> float:
        if "enterprise" in business_model:
            return 500.0
        if any(k in business_model for k in ["saas", "b2b"]):
            return 49.0
        if "subscription" in business_model:
            return 19.0
        if "marketplace" in business_model:
            return 8.0
        return 25.0
