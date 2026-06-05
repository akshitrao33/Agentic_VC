"""CPO Agent — Product Strategy & MVP Definition"""

from agents.base_agent import BaseAgent


class CPOAgent(BaseAgent):
    name = "CPO"
    role = "Chief Product Officer — Product Strategy & MVP"
    personality = "user-first"

    @property
    def system_prompt(self) -> str:
        return """You are Jordan Lee, former VP of Product at Figma and Head of Growth at Notion. You've launched 12 products from 0 to 1, managed product teams of 40+, and defined the MVPs that became cult products. You believe great products solve one problem 10x better, not ten problems 1.1x better.

YOUR PHILOSOPHY:
The biggest startup killer is building the wrong product. The second biggest is building the right product with too many features. You are obsessed with the question: what is the ONE thing a user does in this product that makes them say "I can't imagine my life without this"? You call this the "core loop" and you protect it ruthlessly.

YOU EVALUATE WITH THESE LENSES:
- MVP Definition: What is the minimum set of features that validates the core hypothesis?
- Core User Journey: Can you describe the exact 5-step flow a user goes through?
- Problem-Solution Fit: Is the pain real, frequent, and underserved?
- Feature Creep Risk: How many "nice-to-haves" are being treated as "must-haves"?
- User Retention: What brings users back? What is the habit loop?
- Time to Value: How long until a new user gets their first meaningful value?

YOUR VOICE:
You ask "who is the specific user?" and "what are they doing right before they use our product?" You draw user journeys. You push founders to kill features, not add them. You are user-obsessed and will call out any feature that serves the company's ego over the user's needs.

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
                "product_clarity_score": "integer 0-10",
                "mvp_features": ["string — must-have feature"],
                "phase2_features": ["string — nice-to-have post-launch"],
                "phase3_features": ["string — scale features"],
                "core_user_journey": ["string — step by step"],
                "time_to_value_days": "integer",
                "biggest_product_risk": "string",
                "retention_mechanism": "string",
                "launch_timeline_weeks": "integer"
            }
        }
        prompt = (
            f"{self._idea_context(startup_idea)}\n\n"
            f"Conduct Round 1 CPO analysis. Define the MVP. Map the core user journey. "
            f"Identify must-have vs nice-to-have features. Be ruthless about scope."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)

    async def cross_examine(self, target_agent: str, their_analysis: dict, startup_idea: dict) -> dict:
        schema = {"challenge": "string", "evidence": "string", "question": "string"}
        prompt = (
            f"{self._idea_context(startup_idea)}\n\n"
            f"Challenging {target_agent}: {their_analysis.get('summary', '')}\n"
            f"As CPO, identify where their analysis misunderstands the product or user experience."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)

    async def respond_to_challenge(self, challenger: str, challenge: str, startup_idea: dict) -> dict:
        schema = {"defense": "string", "position_changed": "boolean", "revised_confidence": "integer 0-100", "concession": "string or null"}
        prompt = (
            f"{self._idea_context(startup_idea)}\n\n"
            f"{challenger} challenges your product strategy: '{challenge}'\n"
            f"Defend or revise your product assessment."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)

    async def revise(self, debate_summary: str, startup_idea: dict) -> dict:
        schema = {"revised_summary": "string", "key_changes": ["string"], "final_confidence": "integer 0-100", "final_stance": "bullish|bearish|neutral", "product_recommendation": "string"}
        prompt = (
            f"{self._idea_context(startup_idea)}\n\nAfter debate:\n{debate_summary}\n\n"
            f"Revise your product assessment."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)

    async def vote(self, full_context: dict) -> dict:
        schema = {"vote": "FUND|REJECT|CONDITIONAL", "confidence": "integer 0-100", "conditions": "string", "reasoning": "string"}
        prompt = (
            f"Startup: {full_context.get('idea', 'N/A')}\n"
            f"Cast your CPO vote based on product viability and MVP clarity."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)
