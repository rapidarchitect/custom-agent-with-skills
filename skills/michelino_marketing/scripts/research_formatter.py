"""
Market Research Report Formatter

Reference implementation showing report formatting patterns for market research.
This file is NOT directly callable by the agent - it serves as a reference for
formatting techniques and structure.
"""

from typing import List, Dict, Any
from dataclasses import dataclass


@dataclass
class ResearchResult:
    """Represents a single search result from Tavily."""

    title: str
    url: str
    content: str
    score: float


@dataclass
class MarketInsights:
    """Structured market research insights."""

    market_size: str
    growth_rate: str
    num_establishments: str
    employment: str
    major_players: List[str]
    trends: List[str]
    opportunities: List[str]
    sources: List[Dict[str, str]]


def format_executive_summary(insights: MarketInsights, industry: str, city: str) -> str:
    """
    Format executive summary section.

    Args:
        insights: Structured market insights
        industry: Industry name
        city: City name

    Returns:
        Formatted markdown executive summary
    """
    return f"""## Executive Summary

{city}'s {industry} market ({insights.market_size}) is growing {insights.growth_rate} annually. Key opportunities include {', '.join(insights.opportunities[:2])}. Major players like {', '.join(insights.major_players[:2])} dominate the landscape.
"""


def format_market_overview(insights: MarketInsights) -> str:
    """
    Format market overview section with key metrics.

    Args:
        insights: Structured market insights

    Returns:
        Formatted markdown market overview
    """
    return f"""### Market Overview

- Market size: {insights.market_size}
- Growth rate: {insights.growth_rate}
- Number of establishments: {insights.num_establishments}
- Employment: {insights.employment}
"""


def format_competitive_landscape(insights: MarketInsights) -> str:
    """
    Format competitive landscape section.

    Args:
        insights: Structured market insights

    Returns:
        Formatted markdown competitive landscape
    """
    players_list = "\n".join(f"- {player}" for player in insights.major_players)

    return f"""### Competitive Landscape

**Major Players:**
{players_list}

**Market Structure:** [Analysis based on fragmentation data]

**Barriers to Entry:** [Based on capital requirements, regulations, competition]
"""


def format_trends(insights: MarketInsights) -> str:
    """
    Format trends section.

    Args:
        insights: Structured market insights

    Returns:
        Formatted markdown trends
    """
    trends_list = "\n".join(f"- {trend}" for trend in insights.trends)

    return f"""### Current Trends

{trends_list}
"""


def format_opportunities(insights: MarketInsights) -> str:
    """
    Format opportunities section.

    Args:
        insights: Structured market insights

    Returns:
        Formatted markdown opportunities
    """
    opportunities_list = "\n".join(f"- {opp}" for opp in insights.opportunities)

    return f"""### Opportunities

{opportunities_list}
"""


def format_sources(insights: MarketInsights) -> str:
    """
    Format sources section with citations.

    Args:
        insights: Structured market insights

    Returns:
        Formatted markdown sources with URLs
    """
    sources_list = "\n".join(
        f"{i + 1}. [{source['title']}]({source['url']})"
        for i, source in enumerate(insights.sources)
    )

    return f"""### Sources

{sources_list}
"""


def format_recommendations(recommendations: List[str]) -> str:
    """
    Format recommendations section.

    Args:
        recommendations: List of actionable recommendations

    Returns:
        Formatted markdown recommendations
    """
    recs_list = "\n".join(f"{i + 1}. {rec}" for i, rec in enumerate(recommendations))

    return f"""## Recommendations

Based on the research:

{recs_list}
"""


def format_complete_report(
    industry: str,
    city: str,
    insights: MarketInsights,
    recommendations: List[str],
) -> str:
    """
    Assemble complete market research report.

    Args:
        industry: Industry name
        city: City name
        insights: Structured market insights
        recommendations: List of recommendations

    Returns:
        Complete formatted markdown report
    """
    report = f"""# Market Research Report: {industry.title()} in {city}

{format_executive_summary(insights, industry, city)}

---

## {industry.title()} Industry Analysis

{format_market_overview(insights)}

{format_competitive_landscape(insights)}

{format_trends(insights)}

{format_opportunities(insights)}

{format_sources(insights)}

---

{format_recommendations(recommendations)}

---

**Follow-up Questions:**
- Would you like me to research additional industries?
- Should I dive deeper into any specific aspect?
- Do you need competitor analysis for specific companies?
"""

    return report


