---
type: rules
title: Tests (tests/)
description: Patterns and anti-patterns for pytest fixtures, smoke suites, and offline framework checks.
scope: tests/
tags: [tests, pytest, playwright, smoke, allure]
---

# `tests/` — Test Suites & Fixtures

## What Lives Here

- [conftest.py](conftest.py) — Session browser context config (`FUNDA_USER_AGENT`, locale, viewport), `page` timeouts, and Allure failure attachments.
- `test_framework.py`, `test_lint.py` — Fast offline self-checks for framework infrastructure.
- `smoke/` — The 5 automated smoke test suites providing release confidence for Funda.

## Patterns (Do)

- Own all assertions here: use Playwright `expect(...)` for auto-retrying UI assertions and plain `assert` for Python values.
- Drive Funda interactions through Page Objects from `pages/` rather than scattering raw locators in test files.
- Mark live Funda smoke tests with `@pytest.mark.smoke` and annotate suites cleanly with Allure (`@allure.feature`, `@allure.story`, `@allure.title`).
- Keep every test isolated, deterministic, and safe under parallel execution (`pytest -n auto`).
- Keep offline infrastructure tests fast and independent of network or secrets (run via `pytest -m "not smoke"`).

## Anti-Patterns (Don't)

- **No `time.sleep`, `asyncio.sleep`, or `wait_for_timeout`** — enforced by `funda-lint` (`NO_SLEEP`).
- **Never submit real contact or viewing requests** to Real Estate Agents.
- Do not hardcode selectors directly inside tests when a Page Object should own them.
- Do not share mutable state across tests or rely on test execution order.
- Do not hardcode, print, or attach `FUNDA_USER_AGENT` in tests or Allure attachments.

## Verification

```bash
uv run ruff check tests
uv run basedpyright tests
uv run funda-lint tests
uv run pytest -m "not smoke"
```
