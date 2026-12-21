---
name: continual-learning
description: >-
  Cursor-style continual learning loop that distills durable user preferences,
  corrections, patterns, and anti-patterns from the current coding session into
  this repository's OKF-structured AGENTS.md files. Use when the user asks to
  remember a preference, capture lessons learned, run continual learning, or
  wrap up a session after architectural decisions or corrections.
---

# Continual Learning

Turn high-signal lessons from the current session into durable, concise memory in this repository's scoped OKF `AGENTS.md` files instead of repeating instructions across sessions.

## What to Capture (High-Signal Only)

Extract only facts that will still matter in future sessions:

1. **User Corrections**: Explicit feedback where the user rejected an approach, layout, library, or naming convention.
2. **Working Patterns**: Locator strategies, Playwright idioms, fixture patterns, or Funda-specific quirks that proved reliable.
3. **Anti-Patterns**: Failure modes, flaky patterns, or forbidden practices discovered during development or review.
4. **Workspace Facts**: Stable commands, CI constraints, or directory conventions.

Skip transient task details, one-off typos, speculative advice, and anything already documented verbatim.

## Where to Write (OKF Routing)

Always place each distilled rule into the narrowest applicable `AGENTS.md`:

| Scope | Target File |
| :--- | :--- |
| Page Objects, locators, UI actions, POM error handling | `pages/AGENTS.md` |
| Pydantic test data & domain models | `models/AGENTS.md` |
| Config, logging, custom lint rules, shared utilities | `helpers/AGENTS.md` |
| Pytest fixtures, assertions, Allure usage, smoke suites | `tests/AGENTS.md` |
| Repo-wide layout, commands, dependencies, CI, global preferences | `AGENTS.md` |

## Procedure

1. **Read existing files first**: Read the target `AGENTS.md` file(s) before editing so you never duplicate or contradict existing rules.
2. **Distill to concise bullets**: Write each learning as a single plain, imperative bullet under the right section (`Patterns (Do)`, `Anti-Patterns (Don't)`, or `Learned Preferences`).
3. **Preserve OKF structure**:
   - Keep valid YAML frontmatter (`okf_version` on root `AGENTS.md`, `type`, `title`, `description`, `scope`/`tags` on scoped files).
   - If you add a new scoped `AGENTS.md` in a new directory, add its relative path to `entries` and the directory index in root `AGENTS.md`.
4. **Deduplicate and prune**:
   - Merge overlapping bullets instead of appending near-duplicates.
   - Remove or update stale rules that no longer match the codebase (avoid context rot).
5. **Enforce when possible**: If a new anti-pattern is mechanically checkable (like sleeps or POM assertions), suggest or add a rule to `helpers/lint.py` rather than relying on prose alone.
6. **Secret & Safety Gate**: Never write `FUNDA_USER_AGENT`, tokens, credentials, or raw chat transcripts into any `AGENTS.md` file.
7. **Report concisely**: Summarize what was added, updated, or pruned per file.
