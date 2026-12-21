---
type: rules
title: Tests (tests/)
description: Patterns and anti-patterns for pytest fixtures, E2E suites, and API placeholders.
scope: tests/
tags: [tests, pytest, playwright, smoke, allure]
---

# `tests/` — Test Suites & Fixtures

## What Lives Here

- [conftest.py](conftest.py) — Base shared pytest hooks (logging) and session `settings` fixture across all suites.
- `e2e/` — End-to-end UI tests and [e2e/conftest.py](e2e/conftest.py) (Playwright `browser_context_args` with `FUNDA_USER_AGENT`, locale, viewport; `page` timeouts and Allure failure attachments; `block_agent_requests`).
- `api/` — Placeholder package for future API test suites.

## Patterns (Do)

- Own all assertions here: use Playwright `expect(...)` for auto-retrying UI assertions and plain `assert` for Python values.
- Put every `expect(...)` inside `with allure.step("Check: <what is checked>")`; group checks of the same thing in one step. Enforced by `funda-lint` (`EXPECT_IN_CHECK_STEP`).
- Wrap test preparation in `with allure.step("Setup: ...")` and fixture bodies in `with allure.step(...)`. Page Object actions already are steps, so don't wrap them again.
- Never put `FUNDA_USER_AGENT` in a step title.
- Drive Funda interactions through Page Objects from `pages/` rather than scattering raw locators in test files.
- Keep five suites, one file each, without `smoke`/`regression` markers: all tests always run. Agree on new tests with the owner first.
- Annotate suites cleanly with Allure (`@allure.feature`, `@allure.story`, `@allure.title`).
- Use the `block_agent_requests` fixture in every test that opens a contact or viewing request form.
- Compare live pages with each other instead of asserting fixed listings, prices, or counts.
- Keep every test isolated, deterministic, and safe under parallel execution (`pytest -n auto`).

## Anti-Patterns (Don't)

- **No `time.sleep`, `asyncio.sleep`, or `wait_for_timeout`** — enforced by `funda-lint` (`NO_SLEEP`).
- **Never submit real contact or viewing requests** to Real Estate Agents.
- Do not hardcode selectors directly inside tests when a Page Object should own them.
- Do not share mutable state across tests or rely on test execution order.
- Do not attach Playwright traces to Allure: they contain `FUNDA_USER_AGENT` in every request header.
- Do not hardcode, print, or attach `FUNDA_USER_AGENT` in tests or Allure attachments.

## Verification

```bash
uv run ruff check tests
uv run basedpyright tests
uv run funda-lint tests
uv run pytest --collect-only
```
