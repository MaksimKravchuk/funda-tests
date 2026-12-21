# funda-tests

Five automated smoke test suites for [Funda](https://www.funda.nl), built with **Python**, **Playwright**, **pytest**, and **Allure**.

**Latest Allure Report:** [maksimkravchuk.github.io/funda-tests](https://maksimkravchuk.github.io/funda-tests/)

> **Safety notice:**
> - **Never commit or publish** the robot-detection bypass User-Agent token. Store it only in your local gitignored `.env` file or in GitHub Actions Secrets (`FUNDA_USER_AGENT`).
> - Tests must **never** submit real contact or viewing requests to Real Estate Agents.

## Test Suites

Each suite covers a step that would justify stopping a release if it broke. All tests are read-only.

| Suite | What it proves | Tests |
|---|---|---|
| [Search](tests/e2e/test_search.py) | Buy and rent search from the homepage; all rental quick filters together end up in the URL and results | 3 |
| [Listing detail](tests/e2e/test_listing_detail.py) | A result opens the right listing with price, description and surface area; the photo gallery loads real images | 3 |
| [Contact agent](tests/e2e/test_contact_agent.py) | Contact and viewing request forms open for the right listing; e-mail validation works. **Never submitted** | 3 |
| [Find an agent](tests/e2e/test_agents.py) | Buying and selling agents can be found by area; an agent profile opens | 3 |
| [Account access](tests/e2e/test_account.py) | The login form opens; Favorieten asks anonymous visitors to log in | 2 |

That is 14 smoke tests. The other 12 pairwise combinations of the rental filters (13 cases instead of 486) are marked `regression` and run on demand: `uv run pytest -m regression -n auto`.

**How real agents are protected:** `ContactAgentPage` has no submit action, and the `block_agent_requests` fixture aborts every non-GET request sent from the contact form.

## Stack & Design Choices

- **Python 3.15 + `uv`**: Fast, deterministic dependency resolution via `uv.lock`.
- **Playwright + `pytest-playwright`**: Reliable auto-waiting browser automation with built-in `--browser`, `--headed`, and tracing options.
- **Page Object Model (`pages/`)**: Thin page objects that expose actions/state and raise explicit exceptions on invalid states; all `assert` / `expect` calls belong strictly in tests.
- **Test & Domain Models (`models/`)**: Pydantic `BaseModel` entities for structured test data (e.g. test users, search criteria) with strict typing, `SecretStr` masking, and ready-to-use JSON serialization for future API calls.
- **Scalability (`pytest-xdist`)**: Tests share no state and run in parallel (`-n auto`). To stay within ~200 tests, filter combinations are covered pairwise and only one suite goes through the homepage search; the others start from a URL.
- **Allure (`allure-pytest`)**: Enabled by default via `pyproject.toml`; automatically attaches failure screenshots and URLs.
- **Loguru**: Clean, env-configurable logging (`LOG_LEVEL`).
- **Quality gates**: `ruff`, `basedpyright`, and custom AST/secret rules (`funda-lint`: no `sleep`/`wait_for_timeout`, no `assert`/`expect` in page objects, no hardcoded `FUNDA_USER_AGENT` or staged `.env` files) enforced in CI and via `.githooks/pre-commit`.
- **Container-first execution**: Official `mcr.microsoft.com/playwright/python` image matched to the locked Playwright version for consistent local and GitHub Actions runs.

## Project Structure

```text
.
├── .agents/skills/
│   └── continual-learning/
│       └── SKILL.md           # Session memory & pattern-distillation skill
├── .github/workflows/ci.yml   # Quality checks + containerized smoke run + Allure artifacts
├── pages/
│   ├── AGENTS.md              # OKF rules: locator priority, no assert/expect/sleep
│   ├── base.py                # BasePage: navigation and hydration wait
│   ├── home.py                # HomePage (location search)
│   ├── search_results.py      # SearchResultsPage (listings, heading, quick filters)
│   ├── listing_detail.py      # ListingDetailPage (key facts, gallery, contact links)
│   ├── contact_agent.py       # ContactAgentPage (form fields; no submit action)
│   ├── agents.py              # AgentSearchPage, AgentResultsPage, AgentProfilePage
│   └── account.py             # LoginPage, FavouritesPage
├── models/
│   ├── AGENTS.md              # OKF rules: Pydantic test/domain models, JSON-ready, SecretStr
│   └── search.py              # Listing types, agent services, rental search criteria
├── helpers/
│   ├── AGENTS.md              # OKF rules: typed config, logging, lint, secret handling
│   ├── config.py              # Pydantic Settings (masks FUNDA_USER_AGENT via SecretStr)
│   ├── lint.py                # Custom AST linter (NO_SLEEP, NO_ASSERT_IN_POM, NO_EXPECT_IN_POM)
│   ├── logging.py             # Loguru configuration
│   ├── pairwise.py            # Pairwise (2-way) case generator
│   └── redact.py              # Strips the token from logs and Allure results
├── tests/
│   ├── AGENTS.md              # OKF rules: assertions, POM usage, parallel smoke suites
│   ├── conftest.py            # Base shared config (logging, session settings)
│   ├── e2e/                   # End-to-end UI tests + Playwright context conftest
│   └── api/                   # API test suites (placeholder)
├── AGENTS.md                  # OKF root index, commands, and global rules
├── allurerc.json              # Allure Report 3 configuration
├── Dockerfile
├── pyproject.toml
└── .env.example
```

## Setup

### 1. Configure environment & git hook

```bash
cp .env.example .env
# Edit .env and set FUNDA_USER_AGENT locally (.env is gitignored)

# Enable the pre-commit hook to block accidental commits of .env or FUNDA_USER_AGENT
git config core.hooksPath .githooks
```

### 2. Run locally with `uv`

```bash
uv sync
uv run playwright install chromium

# Verify test collection offline
uv run pytest --collect-only

# Run smoke tests in parallel
uv run pytest -m smoke -n auto

# Inspect Allure 3 report locally
npx allure@3 serve allure-results
```

### 3. Run in Docker

```bash
docker build -t funda-tests .

docker run --rm --ipc=host \
  --env-file .env \
  -v "$(pwd)/allure-results:/app/allure-results" \
  funda-tests -m smoke -n auto
```

### 4. Linters & Type Checking

```bash
uv run ruff check .
uv run ruff format --check .
uv run basedpyright
uv run funda-lint
```

## CI/CD (GitHub Actions)

Configure the `FUNDA_USER_AGENT` secret under **Repository Settings → Secrets and variables → Actions**.

The [CI workflow](.github/workflows/ci.yml) runs:
1. `quality`: `ruff check`, `ruff format --check`, `basedpyright`, `funda-lint`, and `pytest --collect-only`.
2. `container-tests`: Builds the Docker image, executes tests inside the container, builds an **Allure Report 3** ([allurerc.json](allurerc.json)) with cached run history, posts PR/check summaries via `allure-framework/allure-action`, and uploads report artifacts.
3. `deploy-pages`: Publishes the latest Allure 3 HTML report from `main` to GitHub Pages: `https://maksimkravchuk.github.io/funda-tests/`.

## Trade-offs & Limitations

- **GitHub Pages report publishing (`main` only):** GitHub Pages deploys a single static site from `main` (plus `workflow_dispatch`). Rather than adding brittle `gh-pages` branch hacks to host and clean up per-PR report subdirectories, PRs receive an inline summary comment from `allure-framework/allure-action` (keeping the demo link to the live Allure 3 UI) and attach that PR's full `allure-report` as a workflow artifact. In a production setup, this would be replaced by a dedicated test reporting platform such as **Allure TestOps** / **Allure Service** or object storage (S3/GCS) with per-run paths and TTL retention.

- **Tests run against live production data:** listings change constantly, so tests compare pages with each other (e.g. the address in the results and on the listing) instead of using fixed values. Counts and specific listings are never asserted.
- **Rental filters check the URL, not every listing:** a filter that reaches the URL but is ignored by the backend would not be caught.
- **No Playwright traces in reports:** a trace records every API call with its headers, so it contains the token many times, and the report is public. Tracing is therefore off, in CI too. To debug a failure, run locally with `--tracing retain-on-failure` and do not share the resulting `test-results/` folder.
- **Third-party requests are blocked:** only Funda's own hosts are allowed. Otherwise Google and others would receive the secret User-Agent and test traffic would end up in analytics. This also blocks the cookie banner, which reloads the page at a random moment. Problems caused by third-party scripts, and the banner itself, are therefore not tested.
- **Not covered:** logging in, saving favourites (both need a test account), sorting, pagination, map view, mobile and browsers other than Chromium.
- **The token in public reports:** pytest tracebacks print fixture values, so a browser start-up failure could have exposed `FUNDA_USER_AGENT` in the public Allure report. The value now hides itself in tracebacks, [helpers/redact.py](helpers/redact.py) strips it from logs and Allure results, and CI deletes the results and fails if the token is still found in them.

## AI Usage Disclosure

AI coding agents (Gemini and Claude) wrote most of the code in this repository, including the tests.

- **Decided by me:** the stack (Python, Playwright, Allure, `uv`, Docker, GitHub Actions), the flat Page Object structure, the custom lint rules (no sleeps, no assertions in page objects), locator priority, secret scanning, testing rent and buy separately, and pairwise coverage of the rental filters.
- **Done by AI:** implementing the framework, CI and page objects; finding locators on the live site; choosing the scenarios of the listing, contact, agent and account suites; reviewing the code and fixing the issues found; most of this documentation.
- **Why:** to spend the time on architecture and rules instead of boilerplate.
