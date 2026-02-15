"""Tavily search tool for market research and web search."""

from typing import Literal, Optional
import json
from tavily import AsyncTavilyClient


async def tavily_search(
    query: str,
    search_depth: Literal["basic", "advanced"] = "basic",
    topic: Literal["general", "news"] = "general",
    time_range: Optional[Literal["day", "week", "month", "year"]] = None,
    api_key: Optional[str] = None,
) -> str:
    """
    Search the web using Tavily's AI-powered search engine.

    This tool uses Tavily to find high-quality, research-optimized web content.
    Unlike standard search engines, Tavily filters out ads and low-quality content,
    focusing on authoritative sources.

    Args:
        query: Search query (e.g., "restaurant market size Miami 2025")
        search_depth: "basic" (3-5 results) or "advanced" (10-15 results). Use "advanced" for research.
        topic: "general" (all sources) or "news" (recent articles). Use "general" for market data.
        time_range: Filter by date - "day", "week", "month", or "year". None = no time filter.
        api_key: Tavily API key (injected automatically)

    Returns:
        JSON string with search results containing title, url, content, and score fields.
        Higher score (0.0-1.0) indicates more relevant results.

    Example:
        >>> result = await tavily_search(
        ...     query="restaurant market size Miami 2025",
        ...     search_depth="advanced",
        ...     topic="general",
        ...     time_range="year"
        ... )
        >>> results = json.loads(result)
        >>> for r in results:
        ...     print(f"{r['title']}: {r['url']}")
    """
    if not api_key:
        return json.dumps({
            "error": "TAVILY_API_KEY not configured",
            "message": "To use Tavily search:\n1. Get API key from https://app.tavily.com/home\n2. Add to .env: TAVILY_API_KEY=your_key\n3. Restart agent"
        })

    try:
        client = AsyncTavilyClient(api_key=api_key)

        # Build search parameters
        search_params = {
            "query": query,
            "search_depth": search_depth,
            "topic": topic,
        }

        # Add time range if specified
        if time_range:
            search_params["days"] = {
                "day": 1,
                "week": 7,
                "month": 30,
                "year": 365,
            }[time_range]

        # Execute search
        response = await client.search(**search_params)

        # Extract results in clean format
        results = []
        for item in response.get("results", []):
            results.append({
                "title": item.get("title", ""),
                "url": item.get("url", ""),
                "content": item.get("content", ""),
                "score": item.get("score", 0.0),
            })

        return json.dumps(results, indent=2)

    except Exception as e:
        return json.dumps({
            "error": "Tavily search failed",
            "message": str(e)
        })
