---
type: rules
title: Test & Domain Models (models/)
description: Patterns and anti-patterns for Pydantic test data and domain models.
scope: models/
tags: [models, pydantic, test-data, json]
---

# `models/` — Test & Domain Models

## What Lives Here

Typed Pydantic models (`pydantic.BaseModel`) representing domain entities and structured test data (e.g. test users, search filters, listing summaries).

## Patterns (Do)

- Inherit from `pydantic.BaseModel` (`pydantic` is already installed) so models validate on construction and serialize cleanly to JSON (`model_dump(mode="json")` / `model_dump_json()`) for future API calls.
- Prefer immutable models (`model_config = ConfigDict(frozen=True)`) so shared test data stays safe under parallel `pytest -n auto` execution.
- Use `pydantic.SecretStr` for sensitive fields (e.g. test account passwords or tokens) and load real values from env / gitignored `.env` via `helpers/config.py`.
- Keep models pure data and validation logic so they can be shared across `pages/`, `tests/`, and future API helpers.

## Anti-Patterns (Don't)

- **No `time.sleep`, `asyncio.sleep`, or `wait_for_timeout`** — enforced by `funda-lint` (`NO_SLEEP`).
- Do not import Playwright (`Page`, `Locator`) or put UI actions inside `models/`.
- Never hardcode real credentials, passwords, or `FUNDA_USER_AGENT` in model defaults or static test data.
- Do not add speculative models before an actual test suite needs them.

## Verification

```bash
uv run ruff check models
uv run basedpyright models
uv run funda-lint models
```
