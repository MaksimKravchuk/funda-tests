"""Shared base pytest configuration and fixtures across all test suites."""

from pathlib import Path

import allure
import pytest

from helpers.config import Settings
from helpers.logging import configure_logging
from helpers.redact import redact_allure_results


def pytest_configure(config: pytest.Config) -> None:
    """Initialize logging once per pytest process."""
    del config
    configure_logging(Settings().log_level)


@pytest.hookimpl(trylast=True)
def pytest_sessionfinish(session: pytest.Session) -> None:
    """Strip the token from Allure results once all workers are done."""
    if hasattr(session.config, "workerinput"):
        return
    if directory := session.config.getoption("--alluredir"):
        redact_allure_results(Path(directory))


@pytest.fixture(scope="session")
def settings() -> Settings:
    """Provide typed framework settings for the test session."""
    with allure.step("Load settings"):
        return Settings()
