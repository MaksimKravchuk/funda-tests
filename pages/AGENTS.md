---
type: rules
title: Page Objects (pages/)
description: Patterns, locator priority, error handling, and anti-patterns for Playwright Page Objects.
scope: pages/
tags: [pom, playwright, locators, funda]
---

# `pages/` — Page Object Model

## What Lives Here

Page Objects encapsulating Funda UI locators, navigation, and user actions, inheriting from [BasePage](base.py).

## Patterns (Do)

- **Locator priority (strict order):**
  1. `get_by_test_id(...)` (`data-test-id` / `data-testid`) whenever available.
  2. `get_by_role(...)` with accessible name as the primary semantic fallback.
  3. Other semantic locators (`get_by_label`, `get_by_placeholder`, `get_by_text`).
  4. CSS or XPath selectors only as a last resort when no test ID or semantic role exists.
- Inherit from `BasePage` and define a clear relative `path: ClassVar[str]`.
- Wrap the body of every method that does something on the page (open, click, type, wait, read) in `with allure.step(...)`. Locator getters need no step. Enforced by `funda-lint` (`STEP_IN_POM`).
- Raise explicit exceptions (`ValueError`, `RuntimeError`, etc.) when preconditions fail or expected UI state is invalid/missing.
- Return domain data, state values, locators (for test-side `expect`), or the next Page Object.
- Call `self.wait_until_interactive()` before the first button click or input on a freshly loaded page: Funda ignores both until Nuxt has hydrated, even after `load`. Plain links (`<a href>`) work without it.
- Rely on Playwright's built-in auto-waiting (`locator.wait_for(...)`, actionability checks).

## Anti-Patterns (Don't)

- **No `assert` statements** — enforced by `funda-lint` (`NO_ASSERT_IN_POM`). Raise explicit errors instead.
- **No Playwright `expect(...)` imports or calls** — enforced by `funda-lint` (`NO_EXPECT_IN_POM`). All assertions belong in `tests/`.
- **No `time.sleep`, `asyncio.sleep`, or `wait_for_timeout`** — enforced by `funda-lint` (`NO_SLEEP`).
- Do not wrap every trivial Playwright method in meaningless one-line pass-through helpers.
- Do not trigger real contact or viewing request submissions to Real Estate Agents.

## Verification

```bash
uv run ruff check pages
uv run basedpyright pages
uv run funda-lint pages
```
