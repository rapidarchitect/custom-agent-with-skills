# Skill Authoring Guide

A concise, practical guide for creating production-quality skills for this agent. Put this file at `skills/<your_skill>/references/guide.md` and use it to document APIs, examples, constraints, and test cases the agent can load (Level 3 progressive disclosure).

---

## 1. Purpose ✅

This guide explains how to author a `SKILL.md`, structure supporting resources, write tests, and validate your skill so it integrates cleanly with the progressive-disclosure system used by this repository.

- Location: `skills/<skill-name>/`
- Required files: `SKILL.md`
- Optional folders: `references/`, `scripts/`, `assets/`

---

## 2. Required skill structure 🔧

Use this minimal directory layout:

```
skills/<skill-name>/
├── SKILL.md               # required (YAML frontmatter + body)
├── references/            # optional: guide.md, api_reference.md, examples
└── scripts/               # optional: helper scripts (not executed automatically)
```

Notes:

- Keep `SKILL.md` authoritative — the agent loads it for Level 2.
- `references/` files are loaded only on demand (Level 3).

---

## 3. `SKILL.md` — frontmatter & body (must-haves) 📄

Frontmatter (YAML) appears at the top and must contain at least `name` and `description`.

Example frontmatter + minimal body:

```markdown
---
name: my_skill
description: Short (1–2 sentence) summary used for discovery
version: 1.0.0
author: Your Name
---

# My Skill

Explain what the skill does, when to use it, and list operations.
```

Authoring rules:

- Keep the discovery `description` short (Level 1 shows this in-system prompt).
- Body should be explicit and deterministic — step-by-step agent behaviour is best.
- Avoid secrets, credentials, or personal data in `SKILL.md` or `references/`.

---

## 4. Progressive-disclosure guidance (Level 1 / 2 / 3) 📚

- Level 1 (metadata): `name` + one-line `description` — must be concise (<100 tokens).
- Level 2 (instructions): `SKILL.md` full body — write full, actionable instructions; examples and required steps.
- Level 3 (resources): `references/` files (API docs, examples, checklists). Keep these focused and linkable from `SKILL.md`.

Example: in `SKILL.md` include a `Resources` section that points to `references/api_reference.md` and `references/guide.md`.

---

## 5. Writing good instructions (practical tips) 💡

- Be prescriptive: prefer numbered steps (1., 2., 3.) over vague prose.
- Include input → process → output examples (use `Example` blocks).
- State constraints and failure modes: rate limits, expected HTTP error codes.
- Give prompt-level examples for the agent where needed (show exact queries or tool usage).
- Keep each operation atomic and testable.

Bad: "Call the API and return useful info."
Good: "1) Use the coordinates lookup API at /v1/places → 2) If multiple matches, choose the highest-population match → 3) Return temperature in °C and a one-line summary."

---

## 6. Reference files (what to include in `references/guide.md`) 📎

Your `guide.md` should include:

- Quick start code snippets (requests, expected responses)
- Edge cases & error-handling advice
- Example dialog(s) showing how the agent should behave
- Rate limits, authentication, and API input validation rules
- Minimal troubleshooting / common failure modes

Keep examples copy-paste ready and keep file size reasonable (<200 KB recommended).

---

## 7. Security & content rules ⚠️

- Never store API keys, passwords, or secrets in skill files.
- Validate any external URLs and warn about third-party privacy concerns.
- Assume `read_skill_file` is sandboxed — do not rely on executing arbitrary scripts from `scripts/`.
- If your skill handles user data, explicitly document privacy considerations and retention.

---

## 8. Tests & validation (required) ✅

Add unit tests under `tests/` covering:

- Discovery: `SkillLoader` finds your skill and parses frontmatter
- Tooling: `load_skill` returns the expected body (frontmatter stripped)
- Example behavior: deterministic outputs for given inputs (where possible)

Example pytest for loader (add to `tests/test_skill_loader.py` or a new file):

```python
def test_my_skill_discovered(tmp_path):
    skill_dir = tmp_path / "my_skill"
    skill_dir.mkdir()
    (skill_dir / "SKILL.md").write_text("""---\nname: my_skill\ndescription: A test skill\n---\n# My Skill\n""")

    loader = SkillLoader(tmp_path)
    skills = loader.discover_skills()
    assert any(s.name == "my_skill" for s in skills)
```

Run validation commands:

- Unit tests: `uv run pytest tests/test_skill_loader.py -v`
- Full validation: `uv run python -m scripts.validate_skills`

---

## 9. Linting & style ✨

- Follow repository conventions: type hints, short functions, and clear names.
- Run linter/formatter before PR: `uv run ruff .` / `uv run black .`
- Keep `SKILL.md` readable — separate examples from instructions.

---

## 10. Release checklist (PR-ready) 📋

- [ ] Unique `name` in frontmatter
- [ ] `description` is short and clear
- [ ] `SKILL.md` contains clear operations & examples
- [ ] `references/` contains API docs or usage examples (if needed)
- [ ] Tests added and passing
- [ ] `uv run python -m scripts.validate_skills` passes
- [ ] No secrets or credentials committed

---

## 11. Example `SKILL.md` snippet (reference)

```markdown
---
name: recipe_finder
description: Find recipes by ingredients, dietary restrictions, or cuisine.
version: 0.1.0
author: Your Name
---

# Recipe Finder

When to use: user provides ingredients or dietary constraints.

Available operations:

1. search_by_ingredients
2. filter_by_diet

Instructions:

1. Validate user-supplied ingredients (remove duplicates, normalize names)
2. Call external recipe API with normalized ingredients
3. Return top 3 recipes with title, ingredients, prep time, and one-sentence summary

Resources:

- `references/api_reference.md` - API endpoint and response schema
- `references/guide.md` - usage examples and prompt templates
```

---

## 12. Example content for this `guide.md` (how agent uses it)

- `load_skill_tool(ctx, "recipe_finder")` → returns `SKILL.md` body
- `read_skill_file_tool(ctx, "recipe_finder", "references/guide.md")` → returns this guide or the skill's guide content

---

## 13. Final tips — keep skills usable and verifiable 🧭

- Prefer explicit examples over vague guidelines.
- Document expected failure modes and how the agent should recover.
- Small, well-tested skills are easier to maintain and more likely to be used by the agent.

---

If you want, I can:

- add a complete sample `SKILL.md` for one of the existing skills, or
- run the skill validation script and add tests for a new skill template.
