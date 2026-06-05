"""
Market intelligence engine.
Uses Tavily web search to find real competitors, then generates SWOT + positioning.
Falls back to LLM-only analysis if Tavily key is not configured.
"""

from __future__ import annotations
import os
import json
import logging
from core.llm_config import get_llm
from langchain_core.messages import SystemMessage, HumanMessage

logger = logging.getLogger(__name__)


class MarketIntelligenceEngine:

    async def analyze(self, idea: dict) -> dict:
        search_results = await self._search_competitors(idea)
        return await self._generate_analysis(idea, search_results)

    async def _search_competitors(self, idea: dict) -> list[dict]:
        tavily_key = os.getenv("TAVILY_API_KEY", "")
        if not tavily_key:
            return []

        try:
            from tavily import AsyncTavilyClient
            client = AsyncTavilyClient(api_key=tavily_key)
            query = (
                f"top competitors alternatives to {idea.get('solution', '')} "
                f"startup {idea.get('market', '')} {idea.get('industry', '')}"
            )
            response = await client.search(query=query, max_results=5, search_depth="basic")
            return response.get("results", [])
        except Exception as e:
            logger.warning(f"Tavily search failed: {e}")
            return []

    async def _generate_analysis(self, idea: dict, search_results: list[dict]) -> dict:
        llm = get_llm(temperature=0.5)

        search_context = ""
        if search_results:
            search_context = "SEARCH RESULTS ON COMPETITORS:\n" + "\n".join([
                f"- {r.get('title', '')}: {r.get('content', '')[:200]}"
                for r in search_results
            ])

        schema = {
            "competitors": [
                {
                    "name": "string",
                    "description": "string",
                    "funding": "string or null",
                    "strengths": ["string"],
                    "weaknesses": ["string"]
                }
            ],
            "swot": {
                "strengths": ["string"],
                "weaknesses": ["string"],
                "opportunities": ["string"],
                "threats": ["string"]
            },
            "market_gap": "string — the specific underserved opportunity",
            "positioning_recommendation": "string — how to differentiate",
            "tam_estimate": "string — Total Addressable Market estimate with source/reasoning"
        }

        prompt = (
            f"STARTUP:\n"
            f"Solution: {idea.get('solution', '')}\n"
            f"Market: {idea.get('market', '')}\n"
            f"Customer: {idea.get('customer_segment', '')}\n\n"
            f"{search_context}\n\n"
            f"Generate a comprehensive competitor analysis and SWOT for this startup. "
            f"Identify 3-5 real competitors with specific funding data where known. "
            f"Be specific about the market gap this startup can exploit.\n"
            f"Respond ONLY with JSON:\n{json.dumps(schema, indent=2)}"
        )

        response = await llm.ainvoke([
            SystemMessage(content="You are a market research analyst. Output only valid JSON."),
            HumanMessage(content=prompt),
        ])

        text = response.content
        for fence in ["```json", "```"]:
            if fence in text:
                parts = text.split(fence)
                if len(parts) >= 3:
                    text = parts[1].strip()
                    break

        try:
            return json.loads(text)
        except Exception:
            import re
            match = re.search(r'\{.*\}', text, re.DOTALL)
            if match:
                try:
                    return json.loads(match.group())
                except Exception:
                    pass

        return {
            "competitors": [{"name": "Various incumbents", "description": "Existing market players", "strengths": ["Established brand"], "weaknesses": ["Slow to innovate"]}],
            "swot": {"strengths": ["Innovative approach"], "weaknesses": ["No brand recognition"], "opportunities": ["Growing market"], "threats": ["Established competitors"]},
            "market_gap": "Underserved segment identified based on user needs",
            "positioning_recommendation": "Focus on a specific niche and expand",
            "tam_estimate": "Market size to be validated through primary research",
        }
