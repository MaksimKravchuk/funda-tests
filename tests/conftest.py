"""Shared pytest and Playwright fixtures with Allure failure attachments."""

from collections.abc import Generator
from typing import Any

import allure
import pytest
from loguru import logger
from playwright.sync_api import Page

from helpers.config import Settings
from helpers.logging import configure_logging

_PHASE_REPORTS_KEY = pytest.StashKey[dict[str, pytest.TestReport]]()


def pytest_configure(config: pytest.Config) -> None:
    """Initialize logging once per pytest process."""
    del config
    configure_logging(Settings().log_level)


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(
    item: pytest.Item,
    call: pytest.CallInfo[Any],
) -> Generator[None, Any]:
    """Store test phase outcomes on the item stash so fixtures can attach failure artifacts."""
    del call
    outcome = yield
    report: pytest.TestReport = outcome.get_result()
    item.stash.setdefault(_PHASE_REPORTS_KEY, {})[report.when] = report


@pytest.fixture(scope="session")
def settings() -> Settings:
    """Provide typed framework settings for the test session."""
    return Settings()


@pytest.fixture(scope="session")
def browser_context_args(
    browser_context_args: dict[str, Any],
    settings: Settings,
) -> dict[str, Any]:
    """Configure Playwright browser contexts with Funda's base URL, locale, viewport, and UA."""
    return {
        **browser_context_args,
        "base_url": browser_context_args.get("base_url") or settings.base_url,
        "user_agent": settings.require_user_agent(),
        "locale": settings.locale,
        "viewport": {
            "width": settings.viewport_width,
            "height": settings.viewport_height,
        },
    }


@pytest.fixture
def page(
    page: Page,
    settings: Settings,
    request: pytest.FixtureRequest,
) -> Generator[Page]:
    """Apply configured timeouts and attach failure screenshot + URL to Allure."""
    page.set_default_timeout(settings.timeout_ms)
    page.set_default_navigation_timeout(settings.timeout_ms)

    yield page

    reports = request.node.stash.get(_PHASE_REPORTS_KEY, {})
    failed = any(report.failed for report in reports.values())
    if failed and not page.is_closed():
        logger.warning("Test failed at URL: {}", page.url)
        allure.attach(
            page.url,
            name="Failure URL",
            attachment_type=allure.attachment_type.URI_LIST,
        )
        allure.attach(
            page.screenshot(full_page=True),
            name="Failure Screenshot",
            attachment_type=allure.attachment_type.PNG,
        )