def extract_data_point(content: str, keywords: List[str]) -> str:
    """
    Extract specific data point from content based on keywords.

    This is a simplified reference implementation. In practice, you'd use
    more sophisticated text analysis or let the LLM extract structured data.

    Args:
        content: Source text content
        keywords: Keywords to search for

    Returns:
        Extracted data point or "Data not found"
    """
    # Simplified - in practice, use regex or LLM extraction
    for keyword in keywords:
        if keyword.lower() in content.lower():
            # Find sentence containing keyword
            sentences = content.split(".")
            for sentence in sentences:
                if keyword.lower() in sentence.lower():
                    return sentence.strip()

    return "Data not found"


def synthesize_insights(results: List[ResearchResult]) -> MarketInsights:
    """
    Synthesize research results into structured insights.

    This is a reference pattern. In practice, the LLM would perform this
    synthesis based on the SKILL.md instructions.

    Args:
        results: List of Tavily search results

    Returns:
        Structured market insights
    """
    # Reference pattern - shows data extraction approach
    # In practice, LLM extracts this from result content

    market_size = extract_data_point(
        results[0].content, ["market size", "market value", "revenue"]
    )

    growth_rate = extract_data_point(results[0].content, ["growth", "YoY", "CAGR"])

    # Combine all sources
    sources = [
        {"title": result.title, "url": result.url}
        for result in results
        if result.score > 0.5
    ]

    return MarketInsights(
        market_size=market_size,
        growth_rate=growth_rate,
        num_establishments="[Extract from results]",
        employment="[Extract from results]",
        major_players=["[Extract from results]"],
        trends=["[Extract from results]"],
        opportunities=["[Extract from results]"],
        sources=sources[:5],  # Top 5 sources
    )


def format_multi_industry_comparison(industries_insights: Dict[str, MarketInsights], city: str) -> str:
    """
    Format comparison table for multiple industries.

    Args:
        industries_insights: Dict mapping industry names to their insights
        city: City name

    Returns:
        Formatted markdown comparison table
    """
    table_header = """## Cross-Industry Comparison

| Metric | """ + " | ".join(industries_insights.keys()) + """ |
| ------ | """ + " | ".join(["------"] * len(industries_insights)) + """ |
"""

    # Market size row
    market_sizes = [insights.market_size for insights in industries_insights.values()]
    table_row_1 = f"| Market Size | {' | '.join(market_sizes)} |\n"

    # Growth rate row
    growth_rates = [insights.growth_rate for insights in industries_insights.values()]
    table_row_2 = f"| Growth Rate | {' | '.join(growth_rates)} |\n"

    return table_header + table_row_1 + table_row_2 + "\n**Insights:** [Comparative analysis across industries]\n"


# Example usage (for reference only - not executed by agent)
if __name__ == "__main__":
    # This demonstrates the formatting pattern
    # The agent uses these patterns directly in its responses

    # Example insights
    example_insights = MarketInsights(
        market_size="$3.2B",
        growth_rate="15% YoY",
        num_establishments="5,000+",
        employment="85,000 workers",
        major_players=["Big Time Restaurant Group", "50 Eggs Hospitality"],
        trends=[
            "Ghost kitchens growing 25% YoY",
            "Health-conscious concepts expanding",
            "Technology adoption (80% use online ordering)",
        ],
        opportunities=[
            "Healthy fast-casual concepts in underserved areas",
            "Delivery-first infrastructure",
            "Premium differentiation strategies",
        ],
        sources=[
            {
                "title": "Miami Restaurant Market Analysis 2025",
                "url": "https://example.com/article1",
            },
            {
                "title": "Top Restaurant Groups in South Florida",
                "url": "https://example.com/article2",
            },
        ],
    )

    example_recommendations = [
        "Consider health-focused fast-casual concept in Wynwood (identified gap)",
        "Build delivery-first infrastructure (60% of customers use apps)",
        "Focus on differentiation (high competition requires unique positioning)",
    ]

    # Generate complete report
    report = format_complete_report(
        industry="restaurants",
        city="Miami",
        insights=example_insights,
        recommendations=example_recommendations,
    )

    print(report)
