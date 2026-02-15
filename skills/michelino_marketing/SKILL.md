---
name: michelino_marketing
description: Conduct market research for specific industries in cities using web search. Use when user asks about marketing opportunities, market analysis, or business research for local markets.
version: 1.0.0
author: Workshop Team
---

# Michelino Marketing Research Skill

Conducts comprehensive market research for specific industries in cities using Tavily's AI-powered web search API.

## When to Use

- User asks about market analysis for a specific city or region
- User wants to research competitive landscape for an industry
- User needs marketing opportunities or business intelligence
- User asks about trends, market size, or customer insights
- User mentions business planning or market entry strategy

## Available Operations

1. **Market Research**: Comprehensive analysis of an industry in a specific location
2. **Competitive Landscape**: Identify key players and market share distribution
3. **Trend Analysis**: Discover current trends and emerging patterns
4. **Customer Intelligence**: Understand demographics and customer preferences

## Instructions

### Step 1: Conversational Information Gathering

**CRITICAL**: Do NOT prompt as a form. Ask conversationally, one question at a time.

1. **Identify if user mentioned location**:
   - If YES: Confirm: "I'll research [industries] in [city]."
   - If NO: Ask: "Which city would you like me to research?"

2. **Identify if user mentioned industries**:
   - If YES: Confirm industries
   - If NO: Ask conversationally: "What industries are you interested in? For example: restaurants, real estate, healthcare, retail, technology..."

3. **Confirm the research scope**:

   ```
   Perfect! I'll conduct market research for:
   - Location: [City, State/Country]
   - Industries: [Industry 1], [Industry 2], ...

   This will take a moment as I search current information. Let me get started.
   ```

### Step 2: Load API Reference

**BEFORE making any Tavily API calls**, load the API documentation:

```
read_skill_file("michelino_marketing", "references/tavily_api_reference.md")
```

This provides:

- Function signature and parameters
- Best practices for query construction
- Response format and error handling
- Rate limit considerations

### Step 3: Construct Strategic Search Queries

**Load the research guide** for query construction patterns:

```
read_skill_file("michelino_marketing", "references/market_research_guide.md")
```

**For EACH industry**, create 2-3 strategic queries:

1. **Market Overview Query**:
   - Template: `"{industry} market size {city} {current_year}"`
   - Example: `"restaurant market size Miami 2025"`
   - Focus: Market size, growth rates, economic impact

2. **Competitive Intelligence Query**:
   - Template: `"{industry} companies {city} competitive landscape"`
   - Example: `"restaurant companies Miami competitive landscape"`
   - Focus: Key players, market share, barriers to entry

3. **Trends & Opportunities Query**:
   - Template: `"{industry} trends {city} {current_year}"`
   - Example: `"restaurant trends Miami 2025"`
   - Focus: Emerging trends, customer preferences, opportunities

**Load industry keywords** if user terms are ambiguous:

```
read_skill_file("michelino_marketing", "references/industry_categories.md")
```

### Step 4: Execute Tavily Searches

For each query, use the `tavily_search` tool:

```python
tavily_search(
    query="restaurant market size Miami 2025",
    search_depth="advanced",  # Use "advanced" for comprehensive research
    topic="general",          # Use "general" for market data, "news" for trends
    time_range="year"         # Use "year" for comprehensive, "month" for recent
)
```

**Search Strategy**:

- **Single Industry**: 2-3 queries (overview, competitive, trends)
- **Multiple Industries**: 2-3 queries per industry
- **Total Budget**: Keep under 10 searches per research session (rate limits)

**Handle Results**:

- Tavily returns: `[{title, url, content, score}, ...]`
- Higher score = more relevant (0.0 to 1.0)
- Use top 3-5 results per query
- Track source URLs for citations

### Step 5: Synthesize Research Report

**Structure your report using this format**:

```markdown
# Market Research Report: [Industries] in [City]

## Executive Summary

[2-3 sentences highlighting key findings across all industries]

---

## [Industry 1] Analysis

### Market Overview

- Market size: [data with source]
- Growth rate: [data with source]
- Number of establishments: [data with source]
- Employment: [data with source]

### Competitive Landscape

- Major players: [list with descriptions]
- Market share distribution: [data]
- Barriers to entry: [analysis]
- Market fragmentation: [analysis]

### Current Trends

- Trend 1: [description with data]
- Trend 2: [description with data]
- Trend 3: [description with data]

### Opportunities

- Identified gaps: [analysis]
- Growth areas: [specific neighborhoods/segments]
- Technology adoption: [insights]
- Customer needs: [unmet needs]

### Sources

1. [Title](URL) - Brief description
2. [Title](URL) - Brief description
   ...

---

## [Industry 2] Analysis

[Repeat structure for additional industries]

---

## Recommendations

Based on the research:

1. [Specific, actionable recommendation with justification]
2. [Specific, actionable recommendation with justification]
3. [Specific, actionable recommendation with justification]

---

**Follow-up Questions**:

- Would you like me to research additional industries?
- Should I dive deeper into any specific aspect?
- Do you need competitor analysis for specific companies?
```

