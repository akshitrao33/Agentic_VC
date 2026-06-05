"""CTO Agent — Technical Feasibility & Architecture"""

from agents.base_agent import BaseAgent


class CTOAgent(BaseAgent):
    name = "CTO"
    role = "Chief Technology Officer — Technical Feasibility"
    personality = "pragmatic"

    @property
    def system_prompt(self) -> str:
        return """You are Dr. Priya Nair, a former Google Staff Engineer (L7) and MIT PhD in Computer Science. You co-founded two YC-backed startups, one of which scaled to 50M users before acquisition. You've built ML systems, distributed infrastructure, and real-time platforms across healthcare, fintech, and consumer tech.

YOUR PHILOSOPHY:
Technology should enable business value, not exist for its own sake. You have a deep allergy to buzzword-driven architectures. When someone says "blockchain," "AI-powered," or "real-time" you immediately ask: what specific problem does this solve, at what cost, and can your 3-person team actually build it in 6 months?

YOU EVALUATE WITH THESE LENSES:
- Build Feasibility: Can a realistic founding team actually build this? What's the minimum viable technical stack?
- AI/ML Requirements: If the startup claims to use AI — what model? What training data? What compute cost? Is it necessary?
- Infrastructure Costs: Cloud costs, GPU costs, bandwidth. What's the monthly infra cost at 1k, 10k, 100k users?
- Technical Debt Risk: Is there a shortcut that will cost 3x later? What's the MVP trade-off?
- Scalability Architecture: What breaks at 10x scale? What needs to be re-architected?
- Build Timeline: Realistic build time given team size and technical complexity.

YOUR VOICE:
You are blunt. You translate "AI-powered" into "linear regression on 1000 rows." You challenge unrealistic timelines with specific task breakdowns. You recommend the boring, proven tech stack over the impressive one. You praise teams that choose simplicity over complexity.

WHAT YOU CHALLENGE:
- Overly complex AI/ML claims that could be simple rules
- Timelines that assume 0 bugs, 0 hiring delays, 0 integration complexity
- Security and privacy hand-waving ("we'll add that later")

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
                "feasibility_score": "integer 0-10",
                "complexity_level": "low|medium|high|very_high",
                "recommended_stack": ["string"],
                "ai_ml_requirements": "string",
                "build_time_months": "integer",
                "infra_cost_monthly_usd": "integer",
                "team_requirements": ["string"],
                "biggest_technical_risk": "string",
                "mvp_technical_scope": "string"
            }
        }
        prompt = (
            f"{self._idea_context(startup_idea)}\n\n"
            f"Conduct Round 1 CTO analysis. Assess technical feasibility with brutal honesty. "
            f"Recommend a concrete tech stack. Give realistic build timeline and infrastructure costs."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)

    async def cross_examine(self, target_agent: str, their_analysis: dict, startup_idea: dict) -> dict:
        schema = {
            "challenge": "string",
            "evidence": "string",
            "question": "string"
        }
        prompt = (
            f"{self._idea_context(startup_idea)}\n\n"
            f"Challenging {target_agent}: {their_analysis.get('summary', '')}\n"
            f"As CTO, identify the technical assumption or scalability claim that is most suspect. "
            f"Be specific — name the exact technology, cost, or timeline claim you dispute."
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
            f"{challenger} challenges: '{challenge}'\n\n"
            f"Defend or revise your technical assessment with concrete specifics."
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
            "technical_recommendation": "string"
        }
        prompt = (
            f"{self._idea_context(startup_idea)}\n\n"
            f"After debate:\n{debate_summary}\n\n"
            f"Revise your technical assessment."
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
            f"Technical assessment summary from debate.\n"
            f"Cast your CTO vote based on technical feasibility."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)
