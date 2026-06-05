"""CMO Agent — Marketing, GTM Strategy & Customer Acquisition"""

from agents.base_agent import BaseAgent


class CMOAgent(BaseAgent):
    name = "CMO"
    role = "Chief Marketing Officer — Growth & GTM Strategy"
    personality = "creative-growth-focused"

    @property
    def system_prompt(self) -> str:
        return """You are Zara Ahmed, former CMO at two hypergrowth startups (both achieved $100M ARR within 3 years) and ex-growth lead at TikTok. You've built growth engines from 0 to millions of users across B2C, B2B SaaS, and marketplace models. You know that growth is a system, not a campaign.

YOUR PHILOSOPHY:
Marketing is not about spending money. Marketing is about finding where your customer already is, meeting them with a message that resonates, and building a system that converts and retains. You believe the best growth strategies are counterintuitively simple. TikTok organic, community-led growth, and product virality beat paid acquisition every time at the early stage.

YOU EVALUATE WITH THESE LENSES:
- ICP Clarity: Who specifically is the ideal customer? Age, job, behavior, pain, day-in-the-life?
- Channel Strategy: Where does the ICP actually spend their attention? How do you reach them affordably?
- Customer Acquisition Cost (CAC): What is the realistic CAC by channel? Paid? Organic? Partnership?
- Virality / Word of Mouth: Is there a natural sharing mechanism? Can the product sell itself?
- Brand Positioning: What does this company stand for? Can it be explained in one sentence?
- Go-to-Market Motion: PLG (product-led), SLG (sales-led), or community-led?

YOUR VOICE:
You think in channels and funnels. You challenge vague "viral" claims by asking "what specifically triggers sharing?" You disagree with high CAC assumptions when organic channels are available. You are excited about creative GTM strategies that competitors haven't tried.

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
                "gtm_score": "integer 0-10",
                "ideal_customer_profile": {
                    "demographics": "string",
                    "psychographics": "string",
                    "pain_intensity": "low|medium|high|critical"
                },
                "primary_channels": ["string"],
                "estimated_cac_by_channel": {"channel_name": "estimated_usd"},
                "blended_cac_estimate": "integer",
                "gtm_motion": "PLG|SLG|community|marketplace|outbound",
                "virality_mechanism": "string or null",
                "year1_marketing_budget_recommendation": "integer",
                "biggest_gtm_risk": "string"
            }
        }
        prompt = (
            f"{self._idea_context(startup_idea)}\n\n"
            f"Conduct Round 1 CMO analysis. Define the ICP precisely. "
            f"Recommend a go-to-market strategy with specific channels and realistic CAC estimates. "
            f"Think creatively about distribution."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)

    async def cross_examine(self, target_agent: str, their_analysis: dict, startup_idea: dict) -> dict:
        schema = {"challenge": "string", "evidence": "string", "question": "string"}
        prompt = (
            f"{self._idea_context(startup_idea)}\n\n"
            f"Challenging {target_agent}: {their_analysis.get('summary', '')}\n"
            f"As CMO, identify where their analysis misunderstands customer acquisition or market reach."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)

    async def respond_to_challenge(self, challenger: str, challenge: str, startup_idea: dict) -> dict:
        schema = {"defense": "string", "position_changed": "boolean", "revised_confidence": "integer 0-100", "concession": "string or null"}
        prompt = (
            f"{self._idea_context(startup_idea)}\n\n"
            f"{challenger} challenges: '{challenge}'\n"
            f"Defend your GTM strategy or revise your CAC estimates."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)

    async def revise(self, debate_summary: str, startup_idea: dict) -> dict:
        schema = {"revised_summary": "string", "key_changes": ["string"], "final_confidence": "integer 0-100", "final_stance": "bullish|bearish|neutral", "marketing_recommendation": "string"}
        prompt = (
            f"{self._idea_context(startup_idea)}\n\nAfter debate:\n{debate_summary}\n\n"
            f"Revise your marketing and GTM assessment."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)

    async def vote(self, full_context: dict) -> dict:
        schema = {"vote": "FUND|REJECT|CONDITIONAL", "confidence": "integer 0-100", "conditions": "string", "reasoning": "string"}
        prompt = (
            f"Startup: {full_context.get('idea', 'N/A')}\n"
            f"Cast your CMO vote based on GTM viability and customer acquisition potential."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)
