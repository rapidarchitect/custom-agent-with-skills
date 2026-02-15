# Skill-Based Pydantic AI Agent: Developer Guide

> **Framework-agnostic skill system with progressive disclosure for context-efficient AI agents**

---

## Table of Contents

1. [Quick Start](#quick-start)
2. [Creating Skills](#creating-skills)
3. [Agent Integration](#agent-integration)
4. [Example Dialogs](#example-dialogs)
5. [Edge Cases & Error Handling](#edge-cases--error-handling)
6. [Configuration & Validation](#configuration--validation)
7. [Troubleshooting](#troubleshooting)
8. [API Reference](#api-reference)

---

## Quick Start

### Installation

```bash
# Clone repository
git clone https://github.com/yourusername/custom-skill-agent.git
cd custom-skill-agent

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # Unix/macOS
# OR
.venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt
```

### Environment Setup

Create `.env` file in project root:

```bash
# LLM Provider Configuration
LLM_PROVIDER=openrouter
LLM_API_KEY=sk-or-v1-your-api-key-here
LLM_MODEL=anthropic/claude-sonnet-4.5
LLM_BASE_URL=https://openrouter.ai/api/v1

# Skills Configuration
SKILLS_DIR=skills

# Application Settings
APP_ENV=development
LOG_LEVEL=INFO

# Tavily Search API (Optional)
TAVILY_API_KEY=tvly-xxx  # Get from https://app.tavily.com/home
```

### Basic Usage

```python
from src.agent import skill_agent
from src.dependencies import AgentDependencies

# Initialize dependencies
deps = AgentDependencies()
await deps.initialize()

# Run agent
result = await skill_agent.run(
    "What's the weather in San Francisco?",
    deps=deps
)

print(result.data)
```

**Expected Output:**

```
Agent initializes, discovers weather skill, loads instructions,
and provides weather information using the skill's guidance.
```

### CLI Usage

```bash
# Run interactive CLI
python -m src.cli

# Example session:
> What skills do you have available?
Agent: I have access to the following skills:
- weather: Get weather information for locations
- code_review: Review code for best practices and issues

> Get the weather for New York City
Agent: [Loads weather skill] The current weather in New York City is...
```

---

## Creating Skills

### Minimal Skill Structure

```
skills/my_skill/
├── SKILL.md              # Required: Frontmatter + instructions
├── references/           # Optional: Documentation
│   └── api_reference.md
├── scripts/              # Optional: Helper scripts
│   └── helper.py
└── assets/               # Optional: Templates, data
    └── template.txt
```

### SKILL.md Template

```markdown
---
name: my_skill
description: Brief description for agent discovery (1-2 sentences)
version: 1.0.0
author: Your Name
---

# My Skill

## Purpose

What this skill does and when to use it.

## When to Use

- User asks about X
- Task requires Y
- Situation involves Z

## Instructions

### Step 1: Identify the Request

Check if the user's request matches the use cases above.

### Step 2: Load Resources (if needed)

If you need detailed information, use:

- `read_skill_file(skill_name="my_skill", file_path="references/api_reference.md")`

### Step 3: Execute

Perform the task using the guidance below...

## Available Resources

- `references/api_reference.md` - Detailed API documentation
- `scripts/helper.py` - Helper functions (not directly callable)

## Examples

### Example 1: Simple Use Case

**User**: "Do X for me"
**Agent**:

1. Loads skill
2. Reads `references/api_reference.md` if needed
3. Provides response based on instructions

## Notes

- Limitation 1
- Limitation 2
```

### Code Snippet: Create New Skill

````bash
# Create skill directory
mkdir -p skills/calculator/{references,scripts,assets}

# Create SKILL.md
cat > skills/calculator/SKILL.md << 'EOF'
---
name: calculator
description: Perform mathematical calculations and conversions
version: 1.0.0
author: Workshop Team
---

# Calculator Skill

## Purpose
Perform arithmetic operations, unit conversions, and mathematical computations.

## When to Use
- User asks for calculations (e.g., "what's 15% of 200?")
- Mathematical operations needed
- Unit conversions (e.g., miles to kilometers)

## Instructions

### Basic Arithmetic
Use Python for calculations:
- Addition, subtraction, multiplication, division
- Percentages: `value * (percentage / 100)`
- Powers: `base ** exponent`

### Unit Conversions
Load conversion factors from resources:
```python
# Example
result = await read_skill_file(
    skill_name="calculator",
    file_path="references/conversions.md"
)
````

## Examples

### Example 1: Percentage

**User**: "What's 15% of 200?"
**Agent**:

- Calculate: 200 \* (15 / 100) = 30
- Response: "15% of 200 is 30"

### Example 2: Unit Conversion

**User**: "Convert 5 miles to kilometers"
**Agent**:

- Load `references/conversions.md`
- Use conversion factor: 1 mile = 1.60934 km
- Calculate: 5 \* 1.60934 = 8.0467
- Response: "5 miles is approximately 8.05 kilometers"
  EOF

# Create conversion reference

cat > skills/calculator/references/conversions.md << 'EOF'

# Unit Conversions Reference

## Distance

- 1 mile = 1.60934 kilometers
- 1 kilometer = 0.621371 miles
- 1 foot = 0.3048 meters
- 1 meter = 3.28084 feet

## Temperature

- Celsius to Fahrenheit: (C × 9/5) + 32
- Fahrenheit to Celsius: (F - 32) × 5/9
  EOF

````

### Example: Skills with External APIs

Skills utilizing external APIs should:

1. **Document API requirements in references/**
   - API function signature and parameters
   - Best practices for query construction
   - Response format and error handling
   - Rate limits and usage guidelines

2. **Handle API errors gracefully**
   - Missing API key → clear setup instructions
   - Rate limits → inform user of options
   - No results → suggest alternatives

3. **Provide clear examples of API usage**
   - Show complete request/response cycles
   - Include error scenarios
   - Document expected data formats

See `skills/michelino_marketing/` for complete implementation showing:
- Tavily Search API integration
- Conversational information gathering
- Strategic query construction
- Report synthesis from multiple searches
- Comprehensive error handling



**Test the skill:**
```bash
python -m src.cli

> What's 25% of 400?
# Agent should load calculator skill and respond with 100

> Convert 10 miles to kilometers
# Agent should load skill, read conversions.md, and respond with ~16.09 km
````

---

## Agent Integration

### Complete Agent Setup

```python
from pydantic_ai import Agent, RunContext
from pydantic import BaseModel
from pathlib import Path
from src.skill_loader import SkillLoader
from src.dependencies import AgentDependencies
from src.providers import get_llm_model

# Define agent state (if needed)
class AgentState(BaseModel):
    """Shared state across agent runs."""
    pass

# Create agent
agent = Agent(
    get_llm_model(),
    deps_type=AgentDependencies,
    system_prompt=""  # Dynamic prompt
)

# Dynamic system prompt with skill metadata
@agent.system_prompt
async def get_system_prompt(ctx: RunContext[AgentDependencies]) -> str:
    """Generate system prompt with skill metadata (Level 1)."""
    await ctx.deps.initialize()

    base_prompt = """You are a helpful AI assistant with access to specialized skills.

When a user's request matches a skill's description, you should:
1. Load the skill using load_skill(skill_name="name")
2. Follow the instructions in the skill
3. Load additional resources using read_skill_file() if needed

Available Skills:
{skill_metadata}
"""

    skill_metadata = ctx.deps.skill_loader.get_skill_metadata_prompt()
    return base_prompt.format(skill_metadata=skill_metadata)

# Register skill tools
@agent.tool
async def load_skill(
    ctx: RunContext[AgentDependencies],
    skill_name: str
) -> str:
    """
    Load full instructions for a skill (Level 2 progressive disclosure).

    Args:
        ctx: Agent runtime context
        skill_name: Name of the skill to load

    Returns:
        Full skill instructions from SKILL.md
    """
    loader = ctx.deps.skill_loader

    if skill_name not in loader.skills:
        available = ", ".join(loader.skills.keys())
        return f"Error: Skill '{skill_name}' not found. Available: {available}"

    skill = loader.skills[skill_name]
    skill_md = skill.skill_path / "SKILL.md"

    content = skill_md.read_text()

    # Strip YAML frontmatter
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            return parts[2].strip()

    return content

@agent.tool
async def read_skill_file(
    ctx: RunContext[AgentDependencies],
    skill_name: str,
    file_path: str
) -> str:
    """
    Read a file from a skill's directory (Level 3 progressive disclosure).

    Security: Validates file is within skill directory.

    Args:
        ctx: Agent runtime context
        skill_name: Name of the skill
        file_path: Path relative to skill directory

    Returns:
        File contents
    """
    loader = ctx.deps.skill_loader

    if skill_name not in loader.skills:
        return f"Error: Skill '{skill_name}' not found"

    skill = loader.skills[skill_name]
    target_file = skill.skill_path / file_path

    # Security check: prevent directory traversal
    try:
        target_file.resolve().relative_to(skill.skill_path.resolve())
    except ValueError:
        return f"Error: Access denied - file must be within skill directory"

    if not target_file.exists():
        return f"Error: File not found: {file_path}"

    return target_file.read_text()

@agent.tool
async def list_skill_files(
    ctx: RunContext[AgentDependencies],
    skill_name: str,
    directory: str = ""
) -> str:
    """
    List files available in a skill's directory.

    Args:
        ctx: Agent runtime context
        skill_name: Name of the skill
        directory: Optional subdirectory to list

    Returns:
        Formatted list of available files
    """
    loader = ctx.deps.skill_loader

    if skill_name not in loader.skills:
        return f"Error: Skill '{skill_name}' not found"

    skill = loader.skills[skill_name]
    target_dir = skill.skill_path / directory if directory else skill.skill_path

    if not target_dir.exists():
        return f"Error: Directory not found: {directory}"

    files = []
    for item in target_dir.rglob("*"):
        if item.is_file() and item.name != "SKILL.md":
            rel_path = item.relative_to(skill.skill_path)
            files.append(str(rel_path))

    if not files:
        return "No additional files found in this skill."

    return "Files available:\n" + "\n".join(f"- {f}" for f in sorted(files))
```

**Usage:**

```python
# Initialize and run
deps = AgentDependencies()
await deps.initialize()

result = await agent.run(
    "What skills do you have?",
    deps=deps
)
print(result.data)
```

---

## Example Dialogs

### Dialog 1: Weather Query (Progressive Disclosure)

```
User: What's the weather in San Francisco?

Agent (Internal):
1. Checks skill metadata → "weather" skill matches
2. Calls load_skill(skill_name="weather")
3. Receives full instructions
4. May call read_skill_file(skill_name="weather", file_path="references/api_reference.md")
5. Follows skill instructions

Agent: I'll check the weather for San Francisco using the weather skill.
[Calls weather API based on skill instructions]
The current weather in San Francisco is 62°F, partly cloudy with winds
from the west at 12 mph.
```

**Context Window Impact:**

- Level 1 (Metadata): ~50 tokens
- Level 2 (Full instructions): ~500 tokens (only when used)
- Level 3 (API reference): ~1000 tokens (only when needed)

### Dialog 2: Code Review (Multi-Step Skill)

````
User: Review this Python code:
def calc(a,b):
    return a/b

Agent (Internal):
1. Matches "code_review" skill
2. Calls load_skill(skill_name="code_review")
3. Loads references/python_best_practices.md
4. Applies review checklist

Agent: I'll review this code using the code review skill.

Issues found:
1. Missing type hints
2. No docstring
3. No zero-division check
4. Non-descriptive function name

Recommended fix:
```python
def divide_numbers(dividend: float, divisor: float) -> float:
    """
    Divide two numbers safely.

    Args:
        dividend: The number to be divided
        divisor: The number to divide by

    Returns:
        The quotient

    Raises:
        ValueError: If divisor is zero
    """
    if divisor == 0:
        raise ValueError("Cannot divide by zero")
    return dividend / divisor
````

```

### Dialog 3: Skill Not Found (Error Handling)

```

User: Analyze this dataset for me

Agent (Internal):

1. No skill matches "analyze dataset"
2. No "data_analysis" skill in registry

Agent: I don't currently have a skill for dataset analysis.
Available skills are:

- weather: Get weather information
- code_review: Review code for best practices

Would you like me to help with something else, or would you like
guidance on creating a data_analysis skill?

```

### Dialog 4: Resource Discovery

```

User: What resources does the code_review skill have?

Agent: Let me check what's available in the code_review skill.
[Calls list_skill_files(skill_name="code_review")]

The code_review skill has the following resources:

- references/python_best_practices.md
- references/security_checklist.md
- references/performance_patterns.md
- scripts/ast_analyzer.py

Would you like me to review code using this skill, or view
one of these references?

````

---

## Edge Cases & Error Handling

### 1. Skill Not Found

**Scenario:** User references non-existent skill

```python
# Agent receives: load_skill(skill_name="nonexistent")

# Error Response:
"Error: Skill 'nonexistent' not found. Available: weather, code_review"
````

**Best Practice:**

- Always list available skills in error message
- Suggest closest match if possible (fuzzy matching)

### 2. File Not Found in Skill

**Scenario:** Skill instructions reference missing file

```python
# Agent receives: read_skill_file(
#     skill_name="weather",
#     file_path="references/missing.md"
# )

# Error Response:
"Error: File not found: references/missing.md"
```

**Best Practice:**

- List available files before attempting to read
- Use `list_skill_files()` for discovery

### 3. Directory Traversal Attack

**Scenario:** Malicious file path

```python
# Attacker tries: read_skill_file(
#     skill_name="weather",
#     file_path="../../../../etc/passwd"
# )

# Security Check:
target_file.resolve().relative_to(skill.skill_path.resolve())
# Raises ValueError

# Error Response:
"Error: Access denied - file must be within skill directory"
```

**Best Practice:**

- Always validate paths before file operations
- Use `Path.resolve()` and `is_relative_to()` checks

### 4. Malformed YAML Frontmatter

**Scenario:** Invalid YAML in SKILL.md

```markdown
---

name: broken_skill
description: Missing closing delimiter

# Content starts without closing ---
```

**Handling:**

```python
try:
    metadata = yaml.safe_load(frontmatter)
except yaml.YAMLError as e:
    logger.error(f"Failed to parse {skill_md}: {e}")
    # Skip this skill and continue
    continue
```

**Best Practice:**

- Use `yaml.safe_load()` not `yaml.load()`
- Log errors but don't crash the loader
- Validate required fields (name, description)

### 5. Empty Skills Directory

**Scenario:** No skills found

```python
skills_dir = Path("skills")
if not skills_dir.exists():
    logger.warning(f"Skills directory not found: {skills_dir}")
    return []

skills = loader.discover_skills()
if not skills:
    logger.warning("No skills discovered")
```

**Best Practice:**

- Provide clear warning messages
- Agent should gracefully handle zero skills
- Suggest creating first skill

### 6. Circular Skill References

**Scenario:** Skill A references Skill B which references Skill A

```markdown
# skills/skill_a/SKILL.md

For advanced features, use skill_b

# skills/skill_b/SKILL.md

For basic operations, use skill_a
```

**Detection:**

```python
class AgentDependencies:
    skill_load_stack: List[str] = field(default_factory=list)

async def load_skill(ctx, skill_name):
    if skill_name in ctx.deps.skill_load_stack:
        return f"Error: Circular reference detected: {ctx.deps.skill_load_stack + [skill_name]}"

    ctx.deps.skill_load_stack.append(skill_name)
    try:
        # Load skill
        pass
    finally:
        ctx.deps.skill_load_stack.pop()
```

### 7. Large File Resources

**Scenario:** Skill references 50MB documentation file

```python
MAX_FILE_SIZE = 1024 * 1024  # 1MB

async def read_skill_file(ctx, skill_name, file_path):
    target_file = skill.skill_path / file_path

    file_size = target_file.stat().st_size
    if file_size > MAX_FILE_SIZE:
        return f"Error: File too large ({file_size / 1024:.0f}KB). Max: {MAX_FILE_SIZE / 1024:.0f}KB"

    return target_file.read_text()
```

### 8. Concurrent Skill Loading

**Scenario:** Multiple agents load same skill simultaneously

```python
# Thread-safe skill loader
from threading import Lock

class SkillLoader:
    _lock = Lock()
    _cache: Dict[str, SkillMetadata] = {}

    def discover_skills(self) -> List[SkillMetadata]:
        with self._lock:
            if self._cache:
                return list(self._cache.values())

            # Discover and cache
            skills = self._discover_skills_impl()
            self._cache = {s.name: s for s in skills}
            return skills
```

---

## Configuration & Validation

### Environment Variables

**Required:**

```bash
LLM_API_KEY=sk-or-v1-xxx  # Required - no default
```

**Optional with Defaults:**

```bash
LLM_PROVIDER=openrouter     # Default: openrouter
LLM_MODEL=anthropic/claude-sonnet-4.5  # Default: claude-sonnet-4.5
LLM_BASE_URL=https://openrouter.ai/api/v1
SKILLS_DIR=skills           # Default: skills/
APP_ENV=development         # Default: development
LOG_LEVEL=INFO              # Default: INFO
```

### Settings Validation

```python
from pydantic_settings import BaseSettings
from pydantic import Field, field_validator, ConfigDict
from pathlib import Path

class Settings(BaseSettings):
    """Application settings with validation."""

    model_config = ConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False
    )

    # LLM Configuration
    llm_api_key: str = Field(..., description="LLM API key (required)")
    llm_model: str = Field(
        default="anthropic/claude-sonnet-4.5",
        description="LLM model identifier"
    )
    llm_provider: str = Field(default="openrouter")
    llm_base_url: str = Field(default="https://openrouter.ai/api/v1")

    # Skills Configuration
    skills_dir: Path = Field(default=Path("skills"))

    # Application
    app_env: str = Field(default="development")
    log_level: str = Field(default="INFO")

    @field_validator("skills_dir")
    @classmethod
    def validate_skills_dir(cls, v: Path) -> Path:
        """Ensure skills directory exists."""
        if not v.exists():
            raise ValueError(f"Skills directory not found: {v}")
        if not v.is_dir():
            raise ValueError(f"Skills path is not a directory: {v}")
        return v

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Ensure valid log level."""
        valid_levels = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        v_upper = v.upper()
        if v_upper not in valid_levels:
            raise ValueError(f"Invalid log level: {v}. Must be one of {valid_levels}")
        return v_upper

# Usage
try:
    settings = Settings()
except ValidationError as e:
    print(f"Configuration error: {e}")
    sys.exit(1)
```

### Rate Limits & API Constraints

**OpenRouter Rate Limits:**

```python
# Typical limits (check your plan)
REQUESTS_PER_MINUTE = 60
TOKENS_PER_MINUTE = 100_000

# Implement rate limiting
from time import time, sleep

class RateLimiter:
    def __init__(self, max_requests: int, window_seconds: int):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests: List[float] = []

    def wait_if_needed(self) -> None:
        """Block if rate limit would be exceeded."""
        now = time()

        # Remove old requests outside window
        self.requests = [r for r in self.requests if now - r < self.window_seconds]

        if len(self.requests) >= self.max_requests:
            sleep_time = self.window_seconds - (now - self.requests[0])
            if sleep_time > 0:
                sleep(sleep_time)

        self.requests.append(time())

# Usage
rate_limiter = RateLimiter(max_requests=60, window_seconds=60)

async def run_agent(prompt: str):
    rate_limiter.wait_if_needed()
    result = await agent.run(prompt, deps=deps)
    return result
```

### Input Validation

```python
from pydantic import BaseModel, field_validator, Field

class SkillMetadata(BaseModel):
    """Validated skill metadata."""

    name: str = Field(..., min_length=1, max_length=100)
    description: str = Field(..., min_length=10, max_length=500)
    version: str = Field(default="1.0.0", pattern=r"^\d+\.\d+\.\d+$")
    author: str = Field(default="", max_length=100)
    skill_path: Path

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        """Ensure name is alphanumeric with underscores/hyphens."""
        if not v.replace("_", "").replace("-", "").isalnum():
            raise ValueError("Skill name must be alphanumeric (with _ or -)")
        return v

    @field_validator("skill_path")
    @classmethod
    def validate_skill_path(cls, v: Path) -> Path:
        """Ensure skill path exists and contains SKILL.md."""
        if not v.exists():
            raise ValueError(f"Skill path does not exist: {v}")

        skill_md = v / "SKILL.md"
        if not skill_md.exists():
            raise ValueError(f"SKILL.md not found in {v}")

        return v
```

---

## Troubleshooting

### Common Issues & Solutions

#### 1. "Skill not discovered"

**Symptoms:**

```
Agent: I have 0 skills available.
```

**Diagnosis:**

```python
# Check skills directory exists
from pathlib import Path
skills_dir = Path("skills")
print(f"Skills dir exists: {skills_dir.exists()}")
print(f"Skills dir contents: {list(skills_dir.iterdir())}")

# Check SKILL.md format
skill_md = skills_dir / "weather" / "SKILL.md"
content = skill_md.read_text()
print(f"Starts with ---: {content.startswith('---')}")
```

**Solutions:**

- Ensure `SKILL.md` exists in skill directory
- Verify YAML frontmatter has opening and closing `---`
- Check `name` and `description` fields exist in frontmatter
- Run: `python -m src.skill_loader` to debug discovery

#### 2. "ModuleNotFoundError: No module named 'src'"

**Symptoms:**

```
python -m src.cli
ModuleNotFoundError: No module named 'src'
```

**Solutions:**

```bash
# Ensure you're in project root
pwd  # Should show .../custom-skill-agent

# Verify src/ directory exists
ls -la src/

# Try installing in editable mode
pip install -e .

# Or set PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

#### 3. "API key not found"

**Symptoms:**

```
ValidationError: llm_api_key: Field required
```

**Solutions:**

```bash
# Check .env file exists
ls -la .env

# Verify API key is set
cat .env | grep LLM_API_KEY

# Manually set for testing
export LLM_API_KEY="sk-or-v1-xxx"

# Test loading
python -c "from src.settings import load_settings; print(load_settings().llm_api_key)"
```

#### 4. "Agent loads skill but doesn't follow instructions"

**Symptoms:**

```
Agent loads skill successfully but provides generic response
instead of following skill instructions.
```

**Diagnosis:**

```python
# Check what the agent receives
result = await load_skill(ctx, "weather")
print(f"Skill content length: {len(result)}")
print(f"First 500 chars:\n{result[:500]}")
```

**Solutions:**

- Ensure SKILL.md instructions are clear and directive
- Use imperative language: "Do X", not "You might want to X"
- Add explicit examples showing expected behavior
- Check that frontmatter is stripped correctly

#### 5. "Circular import errors"

**Symptoms:**

```
ImportError: cannot import name 'X' from partially initialized module
```

**Solutions:**

```python
# Bad - circular dependency
# src/agent.py
from src.skill_tools import load_skill

# src/skill_tools.py
from src.agent import skill_agent  # ❌ Circular!

# Good - use TYPE_CHECKING
# src/skill_tools.py
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from src.agent import Agent  # Only for type hints
```

#### 6. "Skills directory not in PATH"

**Symptoms:**

```
FileNotFoundError: [Errno 2] No such file or directory: 'skills'
```

**Solutions:**

```python
# Use absolute paths
from pathlib import Path

# Get project root
PROJECT_ROOT = Path(__file__).parent.parent
SKILLS_DIR = PROJECT_ROOT / "skills"

# Or use settings
settings = load_settings()
skills_dir = Path(settings.skills_dir).resolve()
```

#### 7. "Agent doesn't use tools"

**Symptoms:**

```
Agent responds without calling load_skill() tool
```

**Diagnosis:**

```python
# Check tool registration
from src.agent import skill_agent
print("Registered tools:", skill_agent.tools.keys())
```

**Solutions:**

- Ensure tools are decorated with `@agent.tool`
- Check system prompt mentions tools
- Verify tool docstrings are descriptive
- Use more explicit prompt: "You MUST use load_skill() when..."

#### 8. "Large skills consume too much context"

**Symptoms:**

```
Context window exceeded after loading 3-4 skills
```

**Solutions:**

```python
# Implement skill content summarization
def load_skill_summary(skill_name: str) -> str:
    """Load only essential parts of skill."""
    content = load_full_skill(skill_name)

    # Extract only "When to Use" and "Instructions" sections
    lines = content.split("\n")
    summary_sections = []
    include = False

    for line in lines:
        if line.startswith("## When to Use") or line.startswith("## Instructions"):
            include = True
        elif line.startswith("## ") and include:
            include = False

        if include:
            summary_sections.append(line)

    return "\n".join(summary_sections)
```

### Debug Mode

**Enable verbose logging:**

```python
import logging

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Add to agent
logger = logging.getLogger(__name__)

@agent.tool
async def load_skill(ctx, skill_name):
    logger.debug(f"Loading skill: {skill_name}")
    logger.debug(f"Available skills: {list(ctx.deps.skill_loader.skills.keys())}")

    result = await load_skill_impl(ctx, skill_name)
    logger.debug(f"Loaded {len(result)} characters")

    return result
```

### Health Check Script

```python
#!/usr/bin/env python3
"""Health check script for skill-based agent."""

import sys
from pathlib import Path
from src.settings import load_settings
from src.skill_loader import SkillLoader

def health_check() -> int:
    """Run comprehensive health check."""
    errors = []

    # 1. Check environment
    try:
        settings = load_settings()
        print("✓ Settings loaded successfully")
    except Exception as e:
        errors.append(f"✗ Settings error: {e}")
        return 1

    # 2. Check skills directory
    skills_dir = Path(settings.skills_dir)
    if not skills_dir.exists():
        errors.append(f"✗ Skills directory not found: {skills_dir}")
    else:
        print(f"✓ Skills directory exists: {skills_dir}")

    # 3. Check skill discovery
    try:
        loader = SkillLoader(skills_dir)
        skills = loader.discover_skills()
        print(f"✓ Discovered {len(skills)} skills:")
        for skill in skills:
            print(f"  - {skill.name}: {skill.description[:50]}...")
    except Exception as e:
        errors.append(f"✗ Skill discovery error: {e}")

    # 4. Check API key
    if not settings.llm_api_key or settings.llm_api_key.startswith("sk-xxx"):
        errors.append("✗ Invalid API key in .env")
    else:
        print("✓ API key configured")

    # Report
    if errors:
        print("\nErrors found:")
        for error in errors:
            print(error)
        return 1

    print("\n✓ All checks passed!")
    return 0

if __name__ == "__main__":
    sys.exit(health_check())
```

**Run health check:**

```bash
python health_check.py
```

---

## API Reference

### SkillLoader

```python
class SkillLoader:
    """Discovers and manages skills."""

    def __init__(self, skills_dir: Path) -> None:
        """
        Initialize skill loader.

        Args:
            skills_dir: Path to skills directory
        """

    def discover_skills(self) -> List[SkillMetadata]:
        """
        Scan skills directory and extract metadata.

        Returns:
            List of discovered skills with metadata
        """

    def get_skill_metadata_prompt(self) -> str:
        """
        Generate prompt section with skill metadata.

        Returns:
            Formatted string with all skill metadata for system prompt
        """
```

### SkillMetadata

```python
class SkillMetadata(BaseModel):
    """Validated skill metadata from YAML frontmatter."""

    name: str  # Skill identifier (alphanumeric, _, -)
    description: str  # Brief description (10-500 chars)
    version: str  # Semantic version (e.g., "1.0.0")
    author: str  # Optional author name
    skill_path: Path  # Absolute path to skill directory
```

### Skill Tools

```python
async def load_skill(
    ctx: RunContext[AgentDependencies],
    skill_name: str
) -> str:
    """
    Load full instructions for a skill (Level 2).

    Args:
        ctx: Agent runtime context
        skill_name: Name of skill to load

    Returns:
        Full SKILL.md content (without frontmatter)

    Raises:
        ValueError: If skill not found
    """

async def read_skill_file(
    ctx: RunContext[AgentDependencies],
    skill_name: str,
    file_path: str
) -> str:
    """
    Read a file from skill's directory (Level 3).

    Security: Validates path is within skill directory.

    Args:
        ctx: Agent runtime context
        skill_name: Name of skill
        file_path: Path relative to skill directory

    Returns:
        File contents

    Raises:
        ValueError: If skill not found
        SecurityError: If path escapes skill directory
        FileNotFoundError: If file doesn't exist
    """

async def list_skill_files(
    ctx: RunContext[AgentDependencies],
    skill_name: str,
    directory: str = ""
) -> str:
    """
    List files in skill directory.

    Args:
        ctx: Agent runtime context
        skill_name: Name of skill
        directory: Optional subdirectory

    Returns:
        Formatted list of files
    """
```

### Settings

```python
class Settings(BaseSettings):
    """Application configuration."""

    # LLM Configuration
    llm_api_key: str  # Required
    llm_model: str = "anthropic/claude-sonnet-4.5"
    llm_provider: str = "openrouter"
    llm_base_url: str = "https://openrouter.ai/api/v1"

    # Skills
    skills_dir: Path = Path("skills")

    # Application
    app_env: str = "development"
    log_level: str = "INFO"

def load_settings() -> Settings:
    """
    Load and validate settings from environment.

    Returns:
        Validated settings instance

    Raises:
        ValidationError: If configuration invalid
    """
```

---

## Performance Considerations

### Context Window Efficiency

**Traditional Approach (No Progressive Disclosure):**

```
System Prompt: 50K tokens (all skills fully loaded)
Context Window: Fills rapidly with skill content
Usable Space: Limited
```

**Progressive Disclosure Approach:**

```
System Prompt: ~5K tokens (metadata only)
Level 2 (on-demand): +2K tokens per skill
Level 3 (on-demand): +1-5K tokens per resource
Context Window: Efficient, scales to 100+ skills
```

### Caching Strategy

```python
from functools import lru_cache

class SkillLoader:
    @lru_cache(maxsize=32)
    def load_skill_content(self, skill_name: str) -> str:
        """Cache skill content to avoid repeated disk reads."""
        skill = self.skills[skill_name]
        skill_md = skill.skill_path / "SKILL.md"
        return skill_md.read_text()
```

### Parallel Skill Discovery

```python
from concurrent.futures import ThreadPoolExecutor

class SkillLoader:
    def discover_skills(self) -> List[SkillMetadata]:
        """Discover skills in parallel for faster startup."""
        skill_dirs = [d for d in self.skills_dir.iterdir() if d.is_dir()]

        with ThreadPoolExecutor(max_workers=10) as executor:
            skills = list(executor.map(self._parse_skill_metadata, skill_dirs))

        return [s for s in skills if s is not None]
```

---

## Security Best Practices

### 1. Path Traversal Prevention

**Always validate file paths:**

```python
def validate_path(skill_path: Path, file_path: str) -> Path:
    """Validate file path is within skill directory."""
    target = (skill_path / file_path).resolve()

    try:
        target.relative_to(skill_path.resolve())
    except ValueError:
        raise SecurityError(f"Path traversal detected: {file_path}")

    return target
```

### 2. File Size Limits

```python
MAX_FILE_SIZE = 1024 * 1024  # 1MB

def read_file_safely(file_path: Path) -> str:
    """Read file with size limit."""
    size = file_path.stat().st_size

    if size > MAX_FILE_SIZE:
        raise ValueError(f"File too large: {size} bytes (max: {MAX_FILE_SIZE})")

    return file_path.read_text()
```

### 3. Input Sanitization

```python
from pydantic import field_validator

class SkillMetadata(BaseModel):
    name: str

    @field_validator("name")
    @classmethod
    def sanitize_name(cls, v: str) -> str:
        """Ensure skill name is safe."""
        # Allow alphanumeric, underscore, hyphen only
        if not all(c.isalnum() or c in "_-" for c in v):
            raise ValueError("Invalid characters in skill name")

        # Prevent reserved names
        if v in {"system", "admin", "root"}:
            raise ValueError("Reserved skill name")

        return v
```

---

## Contributing New Skills

### Skill Submission Checklist

- [ ] SKILL.md has valid YAML frontmatter
- [ ] Description is clear and concise (1-2 sentences)
- [ ] "When to Use" section lists 3+ scenarios
- [ ] Instructions are step-by-step and actionable
- [ ] Examples show realistic user interactions
- [ ] Resources are referenced but not duplicated
- [ ] No security vulnerabilities (path traversal, injection)
- [ ] File size < 100KB (unless justified)
- [ ] Tested with at least 3 example queries
- [ ] No external dependencies without documentation

### Skill Quality Guidelines

**Good Skill Description:**

```yaml
description: Perform code reviews focusing on security, performance, and best practices
```

**Bad Skill Description:**

```yaml
description: Code stuff  # Too vague
description: Performs comprehensive enterprise-grade code review with AI-powered static analysis, security scanning, performance profiling, and best practice recommendations  # Too long
```

**Good Instructions:**

```markdown
## Instructions

1. Load the code to review
2. Check security issues using `references/security_checklist.md`
3. Check performance using `references/performance_patterns.md`
4. Provide actionable feedback
```

**Bad Instructions:**

```markdown
## Instructions

Review the code thoroughly and provide excellent feedback.
```

---

## Appendix: File Size Reference

| Component              | Typical Size     | Maximum Recommended |
| ---------------------- | ---------------- | ------------------- |
| SKILL.md (frontmatter) | 100 bytes        | 500 bytes           |
| SKILL.md (body)        | 2-5 KB           | 20 KB               |
| Reference file         | 5-10 KB          | 100 KB              |
| Script file            | 1-5 KB           | 50 KB               |
| Asset/template         | 500 bytes - 5 KB | 20 KB               |

**Total skill size:** Typically 10-30 KB, max recommended 200 KB

---

## Quick Command Reference

```bash
# Setup
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Run
python -m src.cli                    # Interactive CLI
python -m src.agent                  # Direct agent
python health_check.py               # Health check

# Test
pytest tests/ -v                     # All tests
pytest tests/test_skill_loader.py    # Specific test
pytest -k "test_load_skill"          # Pattern match

# Debug
python -m pdb -m src.cli             # Interactive debugger
python -c "from src.skill_loader import SkillLoader; SkillLoader(Path('skills')).discover_skills()"

# Skill Development
mkdir -p skills/my_skill/{references,scripts,assets}
vim skills/my_skill/SKILL.md
python -m src.cli                    # Test new skill
```

---

## Additional Resources

- **PRD**: `.claude/PRD.md` - Complete product requirements
- **CLAUDE.md**: Project-specific development instructions
- **Examples**: `examples/` - Production MongoDB RAG agent reference
- **Pydantic AI Docs**: https://ai.pydantic.dev/
- **OpenRouter Docs**: https://openrouter.ai/docs

---

**Version:** 1.0.0
**Last Updated:** 2025-02-15
**Maintained By:** Workshop Team
