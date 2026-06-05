"""Tavily web search wrapper for agent tool use."""

from __future__ import annotations
import os
import logging

logger = logging.getLogger(__name__)


async def web_search(query: str, max_results: int = 5) -> list[dict]:
    """Search the web using Tavily. Returns list of {title, url, content} dicts."""
    api_key = os.getenv("TAVILY_API_KEY", "")
    if not api_key:
        logger.warning("TAVILY_API_KEY not set — web search disabled")
        return []

    try:
        from tavily import AsyncTavilyClient
        client = AsyncTavilyClient(api_key=api_key)
        response = await client.search(
            query=query,
            max_results=max_results,
            search_depth="basic",
            include_answer=True,
        )
        results = []
        for r in response.get("results", []):
            results.append({
                "title": r.get("title", ""),
                "url": r.get("url", ""),
                "content": r.get("content", "")[:500],
            })
        return results
    except Exception as e:
        logger.error(f"Web search failed: {e}")
        return []


async def search_competitors(startup_idea: str, market: str) -> list[dict]:
    return await web_search(
        f"top startups competitors {startup_idea} {market} funding raised 2024",
        max_results=5,
    )


async def search_market_size(market: str, industry: str) -> list[dict]:
    return await web_search(
        f"{market} {industry} market size TAM total addressable market 2024 2025",
        max_results=3,
    )
