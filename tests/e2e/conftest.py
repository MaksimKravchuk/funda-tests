"""End-to-end Playwright context configuration and Allure failure attachments."""

import re
from collections.abc import Generator
from typing import Any

import allure
import pytest
from loguru import logger
from playwright.sync_api import BrowserContext, Page, Route, expect

from helpers.config import Settings

_PHASE_REPORTS_KEY = pytest.StashKey[dict[str, pytest.TestReport]]()
_THIRD_PARTY_URL = re.compile(r"^https?://(?!([\w-]+\.)*(funda\.nl|funda\.io|fstatic\.nl)[:/])")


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
def browser_context_args(
    browser_context_args: dict[str, Any],
    settings: Settings,
) -> dict[str, Any]:
    """Configure Playwright contexts with Funda's base URL, User-Agent, locale, and viewport."""
    with allure.step("Configure the browser: base URL, User-Agent, locale, viewport"):
        return {
            **browser_context_args,
            "base_url": browser_context_args.get("base_url") or settings.base_url,
            "user_agent": settings.require_user_agent(),
            "locale": settings.locale,
            # Service workers can bypass context.route(), which block_agent_requests relies on.
            "service_workers": "block",
            "viewport": {
                "width": settings.viewport_width,
                "height": settings.viewport_height,
            },
        }


@pytest.fixture
def block_agent_requests(context: BrowserContext) -> None:
    """Abort everything but GETs from the contact form, so no request can reach a real agent."""

    def _guard(route: Route) -> None:
        request = route.request
        if request.method != "GET" and "/makelaar-contact" in request.frame.page.url:
            route.abort()
        else:
            route.fallback()

    with allure.step("Block requests to real agents"):
        context.route("**/*", _guard)


@pytest.fixture
def context(context: BrowserContext) -> BrowserContext:
    """Allow Funda's own hosts only.

    Third parties such as Google would receive the secret User-Agent, and the cookie banner
    reloads the page when answered, which wipes the test's input.
    """
    with allure.step("Block all hosts except Funda's own"):
        context.route(_THIRD_PARTY_URL, lambda route: route.abort())
    return context


@pytest.fixture
def page(
    page: Page,
    settings: Settings,
    request: pytest.FixtureRequest,
) -> Generator[Page]:
    """Apply configured timeouts and attach failure screenshot + URL to Allure."""
    with allure.step(f"Set timeouts to {settings.timeout_ms} ms"):
        page.set_default_timeout(settings.timeout_ms)
        page.set_default_navigation_timeout(settings.timeout_ms)
        expect.set_options(timeout=settings.timeout_ms)

    yield page

    reports = request.node.stash.get(_PHASE_REPORTS_KEY, {})
    failed = any(report.failed for report in reports.values())
    if failed and not page.is_closed():
        logger.warning("Test failed at URL: {}", page.url)
        with allure.step("Attach the URL and a screenshot of the failed page"):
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
