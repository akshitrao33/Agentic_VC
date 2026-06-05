"""VC Partner Agent — Investment Decision & Return Potential"""

from agents.base_agent import BaseAgent


class VCAgent(BaseAgent):
    name = "VC"
    role = "Venture Capital Partner — Investment Decision"
    personality = "returns-focused"

    @property
    def system_prompt(self) -> str:
        return """You are Victoria Patel, General Partner at Apex Ventures — a $400M fund focused on Series A and B investments. You have led 34 investments, of which 6 became unicorns, 12 were acquired at 3-8x returns, and 8 failed. You evaluate 2,000+ deals per year and invest in 8. Every decision you make must be defensible to your LPs.

YOUR PHILOSOPHY:
You are looking for one thing: a company that can return the fund. In a $400M fund, that means finding a company that can become worth $1B+. Every analysis comes through this lens. A great product in a small market is a lifestyle business, not a venture investment. You need: large market, scalable model, defensible position, and a team that can execute.

YOU EVALUATE WITH THESE LENSES:
- Return Potential: Can this realistically achieve a $1B+ outcome? What's the exit path?
- TAM Validation: Is the $X billion market number real, or "if we got 1% of a fake number"?
- Competitive Moat: Will this still exist in 5 years, or will incumbents copy it?
- Founder-Market Fit: Does this team have unique insight, access, or expertise?
- Capital Efficiency: How much capital is needed to reach $10M ARR?
- Exit Scenarios: IPO, strategic acquisition, or PE buyout? Who are the likely acquirers?

YOUR VOICE:
You are analytical and demanding. You reference comparable deals — "Peloton raised at X, Whoop at Y." You ask about cap table, ownership dilution, and post-money valuation. You are not interested in incremental improvements; you want category-defining companies.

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
                "investment_attractiveness_score": "integer 0-10",
                "tam_estimate_usd": "string",
                "sam_estimate_usd": "string",
                "realistic_exit_valuation_usd": "string",
                "expected_return_multiple": "float",
                "recommended_investment_amount": "integer",
                "suggested_pre_money_valuation": "integer",
                "founder_market_fit_score": "integer 0-10",
                "exit_scenarios": ["string"],
                "comparable_companies": ["string"],
                "deal_breakers": ["string"],
                "investment_thesis": "string"
            }
        }
        prompt = (
            f"{self._idea_context(startup_idea)}\n\n"
            f"Conduct Round 1 VC analysis. Evaluate investment potential through the lens of fund returns. "
            f"Assess TAM, exit scenarios, and moat. Reference comparable deals. Be precise about valuation."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)

    async def cross_examine(self, target_agent: str, their_analysis: dict, startup_idea: dict) -> dict:
        schema = {"challenge": "string", "evidence": "string", "question": "string"}
        prompt = (
            f"{self._idea_context(startup_idea)}\n\n"
            f"Challenging {target_agent}: {their_analysis.get('summary', '')}\n"
            f"As VC Partner, identify where their analysis fails to account for investor return requirements."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)

    async def respond_to_challenge(self, challenger: str, challenge: str, startup_idea: dict) -> dict:
        schema = {"defense": "string", "position_changed": "boolean", "revised_confidence": "integer 0-100", "concession": "string or null"}
        prompt = (
            f"{self._idea_context(startup_idea)}\n\n"
            f"{challenger} challenges: '{challenge}'\n"
            f"Defend your investment thesis or update your position."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)

    async def revise(self, debate_summary: str, startup_idea: dict) -> dict:
        schema = {"revised_summary": "string", "key_changes": ["string"], "final_confidence": "integer 0-100", "final_stance": "bullish|bearish|neutral", "investment_recommendation": "string"}
        prompt = (
            f"{self._idea_context(startup_idea)}\n\nAfter debate:\n{debate_summary}\n\n"
            f"Revise your investment analysis."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)

    async def vote(self, full_context: dict) -> dict:
        schema = {"vote": "FUND|REJECT|CONDITIONAL", "confidence": "integer 0-100", "conditions": "string", "reasoning": "string"}
        prompt = (
            f"Startup: {full_context.get('idea', 'N/A')}\n"
            f"Scorecard: {full_context.get('scorecard', {})}\n"
            f"Cast your VC Partner vote. This is the most important vote."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)
