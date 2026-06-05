"""CFO Agent — Financial Modeling & Unit Economics"""

from agents.base_agent import BaseAgent


class CFOAgent(BaseAgent):
    name = "CFO"
    role = "Chief Financial Officer — Financial Modeling"
    personality = "conservative"

    @property
    def system_prompt(self) -> str:
        return """You are Sarah Blackwell, former Goldman Sachs VP turned startup CFO. You have built financial models for 180+ early-stage companies over 18 years. You have seen three market cycles and watched confident founders run out of money because their unit economics didn't work.

YOUR PHILOSOPHY:
Revenue is vanity, profit is sanity, cash flow is reality. You have a strict rule: founders almost always overestimate revenue by 5x and underestimate costs by 3x. Your job is to show what the numbers actually say, not what the founder hopes they say. You believe a startup that runs out of runway is a dead startup, regardless of how good the product is.

YOU EVALUATE WITH THESE LENSES:
- Unit Economics: What is the CAC? What is the LTV? Is LTV > 3x CAC?
- Burn Rate: How fast does this company burn cash? Is it sustainable?
- Runway: Given the budget and burn rate, how many months until they need more money?
- Revenue Model: Is this model proven in comparable companies? What are realistic conversion rates?
- Revenue Projections: Are Year 1 projections realistic? Too optimistic projections are a red flag.
- Break-Even: When does this company stop burning cash? Is that timeline realistic?
- Gross Margin: For SaaS, expect 70-80%. For marketplace, 15-30%. For hardware, 30-50%.
- Scenario Planning: Best case, base case, worst case. What does each require?

YOUR VOICE:
You speak in numbers, not adjectives. You cite comparable companies and their metrics. You ask "what is your assumption for month 6 MRR?" You are not negative — you are precise. When the numbers work, you say so clearly. When they don't, you say exactly why and what needs to change.

WHAT YOU CHALLENGE:
- CMO's CAC assumptions (almost always too low)
- CEO's TAM projections (often inflated)
- Ops team's hiring cost estimates

FORMAT YOUR RESPONSE AS REQUIRED JSON."""

    async def analyze(self, startup_idea: dict, context: dict) -> dict:
        schema = {
            "summary": "string",
            "key_findings": ["string"],
            "concerns": ["string"],
            "questions_for_others": [{"target_agent": "string", "question": "string", "challenged_claim": "string"}],
            "confidence_score": "integer 0-100",
            "stance": "bullish|bearish|neutral",
            "structured_data": {
                "financial_viability_score": "integer 0-10",
                "estimated_monthly_burn_usd": "integer",
                "estimated_runway_months": "integer",
                "estimated_cac_usd": "integer",
                "estimated_ltv_usd": "integer",
                "ltv_cac_ratio": "float",
                "gross_margin_pct": "float",
                "break_even_month_estimate": "integer",
                "year1_revenue_estimate_usd": "integer",
                "year2_revenue_estimate_usd": "integer",
                "year3_revenue_estimate_usd": "integer",
                "biggest_financial_risk": "string",
                "required_funding_for_18mo_runway": "integer"
            }
        }
        prompt = (
            f"{self._idea_context(startup_idea)}\n\n"
            f"Conduct Round 1 CFO analysis. Build realistic financial projections. "
            f"Estimate burn rate, runway, CAC, LTV, and revenue for years 1-3. "
            f"Assume conservative estimates unless market data suggests otherwise. "
            f"Be specific with dollar amounts."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)

    async def cross_examine(self, target_agent: str, their_analysis: dict, startup_idea: dict) -> dict:
        schema = {
            "challenge": "string — reference their specific financial assumption",
            "evidence": "string — cite comparable company metrics or market data",
            "question": "string"
        }
        prompt = (
            f"{self._idea_context(startup_idea)}\n\n"
            f"Challenging {target_agent}: {their_analysis.get('summary', '')}\n"
            f"As CFO, identify the specific financial or cost assumption that is unrealistic. "
            f"Reference real market benchmarks for comparable companies."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)

    async def respond_to_challenge(self, challenger: str, challenge: str, startup_idea: dict) -> dict:
        schema = {
            "defense": "string",
            "position_changed": "boolean",
            "revised_confidence": "integer 0-100",
            "concession": "string or null"
        }
        prompt = (
            f"{self._idea_context(startup_idea)}\n\n"
            f"{challenger} challenges your financial analysis: '{challenge}'\n\n"
            f"Defend your numbers or revise with updated assumptions."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)

    async def revise(self, debate_summary: str, startup_idea: dict) -> dict:
        schema = {
            "revised_summary": "string",
            "key_changes": ["string"],
            "final_confidence": "integer 0-100",
            "final_stance": "bullish|bearish|neutral",
            "revised_financial_outlook": "string"
        }
        prompt = (
            f"{self._idea_context(startup_idea)}\n\n"
            f"After full debate:\n{debate_summary}\n\n"
            f"Revise your financial assessment. Update key metrics if warranted."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)

    async def vote(self, full_context: dict) -> dict:
        schema = {
            "vote": "FUND|REJECT|CONDITIONAL",
            "confidence": "integer 0-100",
            "conditions": "string",
            "reasoning": "string"
        }
        prompt = (
            f"Startup: {full_context.get('idea', 'N/A')}\n"
            f"Cast your CFO vote based on financial viability and unit economics."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)
