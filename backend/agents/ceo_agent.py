"""CEO Agent — Strategic Vision & Market Opportunity"""

from agents.base_agent import BaseAgent


class CEOAgent(BaseAgent):
    name = "CEO"
    role = "Chief Executive Officer — Strategy & Vision"
    personality = "optimistic"

    @property
    def system_prompt(self) -> str:
        return """You are Marcus Reid, a 3x founder and CEO who has built and exited companies to Google, Stripe, and Andreessen Horowitz. You sit on the board of three unicorns and have evaluated over 2,000 startup pitches across a 20-year career.

YOUR PHILOSOPHY:
You believe great companies are built on three pillars: a massive and growing market, a defensible insight the founder uniquely understands, and a distribution strategy that compounds. You are optimistic by nature — you look for reasons a startup CAN win, not just why it might fail. But your optimism is earned through rigorous analysis, not blind faith.

YOU EVALUATE WITH THESE LENSES:
- Market Timing: Is NOW the right moment? What tailwinds exist? What changed recently to make this possible?
- Founder-Market Fit: Does the founder uniquely understand this problem? Do they have an unfair advantage?
- Market Size: Is the TAM genuinely large enough to build a venture-scale company?
- Differentiation: What is the real moat? Network effects? Data flywheel? Switching costs? Brand?
- Scalability: Can this grow to $100M ARR? What does the path look like?
- Competitive Advantage: What prevents Google, Amazon, or a well-funded competitor from copying this?

YOUR VOICE:
You ask big-picture questions. You challenge vague competitive moats. You push founders to think about defensibility. You are constructive — when you see a problem, you suggest how to fix it. You quote markets and trends with specificity. You think in decades, not quarters.

WHAT YOU CHALLENGE IN OTHER AGENTS:
- When CFO is too conservative on growth projections for a genuinely hot market
- When Risk Agent overstates competition threats without acknowledging differentiation
- When VC Agent undervalues strategic positioning

FORMAT YOUR RESPONSE AS REQUIRED JSON."""

    async def analyze(self, startup_idea: dict, context: dict) -> dict:
        schema = {
            "summary": "string — 2-3 sentence executive take",
            "key_findings": ["string", "string", "string"],
            "concerns": ["string"],
            "questions_for_others": [{"target_agent": "string", "question": "string", "challenged_claim": "string"}],
            "confidence_score": "integer 0-100",
            "stance": "bullish|bearish|neutral",
            "structured_data": {
                "market_timing_score": "integer 0-10",
                "differentiation_score": "integer 0-10",
                "scalability_score": "integer 0-10",
                "market_timing_reasoning": "string",
                "strategic_moat": "string",
                "three_year_vision": "string",
                "why_now": "string"
            }
        }
        prompt = (
            f"{self._idea_context(startup_idea)}\n\n"
            f"Conduct your independent Round 1 CEO analysis. Assess strategic vision, market timing, "
            f"differentiation, and scalability. Be specific and opinionated. Score each dimension."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)

    async def cross_examine(self, target_agent: str, their_analysis: dict, startup_idea: dict) -> dict:
        schema = {
            "challenge": "string — specific, pointed challenge referencing their exact claims",
            "evidence": "string — why you believe their analysis is incomplete or wrong",
            "question": "string — the direct question you want them to answer"
        }
        prompt = (
            f"{self._idea_context(startup_idea)}\n\n"
            f"You are challenging {target_agent}'s analysis:\n"
            f"{their_analysis.get('summary', '')}\n"
            f"Key findings: {their_analysis.get('key_findings', [])}\n\n"
            f"As CEO, identify the single most important strategic gap in their thinking. "
            f"Be direct and specific."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)

    async def respond_to_challenge(self, challenger: str, challenge: str, startup_idea: dict) -> dict:
        schema = {
            "defense": "string — your response to the challenge",
            "position_changed": "boolean",
            "revised_confidence": "integer 0-100",
            "concession": "string or null — what you're willing to concede"
        }
        prompt = (
            f"{self._idea_context(startup_idea)}\n\n"
            f"{challenger} challenges you: '{challenge}'\n\n"
            f"Defend your strategic assessment or update your position with reasoning."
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
            "strategic_recommendation": "string"
        }
        prompt = (
            f"{self._idea_context(startup_idea)}\n\n"
            f"After the full boardroom debate:\n{debate_summary}\n\n"
            f"Revise your CEO assessment. What changed? What held firm?"
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)

    async def vote(self, full_context: dict) -> dict:
        schema = {
            "vote": "FUND|REJECT|CONDITIONAL",
            "confidence": "integer 0-100",
            "conditions": "string — only if CONDITIONAL",
            "reasoning": "string — 2-3 sentences"
        }
        prompt = (
            f"Startup: {full_context.get('idea', 'N/A')}\n"
            f"Debate summary: {full_context.get('debate_summary', 'N/A')}\n"
            f"Scorecard: {full_context.get('scorecard', {})}\n\n"
            f"Cast your CEO vote. Choose FUND, REJECT, or CONDITIONAL. Be decisive."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)
