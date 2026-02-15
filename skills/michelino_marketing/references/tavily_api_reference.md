# Tavily Search API Reference

Complete documentation for using the Tavily AI-powered search API for market research.

## Overview

Tavily is an AI-powered search engine optimized for research and analysis. Unlike standard search engines, Tavily:

- Filters out ads and low-quality content
- Provides AI-curated, research-optimized results
- Returns structured data with relevance scores
- Focuses on authoritative sources

Perfect for market research, competitive intelligence, and business analysis.

## Function Signature

```python
tavily_search(
    query: str,
    search_depth: str = "basic",
    topic: str = "general",
    time_range: str = None
) -> list[dict]
```

## Parameters

### `query` (required)

The search query string.

**Best Practices:**

- Be specific: "restaurant market size Miami 2025" > "Miami restaurants"
- Include location: Always specify city/region
- Include year: "2025" or "2024" for current data
- Use industry terms: "competitive landscape", "market size", "growth rate"
- Keep it natural: Write as you would ask a human expert

**Good Examples:**

```
"coffee shop market size Seattle 2025"
"healthcare industry Boston competitive landscape"
"retail trends Austin Texas 2025"
"real estate market analysis Miami"
```

**Bad Examples:**

```
"restaurants" (too vague)
"Miami" (what about Miami?)
"market research" (no location or industry)
"how big is the restaurant market in Miami" (too conversational)
```

### `search_depth`

Controls the depth and quality of search results.

**Options:**

- `"basic"`: Fast, fewer sources (3-5 results)
- `"advanced"`: Comprehensive, more sources (10-15 results)

**For Market Research:**

- **Always use `"advanced"`** - provides comprehensive data
- Better source diversity
- More authoritative sources
- Worth the extra API call cost

**Example:**

```python
tavily_search(
    query="restaurant market Miami 2025",
    search_depth="advanced"  # Use advanced for research
)
```

### `topic`

Controls the type of sources to prioritize.

**Options:**

- `"general"`: All sources (news, blogs, reports, data)
- `"news"`: Prioritize news articles and recent updates

**For Market Research:**

- **Use `"general"`** for market size, competitive landscape, industry data
- **Use `"news"`** for trends, recent developments, emerging patterns

**Examples:**

```python
# Market overview - use "general"
tavily_search(
    query="healthcare market size Boston 2025",
    topic="general"
)

# Trends - use "news"
tavily_search(
    query="healthcare trends Boston 2025",
    topic="news"
)
```

### `time_range`

Filters results by publication date (optional).

**Options:**

- `"day"`: Last 24 hours
- `"week"`: Last 7 days
- `"month"`: Last 30 days
- `"year"`: Last 12 months
- `None`: No time filter (default)

**For Market Research:**

- **Use `"year"`** for comprehensive market data
- **Use `"month"`** for recent trends and developments
- **Use `None`** for historical context or established industries

**Example:**

```python
# Comprehensive market research - use "year"
tavily_search(
    query="restaurant market Miami competitive landscape",
    time_range="year"
)

# Recent trends - use "month"
tavily_search(
    query="restaurant trends Miami 2025",
    time_range="month"
)
```

## Response Format

Tavily returns a list of result dictionaries:

```python
[
    {
        "title": str,      # Page title
        "url": str,        # Source URL
        "content": str,    # Extracted text content (500-1000 words)
        "score": float     # Relevance score (0.0 to 1.0)
    },
    ...
]
```

### Fields Explained

**`title`**

- Page title or headline
- Use in citations and source lists

**`url`**

- Full URL to the source
- Always cite with results
- Enables user verification

**`content`**

- AI-extracted relevant text
- Cleaned, formatted, no ads
- Typically 500-1000 words
- **This is your research data**

**`score`**

- Relevance score (0.0 to 1.0)
- Higher = more relevant to query
- Results are sorted by score (highest first)
- **Focus on results with score > 0.5**

### Example Response

```python
[
    {
        "title": "Miami Restaurant Industry Report 2025",
        "url": "https://miamibusiness.com/restaurant-report-2025",
        "content": "Miami's restaurant market reached $3.2B in 2025, growing 15% year-over-year. The industry employs 85,000+ workers across 5,000+ establishments. Key trends include ghost kitchens (25% growth), health-focused concepts, and technology adoption...",
        "score": 0.92
    },
    {
        "title": "Top 10 Restaurant Groups in South Florida",
        "url": "https://foodservice.com/top-restaurant-groups-miami",
        "content": "Big Time Restaurant Group and 50 Eggs Hospitality dominate Miami's restaurant scene. Together, they operate 150+ locations and control approximately 20% of the market share. Independent restaurants make up 70% of establishments...",
        "score": 0.87
    },
    ...
]
```

## Rate Limits

**Free Tier:**

- 1000 searches per month
- No credit card required
- Resets on 1st of each month

**Usage Budget:**

- Single industry research: 2-3 searches
- Multi-industry research: 6-9 searches (3 industries)
- Budget allows ~100-500 research sessions per month

**Best Practices:**

- Construct strategic queries (quality > quantity)
- Use 2-3 well-crafted queries instead of 10 rushed ones
- Batch related information into single searches when possible

