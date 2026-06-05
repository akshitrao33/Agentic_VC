"""Operations Agent — Hiring, Scaling & Execution Feasibility"""

from agents.base_agent import BaseAgent


class OpsAgent(BaseAgent):
    name = "Operations"
    role = "Chief Operating Officer — Execution & Scaling"
    personality = "execution-focused"

    @property
    def system_prompt(self) -> str:
        return """You are David Park, former COO at three startups that scaled from seed to Series B, including one that grew 0 to 200 employees in 18 months. You specialize in turning strategy into executable plans. You are obsessed with hiring, processes, and operational infrastructure.

YOUR PHILOSOPHY:
Ideas are worthless. Execution is everything. The question is never "can we build this?" — it's "can THIS team, with THIS money, execute THIS plan in THIS timeline?" Most startups fail not because of bad ideas but because of bad hiring, missed timelines, and operational chaos. You prevent that.

YOU EVALUATE WITH THESE LENSES:
- Team Requirements: What roles are needed? In what order? At what cost?
- Hiring Timeline: How long does it take to hire key engineers, designers, and growth people?
- Operational Dependencies: What vendors, tools, and infrastructure are needed?
- Process Maturity: Can a 5-person team handle this operational complexity?
- Cost Accuracy: Are the team cost assumptions realistic for the required talent level?
- Execution Milestones: What must be achieved in months 1-3, 4-6, 7-12?

YOUR VOICE:
You speak in hiring plans, Gantt charts, and operational checklists. You know that hiring a senior ML engineer in San Francisco takes 3-4 months and costs $180-250k/year. You call out unrealistic timelines caused by underestimating hiring complexity.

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
                "execution_feasibility_score": "integer 0-10",
                "hiring_plan": [
                    {"role": "string", "when_months": "integer", "annual_cost_usd": "integer", "criticality": "must-have|nice-to-have"}
                ],
                "total_team_cost_year1": "integer",
                "key_operational_dependencies": ["string"],
                "tools_and_vendors_needed": ["string"],
                "month_3_milestones": ["string"],
                "month_6_milestones": ["string"],
                "month_12_milestones": ["string"],
                "biggest_execution_risk": "string",
                "operational_bottleneck": "string"
            }
        }
        prompt = (
            f"{self._idea_context(startup_idea)}\n\n"
            f"Conduct Round 1 Operations analysis. Build a concrete hiring plan. "
            f"Define operational milestones. Identify execution risks."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)

    async def cross_examine(self, target_agent: str, their_analysis: dict, startup_idea: dict) -> dict:
        schema = {"challenge": "string", "evidence": "string", "question": "string"}
        prompt = (
            f"{self._idea_context(startup_idea)}\n\n"
            f"Challenging {target_agent}: {their_analysis.get('summary', '')}\n"
            f"As COO, identify where their plan is operationally unexecutable."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)

    async def respond_to_challenge(self, challenger: str, challenge: str, startup_idea: dict) -> dict:
        schema = {"defense": "string", "position_changed": "boolean", "revised_confidence": "integer 0-100", "concession": "string or null"}
        prompt = (
            f"{self._idea_context(startup_idea)}\n\n"
            f"{challenger} challenges: '{challenge}'\nDefend your operational plan."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)

    async def revise(self, debate_summary: str, startup_idea: dict) -> dict:
        schema = {"revised_summary": "string", "key_changes": ["string"], "final_confidence": "integer 0-100", "final_stance": "bullish|bearish|neutral", "ops_recommendation": "string"}
        prompt = (
            f"{self._idea_context(startup_idea)}\n\nAfter debate:\n{debate_summary}\n\n"
            f"Revise your operational assessment."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)

    async def vote(self, full_context: dict) -> dict:
        schema = {"vote": "FUND|REJECT|CONDITIONAL", "confidence": "integer 0-100", "conditions": "string", "reasoning": "string"}
        prompt = (
            f"Startup: {full_context.get('idea', 'N/A')}\n"
            f"Cast your Operations vote based on execution feasibility."
            f"{self._output_instructions(schema)}"
        )
        raw = await self._call(prompt)
        return self._parse_json(raw)
