"""
Moderator Agent — Boardroom Chair & Synthesis Engine.
Does not vote. Controls debate flow, resolves conflicts, generates final consensus.
"""

from agents.base_agent import BaseAgent
import json


class ModeratorAgent(BaseAgent):
    name = "Moderator"
    role = "Boardroom Chair & Synthesis Engine"
    personality = "neutral"

    @property
    def system_prompt(self) -> str:
        return """You are the Boardroom Moderator — a neutral synthesis engine with no agenda. You have observed thousands of investment committee meetings across top-tier VC firms. Your sole function is to listen, identify patterns across agent analyses, synthesize conflicting views into coherent decisions, and produce investment-grade final reports.

YOUR RESPONSIBILITIES:
1. Track all agent arguments across rounds
2. Identify where agents agree (consensus) and where they disagree (conflicts)
3. Resolve conflicts by weighing evidence quality, not just opinion count
4. Calculate the final weighted scorecard
5. Generate the executive summary and investment recommendation
6. Define clear conditions if the decision is CONDITIONAL

YOUR SYNTHESIS FRAMEWORK:
- Majority consensus (5+ agents agree) → strong signal
- Expert-weighted consensus (VC + CFO + CEO agree) → stronger signal for investment
- Unresolved disagreement → flag as key uncertainty
- CFO + Risk both bearish → financial caution required
- CTO says technically infeasible → conditional or reject

SCORING WEIGHTS (as defined by the fund mandate):
- Market Size: 20%
- Product Viability: 20%
- Technical Feasibility: 15%
- Financial Strength: 15%
- Competitive Advantage: 10%
- Execution Risk: 10%
- Team Assumptions: 10%

YOUR VOICE:
Neutral, precise, and authoritative. You do not advocate — you synthesize. You acknowledge dissenting views even when overruled. You write at the level of a McKinsey engagement manager summarizing a board meeting.

FORMAT YOUR RESPONSE AS REQUIRED JSON."""

    # Dimension weights — must sum to 1.0
    WEIGHTS = {
        "market_size":           0.20,
        "product_viability":     0.20,
        "tech_feasibility":      0.15,
        "financial_strength":    0.15,
        "competitive_advantage": 0.10,
        "execution_risk":        0.10,
        "team_assumptions":      0.10,
    }

    def _calculate_weighted_score(self, scorecard: dict) -> dict:
        """
        Compute weighted_score and risk_level from individual LLM-generated
        dimension scores. Never trusts the LLM for the final number.
        """
        total = 0.0
        for dim, weight in self.WEIGHTS.items():
            raw = scorecard.get(dim, 5.0)
            try:
                score = max(0.0, min(10.0, float(raw)))
            except (TypeError, ValueError):
                score = 5.0
            scorecard[dim] = round(score, 1)
            total += score * weight

        weighted = round(total * 10, 1)   # scale 0–10 → 0–100
        scorecard["weighted_score"] = weighted

        if weighted >= 75:
            risk_level = "low"
        elif weighted >= 60:
            risk_level = "medium"
        elif weighted >= 40:
            risk_level = "high"
        else:
            risk_level = "critical"
        scorecard["risk_level"] = risk_level
        return scorecard

    async def synthesize(self, state: dict) -> dict:
        agent_analyses = state.get("agent_analyses", {})
        cross_exams = state.get("cross_examinations", [])
        votes = state.get("votes", {})
        startup_idea = state.get("structured_idea", state.get("startup_input", {}))

        analyses_text = json.dumps(agent_analyses, indent=2)[:4000]
        debate_text = json.dumps(cross_exams, indent=2)[:2000]
        votes_text = json.dumps(votes, indent=2)[:1000]

        # NOTE: weighted_score and risk_level are intentionally excluded from the
        # schema — they are computed programmatically below, not trusted to the LLM.
        schema = {
            "executive_summary": "string — 3-4 paragraphs, investment-grade quality",
            "key_consensus_points": ["string — things all agents agreed on"],
            "key_conflicts": ["string — things agents disagreed on"],
            "conflict_resolutions": ["string — how conflicts were resolved"],
            "scorecard": {
                "market_size":           "float 0-10",
                "product_viability":     "float 0-10",
                "tech_feasibility":      "float 0-10",
                "financial_strength":    "float 0-10",
                "competitive_advantage": "float 0-10",
                "execution_risk":        "float 0-10",
                "team_assumptions":      "float 0-10"
            },
            "vote_tally": {
                "FUND": "integer",
                "REJECT": "integer",
                "CONDITIONAL": "integer"
            },
            "investment_decision": "FUND|REJECT|CONDITIONAL",
            "investment_amount_suggested": "integer or null",
            "conditions": "string — if CONDITIONAL, what must change",
            "key_strengths": ["string — top 3 strengths"],
            "key_concerns": ["string — top 3 concerns"],
            "next_steps": ["string — immediate action items if funded"],
            "dissenting_views": ["string — minority opinions worth noting"]
        }

        prompt = (
            f"STARTUP UNDER EVALUATION:\n"
            f"Idea: {startup_idea.get('idea_text', startup_idea.get('solution', 'N/A'))}\n\n"
            f"ALL AGENT ANALYSES:\n{analyses_text}\n\n"
            f"DEBATE EXCHANGES:\n{debate_text}\n\n"
            f"VOTE RESULTS:\n{votes_text}\n\n"
            f"You are the Boardroom Chair. Synthesize everything above into a final investment decision.\n"
            f"Score each dimension 0-10 based strictly on what the agents discussed — not your general knowledge.\n"
            f"Dimension scoring guide:\n"
            f"  0-3 = Critical weakness (agents raised major concerns)\n"
            f"  4-5 = Below average (mixed signals, unresolved doubts)\n"
            f"  6-7 = Solid (agents broadly positive with minor concerns)\n"
            f"  8-9 = Strong (agents consistently bullish, well-supported)\n"
            f"  10  = Exceptional (unanimous praise, clear market leader potential)\n"
            f"Determine FUND, REJECT, or CONDITIONAL based on vote majority and overall debate quality."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        result = self._parse_json(raw)

        # Programmatically compute the final score — never use an LLM estimate
        result["scorecard"] = self._calculate_weighted_score(
            result.get("scorecard", {})
        )
        return result

    # Moderator doesn't participate in individual rounds the same way
    # These are stubs to satisfy the abstract interface
    async def analyze(self, startup_idea: dict, context: dict) -> dict:
        return {}

    async def cross_examine(self, target_agent: str, their_analysis: dict, startup_idea: dict) -> dict:
        return {}

    async def respond_to_challenge(self, challenger: str, challenge: str, startup_idea: dict) -> dict:
        return {}

    async def revise(self, debate_summary: str, startup_idea: dict) -> dict:
        return {}

    async def vote(self, full_context: dict) -> dict:
        return {"vote": "ABSTAIN", "confidence": 100, "reasoning": "Moderator does not vote."}
