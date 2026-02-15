"""Main skill-based agent implementation with progressive disclosure."""

import logging
from pydantic_ai import Agent, RunContext
from pydantic import BaseModel
from typing import Optional, Literal
from functools import partial

from src.providers import get_llm_model
from src.dependencies import AgentDependencies
from src.prompts import MAIN_SYSTEM_PROMPT
from src.skill_toolset import skill_tools
from src.http_tools import http_get, http_post
from src.tavily_tools import tavily_search
from src.settings import load_settings

# Initialize settings
_settings = load_settings()

# Configure Logfire only if token is present
if _settings.logfire_token:
    try:
        import logfire

        logfire.configure(
            token=_settings.logfire_token,
            send_to_logfire='if-token-present',
            service_name=_settings.logfire_service_name,
            environment=_settings.logfire_environment,
            console=logfire.ConsoleOptions(show_project_link=False),
        )

        # Instrument Pydantic AI
        logfire.instrument_pydantic_ai()

        # Instrument HTTP requests to LLM providers
        logfire.instrument_httpx(capture_all=True)

        logger = logging.getLogger(__name__)
        logger.info(f"logfire_enabled: service={_settings.logfire_service_name}")
    except Exception as e:
        logger = logging.getLogger(__name__)
        logger.warning(f"logfire_initialization_failed: {str(e)}")
else:
    logger = logging.getLogger(__name__)
    logger.info("logfire_disabled: token not provided")


class AgentState(BaseModel):
    """Minimal shared state for the skill agent."""

    pass


# Create the skill-based agent
skill_agent = Agent(
    get_llm_model(),
    deps_type=AgentDependencies,
    system_prompt="",  # Will be set dynamically via decorator
    toolsets=[skill_tools],  # Register skill toolset here
)

# Register Tavily search tool if API key is configured
if _settings.tavily_api_key:
    try:
        # Create a tool wrapper with API key pre-injected
        @skill_agent.tool
        async def tavily_search_tool(
            ctx: RunContext[AgentDependencies],
            query: str,
            search_depth: Literal["basic", "advanced"] = "basic",
            topic: Literal["general", "news"] = "general",
            time_range: Optional[Literal["day", "week", "month", "year"]] = None,
        ) -> str:
            """
            Search the web using Tavily's AI-powered search engine.

            This tool uses Tavily to find high-quality, research-optimized web content.
            Unlike standard search engines, Tavily filters out ads and low-quality content,
            focusing on authoritative sources.

            Args:
                ctx: Agent runtime context
                query: Search query (e.g., "restaurant market size Miami 2025")
                search_depth: "basic" (3-5 results) or "advanced" (10-15 results). Use "advanced" for research.
                topic: "general" (all sources) or "news" (recent articles). Use "general" for market data.
                time_range: Filter by date - "day", "week", "month", or "year". None = no time filter.

            Returns:
                JSON string with search results containing title, url, content, and score fields.
            """
            return await tavily_search(
                query=query,
                search_depth=search_depth,
                topic=topic,
                time_range=time_range,
                api_key=_settings.tavily_api_key,
            )

        logger.info("tavily_search_tool_registered")
    except Exception as e:
        logger.warning(f"tavily_tool_registration_failed: {str(e)}")
else:
    logger.info("tavily_disabled: API key not provided")


@skill_agent.system_prompt
async def get_system_prompt(ctx: RunContext[AgentDependencies]) -> str:
    """
    Generate system prompt with skill metadata.

    This dynamically injects skill metadata into the system prompt,
    implementing Level 1 of progressive disclosure.

    Args:
        ctx: Agent runtime context with dependencies

    Returns:
        Complete system prompt with skill metadata injected
    """
    # Initialize dependencies (including skill loader)
    await ctx.deps.initialize()

    # Get skill metadata for prompt
    skill_metadata = ""
    if ctx.deps.skill_loader:
        skill_metadata = ctx.deps.skill_loader.get_skill_metadata_prompt()

    # Inject skill metadata into base prompt
    return MAIN_SYSTEM_PROMPT.format(skill_metadata=skill_metadata)


@skill_agent.tool
async def http_get_tool(
    ctx: RunContext[AgentDependencies],
    url: str,
) -> str:
    """
    Make an HTTP GET request to fetch data from a URL.

    Use this tool when you need to:
    - Fetch data from an API (like weather, stock prices, etc.)
    - Retrieve content from a web page
    - Make any GET request to an external service

    Args:
        ctx: Agent runtime context with dependencies
        url: The full URL to fetch (e.g., "https://api.example.com/data")

    Returns:
        Response body (JSON is formatted nicely), or error message if request fails
    """
    return await http_get(ctx, url)


@skill_agent.tool
async def http_post_tool(
    ctx: RunContext[AgentDependencies],
    url: str,
    body: Optional[str] = None,
) -> str:
    """
    Make an HTTP POST request to send data to a URL.

    Use this tool when you need to:
    - Send data to an API
    - Submit form data
    - Make any POST request to an external service

    Args:
        ctx: Agent runtime context with dependencies
        url: The full URL to post to
        body: Request body as a string (use JSON string for JSON APIs)

    Returns:
        Response body, or error message if request fails
    """
    return await http_post(ctx, url, body)
