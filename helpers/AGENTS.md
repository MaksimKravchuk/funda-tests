---
type: rules
title: Helpers (helpers/)
description: Patterns and anti-patterns for shared framework utilities, config, logging, and custom lint rules.
scope: helpers/
tags: [helpers, config, logging, lint]
---

# `helpers/` — Shared Infrastructure

## What Lives Here

Cross-cutting framework utilities:
- [config.py](config.py) — Typed Pydantic settings and secret validation.
- [logging.py](logging.py) — Loguru configuration.
- [lint.py](lint.py) — Custom AST linter (`funda-lint`).

## Patterns (Do)

- Keep modules small, strictly typed (`basedpyright` clean with zero unnecessary `type: ignore`), and testable offline.
- Store secrets as `pydantic.SecretStr` and validate `FUNDA_USER_AGENT` format (`Funda Interviewee/<version> (<uuid>)`, non-nil UUID) in `require_user_agent()` without echoing the secret on error.
- Keep `funda-lint` secret scanning (`NO_HARDCODED_SECRET`, `NO_ENV_FILE`) and `.githooks/pre-commit` (`--staged`) working across all repository file types.
- Prefer Python stdlib or already-installed dependencies over adding new packages.
- Add offline unit tests in `tests/` whenever introducing non-trivial logic or a new lint rule.
- Log meaningful diagnostic events via `loguru.logger` (never raw secrets).

## Anti-Patterns (Don't)

- **No `time.sleep`, `asyncio.sleep`, or `wait_for_timeout`** — enforced by `funda-lint` (`NO_SLEEP`).
- Do not put Playwright DOM selectors or page interactions here (those belong in `pages/`).
- Do not log, serialize, or expose `FUNDA_USER_AGENT` or other credentials.
- Do not add speculative clients (e.g. `httpx`) or unused helper abstractions "for later".

## Verification

```bash
uv run ruff check helpers
uv run basedpyright helpers
uv run funda-lint helpers
uv run pytest -m "not smoke"
```
