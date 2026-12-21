# funda-tests

Five smoke test suites for [Funda](https://www.funda.nl) that answer one question: **can we release right now?**

Built with Python, Playwright, pytest and Allure.

## Run it

You need [uv](https://docs.astral.sh/uv/) (it installs Python for you) and the User-Agent from the assignment.

```bash
cp .env.example .env                     # then set FUNDA_USER_AGENT in .env
git config core.hooksPath .githooks      # blocks commits that contain the token

uv sync
uv run playwright install chromium
uv run pytest -n auto                    # 27 tests, under a minute
npx allure@3 serve allure-results        # open the report
```

Or in Docker, the same way CI does it:

```bash
docker build -t funda-tests .
docker run --rm --ipc=host --env-file .env funda-tests -n auto
```

Other useful commands:

```bash
uv run pytest tests/e2e/test_account.py --headed    # watch one suite in the browser
uv run ruff check . && uv run basedpyright && uv run funda-lint
```

**Two rules:** never commit or share the User-Agent, and never send a real request to an agent.

## What is tested

This is a test assignment, so its goal is to show how I build a test framework, not to cover all of Funda. The suites are examples of how the framework is used. A real test set should start from your risks, incidents and usage data, and I'm happy to talk through what I would test in your system.

The suites follow a visitor: find a home, look at it, contact the agent.

| Suite | Release is blocked when | Tests |
|---|---|---|
| [Search](tests/e2e/test_search.py) | Visitors can't find homes to buy or rent, or rental filters don't apply | 16 |
| [Listing detail](tests/e2e/test_listing_detail.py) | The wrong listing opens, or its price, description, surface area or photos are missing | 3 |
| [Contact agent](tests/e2e/test_contact_agent.py) | The contact or viewing form doesn't open for the right listing, or accepts a bad e-mail address | 3 |
| [Find an agent](tests/e2e/test_agents.py) | No agents are found for an area, or an agent's profile doesn't open | 3 |
| [Account access](tests/e2e/test_account.py) | The login form is missing, or Favorieten doesn't ask visitors to log in | 2 |

The rental filter combinations are chosen pairwise: 13 cases cover every pair of filter values instead of all 486 combinations.

**The contact form is never submitted.** Its page object has no submit action, and the `block_agent_requests` fixture stops the browser from sending anything but GET requests from that page.

## How to read the project

1. **[tests/e2e/](tests/e2e/)**: start here. One file per suite; tests hold all the assertions and no selectors.
2. **[pages/](pages/)**: page objects. They hold the selectors and user actions, and never assert.
3. **[tests/e2e/conftest.py](tests/e2e/conftest.py)**: browser setup: User-Agent, blocked hosts, screenshot on failure.
4. **[models/](models/)**: typed test data, such as rental search criteria.
5. **[helpers/](helpers/)**: settings, logging, token redaction, the pairwise generator and `funda-lint`.

`funda-lint` is a small custom linter that enforces the project rules: no sleeps, no assertions in page objects, every action and check is an Allure step, no token in the code. The `AGENTS.md` files describe the same rules for AI agents. [CI](.github/workflows/ci.yml) runs the linters and the smoke tests in Docker, and publishes the [Allure report](https://maksimkravchuk.github.io/funda-tests/) from `main`.

## Trade-offs and limitations

- **Live production data.** Listings change all the time, so tests compare pages with each other (the address in the results and on the listing) instead of expecting fixed values.
- **Property type and publication date are checked only in the URL.** Listing cards don't show them. Price, floor area and bedrooms are also checked on every card of the first results page, for one filter combination.
- **Contact requests are not tested end to end.** Whether a request reaches the agent can only be checked on a test environment.
- **Only Funda's own hosts are allowed.** Otherwise third parties such as Google would receive the secret User-Agent, and test visits would end up in analytics. This also blocks the cookie banner, which reloads the page mid-test. The banner and third-party scripts are therefore not tested.
- **No Playwright traces in reports.** A trace stores every API call with its headers, including the User-Agent, and the report is public. To debug locally, add `--tracing retain-on-failure` and don't share the `test-results/` folder.
- **Not covered:** logging in and saving favourites (both need a test account), sorting, pagination, the map, mobile, and browsers other than Chromium.

## AI Usage Disclosure

AI coding agents (Gemini and Claude) wrote most of the code in this repository, including the tests.

- **Decided by me:** the stack (Python, Playwright, Allure, `uv`, Docker, GitHub Actions), the flat Page Object structure, the custom lint rules (no sleeps, no assertions in page objects), locator priority, secret scanning, testing rent and buy separately, and pairwise coverage of the rental filters.
- **Done by AI:** implementing the framework, CI and page objects; finding locators on the live site; choosing the scenarios of the listing, contact, agent and account suites; reviewing the code and fixing the issues found; most of this documentation.
- **Why:** to spend the time on architecture and rules instead of boilerplate.