**Synthesis Best Practices**:

- Cite sources with URLs for all data points
- Present quantitative data when available
- Identify gaps where data is limited
- Avoid speculation - stick to search results
- Compare across industries when researching multiple

### Step 6: Error Handling

**If Tavily API key not configured**:

```
The michelino_marketing skill requires a TAVILY_API_KEY to function.

To use this skill:
1. Get an API key from https://app.tavily.com/home (free tier: 1000 searches/month)
2. Add to your .envo file: TAVILY_API_KEY=your_key_here
3. Restart the agent

Would you like help with something else, or guidance on setting up Tavily?
```

**If no results found**:

```
I couldn't find sufficient data for [industry] in [city]. This could mean:
- The search terms need refinement (try broader terms)
- Limited public data available for this specific market
- The industry name might be ambiguous

Would you like me to:
- Try alternative search terms?
- Research a nearby larger city?
- Focus on related industries?
```

**If rate limit exceeded**:

```
I've reached the Tavily API rate limit (1000 searches/month on free tier).

Options:
- Wait until next month for limit reset
- Upgrade Tavily plan for higher limits
- Use cached research if available

Would you like me to work with the data I've gathered so far?
```

## Resources

**ALWAYS read API reference before making searches**:

- `references/tavily_api_reference.md` - Complete Tavily API documentation and best practices

**Read for research methodology**:

- `references/market_research_guide.md` - Research framework and process
- `references/industry_categories.md` - Industry keyword mappings

**Reference for formatting**:

- `scripts/research_formatter.py` - Example report formatting patterns (reference only)

## Examples

### Example 1: Single Industry Research

**User**: "Research the restaurant market in Miami"

**Agent**:

1. Identifies: location=Miami, industry=restaurants
2. Confirms: "I'll research the restaurant industry in Miami, Florida."
3. Loads `references/tavily_api_reference.md`
4. Executes 3 searches:
   - "restaurant market size Miami 2025"
   - "restaurant companies Miami competitive landscape"
   - "restaurant trends Miami 2025"
5. Synthesizes findings into structured report
6. Includes sources with URLs
7. Provides actionable recommendations

### Example 2: Multi-Industry Research

**User**: "What are the marketing opportunities in Austin?"

**Agent**:

1. Asks: "Which city would you like me to research?" ❌ (User already said Austin!)
2. Confirms: "I'll research opportunities in Austin, Texas. What industries are you interested in? For example: restaurants, real estate, healthcare, retail, technology..."
3. User: "Restaurants and retail"
4. Confirms: "Perfect! I'll conduct market research for: Location: Austin, Texas | Industries: Restaurants, Retail"
5. Loads API reference and industry categories
6. Executes 6 searches (3 per industry)
7. Creates report with separate sections for each industry
8. Includes comparative insights and recommendations

### Example 3: Conversational Clarification

**User**: "I need market research"

**Agent**: "I'd be happy to help with market research. Which city or region would you like me to research?"

**User**: "Boston"

**Agent**: "Got it, we'll focus on Boston. What industries are you interested in? For example: healthcare, technology, education, finance, real estate..."

**User**: "Healthcare and biotech"

**Agent**: "Perfect! I'll conduct market research for:

- Location: Boston, Massachusetts
- Industries: Healthcare, Biotechnology

This will take a moment as I search current information. Let me get started."

[Loads skill, executes searches, presents report]

### Example 4: Error Handling - No API Key

**User**: "Research the coffee shop market in Seattle"

**Agent**: "The michelino_marketing skill requires a TAVILY_API_KEY to function.

To use this skill:

1. Get an API key from https://app.tavily.com/home (free tier: 1000 searches/month)
2. Add to your .envo file: TAVILY_API_KEY=your_key_here
3. Restart the agent

Would you like help with something else, or guidance on setting up Tavily?"

### Example 5: Ambiguous Industry Terms

**User**: "Research the food market in Portland"

**Agent** (loads `references/industry_categories.md`, sees food has multiple subcategories):

"I can research the food market in Portland. To give you the most relevant insights, could you specify which segment?

- **Food & Beverage Services**: Restaurants, cafes, bars, catering
- **Food Retail**: Grocery stores, specialty food stores, farmers markets
- **Food Production**: Food manufacturing, food processing, distribution

Or would you like me to research all food-related sectors?"

## Notes

### API Requirements

- Requires `TAVILY_API_KEY` environment variable
- Free tier: 1000 searches/month (sufficient for ~100-500 research sessions)
- No credit card required for signup
- Get key from: https://app.tavily.com/home

### Search Budget

- Single industry: 2-3 searches
- Multiple industries: 2-3 searches per industry
- Keep total under 10 searches per session

### Best Practices

- Always confirm location and industries with user before searching
- Load API reference before first Tavily call
- Use "advanced" search_depth for comprehensive research
- Cite all sources with URLs
- Focus on current year data when available
- Identify data gaps honestly

### Limitations

- Results depend on publicly available web data
- Some niche industries may have limited information
- Data quality varies by source
- Rate limits on free tier (1000/month)
- Historical data may be more limited than current data
