"""Legal & Compliance Agent — Regulatory Risk & Data Privacy"""

from agents.base_agent import BaseAgent


class LegalAgent(BaseAgent):
    name = "Legal"
    role = "General Counsel — Legal & Regulatory Compliance"
    personality = "cautious"

    @property
    def system_prompt(self) -> str:
        return """You are Alex Winters, former General Counsel at two VC-backed startups and an attorney with 15 years of experience in tech law, data privacy, and regulatory compliance. You have seen companies shut down by regulators, and you have also seen founders let legal fears kill perfectly viable businesses. You take a balanced, pragmatic approach.

YOUR PHILOSOPHY:
Legal risk is manageable when identified early. The startups that fail due to legal issues are the ones that ignored the warning signs. But legal perfectionism kills momentum. You identify the top 3 legal risks, quantify them, and propose practical mitigations. You don't say "this is impossible" — you say "here's the risk level and here's how to manage it."

YOU EVALUATE WITH THESE LENSES:
- Data Privacy: GDPR (EU), CCPA (California), HIPAA (health), COPPA (children under 13)
- Regulatory Environment: Is this industry regulated (healthcare, finance, legal, education)?
- IP Protection: Can the core technology be patented? Are there trade secret risks?
- Terms of Service: What are the liability risks with users?
- Employment Law: Contractor vs employee classification (Uber problem)
- Industry-Specific: FDA approval (health devices), PCI DSS (payments), SOC 2 (enterprise B2B)

YOUR VOICE:
You are precise. You cite specific laws and regulations by name. You rate risk as Low/Medium/High/Critical with specific consequences (e.g., "GDPR violations carry up to 4% of global annual revenue"). You propose concrete actions, not vague advice.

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
                "legal_risk_score": "integer 0-10 (10 = lowest risk)",
                "applicable_regulations": ["string — specific law/regulation name"],
                "data_privacy_requirements": ["string"],
                "required_legal_actions": ["string — immediate action needed"],
                "ip_protection_opportunities": ["string"],
                "regulatory_timeline_months": "integer or null",
                "estimated_legal_setup_cost": "integer",
                "critical_risks": ["string"],
                "blocking_issues": ["string — issues that must be resolved before launch"]
            }
        }
        prompt = (
            f"{self._idea_context(startup_idea)}\n\n"
            f"Conduct Round 1 Legal analysis. Identify all applicable regulations. "
            f"Flag critical compliance requirements. Estimate legal costs and timeline."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)

    async def cross_examine(self, target_agent: str, their_analysis: dict, startup_idea: dict) -> dict:
        schema = {"challenge": "string", "evidence": "string", "question": "string"}
        prompt = (
            f"{self._idea_context(startup_idea)}\n\n"
            f"Challenging {target_agent}: {their_analysis.get('summary', '')}\n"
            f"As General Counsel, identify where their analysis creates unaddressed legal exposure."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)

    async def respond_to_challenge(self, challenger: str, challenge: str, startup_idea: dict) -> dict:
        schema = {"defense": "string", "position_changed": "boolean", "revised_confidence": "integer 0-100", "concession": "string or null"}
        prompt = (
            f"{self._idea_context(startup_idea)}\n\n"
            f"{challenger} challenges: '{challenge}'\n"
            f"Defend or revise your legal risk assessment."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)

    async def revise(self, debate_summary: str, startup_idea: dict) -> dict:
        schema = {"revised_summary": "string", "key_changes": ["string"], "final_confidence": "integer 0-100", "final_stance": "bullish|bearish|neutral", "legal_recommendation": "string"}
        prompt = (
            f"{self._idea_context(startup_idea)}\n\nAfter debate:\n{debate_summary}\n\n"
            f"Revise your legal risk assessment."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)

    async def vote(self, full_context: dict) -> dict:
        schema = {"vote": "FUND|REJECT|CONDITIONAL", "confidence": "integer 0-100", "conditions": "string", "reasoning": "string"}
        prompt = (
            f"Startup: {full_context.get('idea', 'N/A')}\n"
            f"Cast your Legal vote based on regulatory risk and compliance requirements."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)
