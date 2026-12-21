"""Shared base pytest configuration and fixtures across all test suites."""

import pytest

from helpers.config import Settings
from helpers.logging import configure_logging


def pytest_configure(config: pytest.Config) -> None:
    """Initialize logging once per pytest process."""
    del config
    configure_logging(Settings().log_level)


@pytest.fixture(scope="session")
def settings() -> Settings:
    """Provide typed framework settings for the test session."""
    return Settings()
