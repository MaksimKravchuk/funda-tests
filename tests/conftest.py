"""Shared base pytest configuration and fixtures across all test suites."""

from pathlib import Path

import pytest

from helpers.config import Settings
from helpers.logging import configure_logging
from helpers.redact import redact_files


def pytest_configure(config: pytest.Config) -> None:
    """Initialize logging once per pytest process."""
    del config
    configure_logging(Settings().log_level)


@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session: pytest.Session) -> None:
    """Strip the token from Allure results and Playwright traces once all workers are done."""
    if hasattr(session.config, "workerinput"):
        return
    for option in ("--alluredir", "--output"):
        if directory := session.config.getoption(option):
            redact_files(Path(directory))


@pytest.fixture(scope="session")
def settings() -> Settings:
    """Provide typed framework settings for the test session."""
    return Settings()