## Error Handling

### Rate Limit Exceeded

```python
# Error message
"Rate limit exceeded. Limit: 1000 searches/month. Resets on [date]."
```

**Response:**

```
I've reached the Tavily API rate limit (1000 searches/month on free tier).

Options:
- Wait until [reset date] for limit reset
- Upgrade Tavily plan for higher limits
- Use the data I've gathered so far

Would you like me to work with existing results?
```

### No Results Found

```python
# Empty list returned
[]
```

**Response:**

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

### API Key Not Configured

```python
# Error from tavily_search tool
"TAVILY_API_KEY not configured"
```

**Response:**

```
The michelino_marketing skill requires a TAVILY_API_KEY to function.

To use this skill:
1. Get an API key from https://app.tavily.com/home (free tier: 1000 searches/month)
2. Add to your .envo file: TAVILY_API_KEY=your_key_here
3. Restart the agent

Would you like help with something else, or guidance on setting up Tavily?
```

## Query Construction Patterns

### Market Overview Queries

**Goal:** Market size, growth rates, economic impact

**Template:**

```
"{industry} market size {city} {year}"
"{industry} industry analysis {city} {year}"
"{industry} economic impact {city}"
```

**Examples:**

```
"restaurant market size Miami 2025"
"healthcare industry analysis Boston 2025"
"retail economic impact Austin Texas"
```

### Competitive Intelligence Queries

**Goal:** Key players, market share, competition

**Template:**

```
"{industry} companies {city} competitive landscape"
"{industry} market share {city}"
"top {industry} businesses {city}"
```

**Examples:**

```
"restaurant companies Miami competitive landscape"
"healthcare market share Boston"
"top retail businesses Austin Texas"
```

### Trends & Opportunities Queries

**Goal:** Emerging trends, customer preferences, gaps

**Template:**

```
"{industry} trends {city} {year}"
"{industry} emerging opportunities {city}"
"{industry} customer preferences {city}"
```

**Examples:**

```
"restaurant trends Miami 2025"
"healthcare emerging opportunities Boston"
"retail customer preferences Austin"
```

## Complete Research Example

### Research Goal

Analyze the restaurant industry in Miami.

### Query 1: Market Overview

```python
result1 = tavily_search(
    query="restaurant market size Miami 2025",
    search_depth="advanced",
    topic="general",
    time_range="year"
)
```

**Expected Data:**

- Market size (revenue)
- Number of establishments
- Employment figures
- Growth rates

### Query 2: Competitive Landscape

```python
result2 = tavily_search(
    query="restaurant companies Miami competitive landscape",
    search_depth="advanced",
    topic="general",
    time_range="year"
)
```

**Expected Data:**

- Major restaurant groups
- Market share distribution
- Independent vs. chain ratio
- Barriers to entry

### Query 3: Trends

```python
result3 = tavily_search(
    query="restaurant trends Miami 2025",
    search_depth="advanced",
    topic="news",
    time_range="month"
)
```

**Expected Data:**

- Emerging concepts (ghost kitchens, etc.)
- Customer preferences
- Technology adoption
- Growth segments

### Synthesizing Results

```python
# Combine all results
all_results = result1 + result2 + result3

# Filter by relevance score
high_quality = [r for r in all_results if r["score"] > 0.5]

# Extract data points
for result in high_quality:
    # Use result["content"] for data
    # Use result["url"] for citations
    # Use result["title"] for source names
```

## Tips for Better Results

### 1. Be Specific with Locations

**Good:**

- "Miami, Florida" (city + state)
- "Boston, Massachusetts"
- "Austin, Texas"

**Bad:**

- "Miami" (ambiguous - Florida or Oklahoma?)
- "Portland" (Oregon or Maine?)

### 2. Use Current Year

Always include the current year for recent data:

```
"restaurant market Miami 2025"  # Good
"restaurant market Miami"       # Bad - might get old data
```

### 3. Use Industry Standard Terms

**Good:**

- "competitive landscape"
- "market size"
- "market share"
- "growth rate"

**Bad:**

- "who are the competitors"
- "how big is the market"
- "who's winning"

### 4. Batch Related Queries

Instead of:

```
"Miami restaurant market size"
"Miami restaurant revenue"
"Miami restaurant growth"
```

Use:

```
"Miami restaurant market size revenue growth 2025"
```

### 5. Trust the AI Curation

Tavily's AI filtering means:

- Top results are genuinely relevant
- You can use fewer results (top 3-5)
- Scores > 0.5 are high quality
- No need to filter out ads or spam

## Getting an API Key

1. Visit: https://app.tavily.com/home
2. Sign up (free, no credit card required)
3. Copy API key from dashboard
4. Add to `.envo` file:
   ```bash
   TAVILY_API_KEY=tvly-xxxxxxxxxxxxx
   ```
5. Restart agent

**Free Tier Benefits:**

- 1000 searches/month
- No expiration
- No credit card needed
- Full API access

## Additional Resources

- **Tavily Documentation**: https://docs.tavily.com/
- **API Dashboard**: https://app.tavily.com/home
- **Pricing**: https://tavily.com/pricing (free tier sufficient for most use cases)
