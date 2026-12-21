# Keep the Playwright image tag aligned with the playwright version in uv.lock.
FROM mcr.microsoft.com/playwright/python:v1.66.1-noble

COPY --from=ghcr.io/astral-sh/uv:0.13.0 /uv /uvx /usr/local/bin/

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY .python-version pyproject.toml uv.lock README.md ./
RUN uv sync --frozen --no-install-project --no-dev

COPY pages ./pages
COPY models ./models
COPY helpers ./helpers
COPY tests ./tests
RUN uv sync --frozen --no-dev

ENTRYPOINT ["uv", "run", "--no-sync", "pytest"]
CMD ["-n", "auto"]
