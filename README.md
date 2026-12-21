# funda-tests

Automated smoke test framework for [Funda](https://www.funda.nl), built with **Python**, **Playwright**, **pytest**, and **Allure**.

**Latest Allure Report:** [maksimkravchuk.github.io/funda-tests](https://maksimkravchuk.github.io/funda-tests/)

> **Safety notice:**
> - **Never commit or publish** the robot-detection bypass User-Agent token. Store it only in your local gitignored `.env` file or in GitHub Actions Secrets (`FUNDA_USER_AGENT`).
> - Tests must **never** submit real contact or viewing requests to Real Estate Agents.

## Stack & Design Choices

- **Python 3.15 + `uv`**: Fast, deterministic dependency resolution via `uv.lock`.
- **Playwright + `pytest-playwright`**: Reliable auto-waiting browser automation with built-in `--browser`, `--headed`, and tracing options.
- **Page Object Model (`pages/`)**: Thin page objects that expose actions/state and raise explicit exceptions on invalid states; all `assert` / `expect` calls belong strictly in tests.
- **Test & Domain Models (`models/`)**: Pydantic `BaseModel` entities for structured test data (e.g. test users, search criteria) with strict typing, `SecretStr` masking, and ready-to-use JSON serialization for future API calls.
- **Scalability (`pytest-xdist`)**: Ready for parallel execution (`-n auto`) as the suite grows toward ~200 tests.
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
│   └── base.py                # BasePage POM foundation
├── models/
│   └── AGENTS.md              # OKF rules: Pydantic test/domain models, JSON-ready, SecretStr
├── helpers/
│   ├── AGENTS.md              # OKF rules: typed config, logging, lint, secret handling
│   ├── config.py              # Pydantic Settings (masks FUNDA_USER_AGENT via SecretStr)
│   ├── lint.py                # Custom AST linter (NO_SLEEP, NO_ASSERT_IN_POM, NO_EXPECT_IN_POM)
│   └── logging.py             # Loguru configuration
├── tests/
│   ├── AGENTS.md              # OKF rules: assertions, POM usage, parallel smoke suites
│   ├── conftest.py            # Session context config (UA, locale, viewport) & Allure failure hooks
│   ├── test_framework.py      # Offline framework & secret-guard self-checks
│   ├── test_lint.py           # Unit tests for custom AST lint rules
│   └── smoke/                 # Smoke test suites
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

# Run offline framework checks
uv run pytest -m "not smoke"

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
1. `quality`: `ruff check`, `ruff format --check`, `basedpyright`, `funda-lint`, and offline self-checks.
2. `container-tests`: Builds the Docker image, executes tests inside the container, builds an **Allure Report 3** ([allurerc.json](allurerc.json)) with cached run history, posts PR/check summaries via `allure-framework/allure-action`, and uploads report artifacts.
3. `deploy-pages`: Publishes the latest Allure 3 HTML report from `main` to GitHub Pages: `https://maksimkravchuk.github.io/funda-tests/`.

## Trade-offs & Limitations

- **GitHub Pages report publishing (`main` only):** GitHub Pages deploys a single static site from `main` (plus `workflow_dispatch`). Rather than adding brittle `gh-pages` branch hacks to host and clean up per-PR report subdirectories, PRs receive an inline summary comment from `allure-framework/allure-action` (keeping the demo link to the live Allure 3 UI) and attach that PR's full `allure-report` as a workflow artifact. In a production setup, this would be replaced by a dedicated test reporting platform such as **Allure TestOps** / **Allure Service** or object storage (S3/GCS) with per-run paths and TTL retention.

## AI Usage Disclosure

<!-- Update before submission to accurately reflect final usage -->
AI assistance was used to scaffold the initial framework boilerplate (`pyproject.toml`, `Dockerfile`, GitHub Actions workflow, base fixtures, and tooling configuration) according to our architectural specifications. All design choices, test scenarios, and code were reviewed and adapted manually.
