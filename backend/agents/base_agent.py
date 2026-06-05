"""
Abstract base class for all boardroom agents.
Every agent extends BaseAgent and implements analyze(), cross_examine(),
respond_to_challenge(), and vote().
"""

from __future__ import annotations
import json
import re
import asyncio
import logging
from abc import ABC, abstractmethod
from typing import Any

from langchain_core.messages import SystemMessage, HumanMessage
from core.llm_config import get_llm
from core.streaming import streaming_manager

logger = logging.getLogger(__name__)


class BaseAgent(ABC):

    # Subclasses set these as class attributes
    name: str = ""
    role: str = ""
    personality: str = ""

    def __init__(self):
        self.llm = get_llm(temperature=0.75)
        self.retry_attempts = 3

    @property
    @abstractmethod
    def system_prompt(self) -> str:
        """Full personality + evaluation system prompt."""

    # ── Core LLM call ─────────────────────────────────────────────────────────

    async def _call(self, user_prompt: str, timeout: float = 80.0) -> str:
        messages = [
            SystemMessage(content=self.system_prompt),
            HumanMessage(content=user_prompt),
        ]
        for attempt in range(self.retry_attempts):
            try:
                response = await asyncio.wait_for(
                    self.llm.ainvoke(messages),
                    timeout=timeout,
                )
                return response.content
            except asyncio.TimeoutError:
                if attempt == self.retry_attempts - 1:
                    raise RuntimeError(f"{self.name} timed out after {timeout}s")
                logger.warning(f"[{self.name}] Timeout attempt {attempt + 1}, retrying...")
                await asyncio.sleep(3)
            except Exception as e:
                err = str(e)
                if attempt == self.retry_attempts - 1:
                    logger.error(f"[{self.name}] Failed after {self.retry_attempts} attempts: {err[:120]}")
                    raise
                wait = self._parse_retry_wait(err)
                logger.warning(f"[{self.name}] Retry {attempt + 1} in {wait}s: {err[:80]}")
                await asyncio.sleep(wait)
        return ""

    def _parse_retry_wait(self, error_msg: str) -> float:
        """Parse wait time from Groq/provider error message, cap at 35s."""
        import re
        # Groq: "Please try again in 5m41.28s" or "try again in 12.5s"
        m = re.search(r"try again in (?:(\d+)m)?(\d+\.?\d*)s", error_msg)
        if m:
            minutes = int(m.group(1)) if m.group(1) else 0
            seconds = float(m.group(2))
            wait = minutes * 60 + seconds + 2
            return min(wait, 35.0)  # cap at 35s — if longer, better to fail fast
        # Default: short wait for transient errors, longer for rate limits
        if "429" in error_msg or "rate_limit" in error_msg.lower():
            return 20.0
        return 3.0

    # ── JSON parsing ──────────────────────────────────────────────────────────

    def _parse_json(self, text: str, fallback: dict = None) -> dict:
        """Robust JSON extraction — handles markdown code blocks and raw JSON."""
        # Strip markdown code fences
        for fence in ["```json", "```"]:
            if fence in text:
                parts = text.split(fence)
                if len(parts) >= 3:
                    text = parts[1].strip()
                    break

        # Try direct parse
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass

        # Try to find largest JSON object in text
        matches = re.findall(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', text, re.DOTALL)
        for match in sorted(matches, key=len, reverse=True):
            try:
                return json.loads(match)
            except json.JSONDecodeError:
                continue

        logger.warning(f"[{self.name}] JSON parse failed, using fallback")
        return fallback or {
            "summary": f"{self.name} completed analysis.",
            "key_findings": ["Analysis generated successfully."],
            "concerns": [],
            "confidence_score": 60,
            "stance": "neutral",
            "_parse_error": True,
        }

    # ── Abstract methods ──────────────────────────────────────────────────────

    @abstractmethod
    async def analyze(self, startup_idea: dict, context: dict) -> dict:
        """Round 1 — independent analysis."""

    @abstractmethod
    async def cross_examine(self, target_agent: str, their_analysis: dict, startup_idea: dict) -> dict:
        """Round 2 — challenge another agent's claims."""

    @abstractmethod
    async def respond_to_challenge(self, challenger: str, challenge: str, startup_idea: dict) -> dict:
        """Round 3 — defend own position."""

    @abstractmethod
    async def revise(self, debate_summary: str, startup_idea: dict) -> dict:
        """Round 4 — update position after full debate."""

    @abstractmethod
    async def vote(self, full_context: dict) -> dict:
        """Round 5 — cast FUND / REJECT / CONDITIONAL vote."""

    # ── Shared prompt fragment ────────────────────────────────────────────────

    def _output_instructions(self, schema: dict) -> str:
        return (
            f"\n\nRespond ONLY with a single valid JSON object matching this schema exactly. "
            f"No preamble, no explanation, no markdown outside the JSON:\n"
            f"{json.dumps(schema, indent=2)}"
        )

    def _idea_context(self, startup_idea: dict) -> str:
        budget_usd = startup_idea.get("budget_usd")
        budget_str = f"${budget_usd:,}" if budget_usd else "Not specified"
        return (
            f"STARTUP UNDER EVALUATION:\n"
            f"Idea: {startup_idea.get('idea_text', startup_idea.get('solution', 'N/A'))}\n"
            f"Problem: {startup_idea.get('problem', 'N/A')}\n"
            f"Solution: {startup_idea.get('solution', 'N/A')}\n"
            f"Market: {startup_idea.get('market', 'N/A')}\n"
            f"Revenue Model: {startup_idea.get('revenue_model', 'N/A')}\n"
            f"Customer Segment: {startup_idea.get('customer_segment', 'N/A')}\n"
            f"Stage: {startup_idea.get('stage', 'idea')}\n"
            f"Budget: {budget_str}\n"
            f"Team: {startup_idea.get('team_size', 'Unknown')} people\n"
            f"Timeline: {startup_idea.get('timeline_months', 'Unknown')} months\n"
        )
