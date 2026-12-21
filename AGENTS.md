---
okf_version: "0.3"
type: index
title: Funda Test Framework Knowledge Base
description: Root agent instructions, verification commands, repo-wide rules, and directory index for funda-tests.
tags: [funda, playwright, pytest, python, qa-framework]
entries:
  - pages/AGENTS.md
  - models/AGENTS.md
  - helpers/AGENTS.md
  - tests/AGENTS.md
  - .agents/skills/continual-learning/SKILL.md
---

# Funda Test Framework (`funda-tests`)

## Commands (Run Before Finishing Any Change)

```bash
uv run ruff check .
uv run ruff format --check .
uv run basedpyright
uv run funda-lint
uv run pytest -m "not smoke"
```

Run smoke tests (requires `FUNDA_USER_AGENT` in `.env` or environment):

```bash
uv run pytest -m smoke -n auto
```

## Directory Index (OKF)

Consult the scoped `AGENTS.md` before editing files in a directory:

- [pages/AGENTS.md](pages/AGENTS.md) — Page Object Model patterns, locator priority, and forbidden assertions.
- [models/AGENTS.md](models/AGENTS.md) — Pydantic test data and domain models (immutable, JSON-ready, `SecretStr` for credentials).
- [helpers/AGENTS.md](helpers/AGENTS.md) — Config, logging, custom AST linter, and shared utilities.
- [tests/AGENTS.md](tests/AGENTS.md) — Pytest fixtures, Allure reporting, smoke suites, and parallel safety.
- [.agents/skills/continual-learning/SKILL.md](.agents/skills/continual-learning/SKILL.md) — Skill for distilling durable session learnings into these OKF files.

## Patterns (Do)

- Keep the repository layout flat at root: `pages/`, `models/`, `helpers/`, `tests/`.
- Manage dependencies strictly via `uv` (`pyproject.toml` + `uv.lock`) targeting Python `3.15`.
- Keep tests independent and `pytest-xdist` (`-n auto`) safe so the suite scales cleanly toward ~200 tests.
- Keep `Dockerfile` Playwright base image version aligned with `playwright` in `uv.lock`.
- Use `loguru` for logging and Allure (`allure-pytest`, enabled by default) for test reporting.

## Anti-Patterns (Don't)

- **Never commit, log, or print `FUNDA_USER_AGENT`.** It must live only in gitignored `.env` locally or GitHub Actions Secrets (`secrets.FUNDA_USER_AGENT`).
- **Never submit real contact or viewing requests** to Real Estate Agents in any test.
- **No sleeps anywhere**: `time.sleep`, `asyncio.sleep`, and `wait_for_timeout` are banned across `pages/`, `helpers/`, and `tests/` (enforced by `funda-lint`).
- Do not add `httpx` or API client dependencies unless an API call is explicitly required.
- Do not introduce unnecessary wrapper layers or extra root nesting (`src/funda/`).

## Learned Preferences

- Flat root structure (`pages/`, `models/`, `helpers/`, `tests/`) preferred over `src/` package nesting.
- Use `pydantic.BaseModel` in `models/` for structured test data and domain entities (validates eagerly, masks credentials via `SecretStr`, serializes cleanly to JSON for future API calls).
- Custom framework rules are enforced deterministically via `uv run funda-lint` in CI, not just documented.
- Use `main` as the default branch, target the latest stable Python (`3.15`), and keep GitHub Actions on their latest stable major tags.
