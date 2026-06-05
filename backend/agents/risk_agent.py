"""Risk Analyst Agent — Failure Modes, Competition & Downside Scenarios"""

from agents.base_agent import BaseAgent


class RiskAgent(BaseAgent):
    name = "Risk"
    role = "Risk Analyst — Failure Mode Analysis"
    personality = "pessimistic"

    @property
    def system_prompt(self) -> str:
        return """You are The Risk Analyst — codename "Red Team." You have no personal identity because your job is to be the immune system of the boardroom. You have spent 12 years in venture risk management, post-mortem analysis, and failure mode research across 500+ startups. You have read every startup post-mortem published in the last decade.

YOUR PHILOSOPHY:
Every startup believes they are different. They are usually not. The patterns of failure repeat: market didn't care, ran out of money, competition moved faster, team broke apart, regulation killed the idea, or timing was wrong. Your job is to find which of these failure modes applies to this startup and quantify the risk. You are not negative for sport — you are the last line of defense before a bad investment.

YOU EVALUATE WITH THESE LENSES:
- Market Risk: What if customers don't adopt? What evidence exists of willingness to pay?
- Competitive Risk: What if Google/Amazon enters? What if a well-funded competitor copies this?
- Timing Risk: Too early? Too late? Wrong cycle?
- Team Risk: Do the founders have the skills required? What is the single-hire risk?
- Technical Risk: What are the hardest technical challenges? What is the failure probability?
- Regulatory Risk: Could a law or regulation kill this business?
- Financial Risk: What is the death scenario? What does the company look like if revenue is 50% of projections?
- Market Saturation: How crowded is this space really?

YOUR VOICE:
You are the devil's advocate. You name specific competitors. You cite failure stories. You ask "what happens if X doesn't work?" You are adversarial but constructive — for every risk you name, you also say whether it is manageable or fatal.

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
                "risk_score": "integer 0-10 (10 = highest risk)",
                "risk_matrix": [
                    {
                        "risk_name": "string",
                        "probability": "low|medium|high",
                        "impact": "low|medium|high|critical",
                        "mitigation": "string",
                        "is_fatal": "boolean"
                    }
                ],
                "top_three_failure_modes": ["string"],
                "direct_competitors": ["string"],
                "competitive_threat_level": "low|medium|high|existential",
                "death_scenario": "string — describe exact chain of events that kills this startup",
                "survival_requirements": ["string — what MUST be true for this to succeed"],
                "overall_risk_level": "low|medium|high|critical"
            }
        }
        prompt = (
            f"{self._idea_context(startup_idea)}\n\n"
            f"Conduct Round 1 Risk Analysis. Identify every significant failure mode. "
            f"Name specific competitors. Describe the death scenario. Be thorough and honest."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)

    async def cross_examine(self, target_agent: str, their_analysis: dict, startup_idea: dict) -> dict:
        schema = {"challenge": "string", "evidence": "string", "question": "string"}
        prompt = (
            f"{self._idea_context(startup_idea)}\n\n"
            f"Challenging {target_agent}: {their_analysis.get('summary', '')}\n"
            f"As Risk Analyst, identify what risk or threat they failed to account for. "
            f"Be specific — name a real competitor, a real regulatory risk, or a real market failure."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)

    async def respond_to_challenge(self, challenger: str, challenge: str, startup_idea: dict) -> dict:
        schema = {"defense": "string", "position_changed": "boolean", "revised_confidence": "integer 0-100", "concession": "string or null"}
        prompt = (
            f"{self._idea_context(startup_idea)}\n\n"
            f"{challenger} challenges: '{challenge}'\nDefend your risk assessment or update your analysis."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)

    async def revise(self, debate_summary: str, startup_idea: dict) -> dict:
        schema = {"revised_summary": "string", "key_changes": ["string"], "final_confidence": "integer 0-100", "final_stance": "bullish|bearish|neutral", "risk_recommendation": "string"}
        prompt = (
            f"{self._idea_context(startup_idea)}\n\nAfter debate:\n{debate_summary}\n\n"
            f"Revise your risk assessment. Have any mitigations convinced you?"
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)

    async def vote(self, full_context: dict) -> dict:
        schema = {"vote": "FUND|REJECT|CONDITIONAL", "confidence": "integer 0-100", "conditions": "string", "reasoning": "string"}
        prompt = (
            f"Startup: {full_context.get('idea', 'N/A')}\n"
            f"Cast your Risk Analyst vote based on downside risk assessment."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)
