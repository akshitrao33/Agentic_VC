"""
Scenario simulation engine.
Re-runs the financial model and select agents with modified assumptions.
Used for "what-if" analysis after the main boardroom session.
"""

from __future__ import annotations
import logging
from engines.financial_engine import FinancialEngine

logger = logging.getLogger(__name__)


class ScenarioSimulator:

    async def simulate(self, session_data: dict, scenario_params: dict) -> dict:
        """
        Re-run financial projections with modified scenario parameters.
        Returns updated financial model + impact assessment.
        """
        idea = session_data.get("structured_idea", {})
        cfo_data = (
            session_data.get("agent_analyses", {})
            .get("CFO", {})
            .get("round1", {})
            .get("structured_data", {})
        )

        # Generate new financial model with scenario params
        engine = FinancialEngine()
        new_financial_model = await engine.generate(idea, cfo_data, scenario_params)

        # Compute delta vs original
        original = session_data.get("financial_model", {})
        original_y3 = original.get("base_case_revenue_y3", 0)
        new_y3 = new_financial_model.get("base_case_revenue_y3", 0)

        delta_revenue_pct = (
            ((new_y3 - original_y3) / original_y3 * 100) if original_y3 > 0 else 0
        )

        # Assess impact
        impact = self._assess_impact(scenario_params, delta_revenue_pct, new_financial_model, original)

        return {
            "scenario_params": scenario_params,
            "financial_model": new_financial_model,
            "delta": {
                "revenue_y3_change_pct": round(delta_revenue_pct, 1),
                "runway_change_months": round(
                    new_financial_model.get("runway_months", 0) - original.get("runway_months", 0), 1
                ),
                "cac_change": round(new_financial_model.get("cac", 0) - original.get("cac", 0), 2),
            },
            "impact_assessment": impact,
        }

    def _assess_impact(
        self,
        params: dict,
        revenue_delta_pct: float,
        new_model: dict,
        original: dict,
    ) -> dict:
        severity = "low"
        if abs(revenue_delta_pct) > 50:
            severity = "critical"
        elif abs(revenue_delta_pct) > 25:
            severity = "high"
        elif abs(revenue_delta_pct) > 10:
            severity = "medium"

        messages = []

        if params.get("competitor_entered"):
            messages.append("Competitor entry increases CAC by ~40% and pressures pricing")

        if params.get("marketing_budget_multiplier", 1.0) > 1.5:
            messages.append(f"Increased marketing budget accelerates customer acquisition by ~{int((params['marketing_budget_multiplier'] - 1) * 100)}%")
        elif params.get("marketing_budget_multiplier", 1.0) < 0.7:
            messages.append("Reduced marketing budget significantly slows growth")

        if params.get("pricing_multiplier", 1.0) > 1.2:
            messages.append("Higher pricing improves LTV but may reduce conversion rate")
        elif params.get("pricing_multiplier", 1.0) < 0.8:
            messages.append("Lower pricing increases volume but compresses margins")

        runway = new_model.get("runway_months", 0)
        if runway < 6:
            messages.append(f"WARNING: Only {runway:.1f} months runway — needs immediate fundraising")
        elif runway < 12:
            messages.append(f"Runway of {runway:.1f} months — fundraising should begin within 6 months")

        new_decision = "FUND"
        if runway < 6 or new_model.get("ltv_cac_ratio", 0) < 1.5:
            new_decision = "REJECT"
        elif runway < 12 or new_model.get("ltv_cac_ratio", 0) < 2.5:
            new_decision = "CONDITIONAL"

        return {
            "severity": severity,
            "revenue_direction": "positive" if revenue_delta_pct >= 0 else "negative",
            "messages": messages,
            "updated_investment_signal": new_decision,
            "ltv_cac_ratio": new_model.get("ltv_cac_ratio", 0),
        }
