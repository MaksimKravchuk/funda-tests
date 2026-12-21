"""Base Page Object over Playwright's Page."""

from typing import ClassVar, Self

import allure
from loguru import logger
from playwright.sync_api import Page


class BasePage:
    """Thin POM base class; page objects raise explicit errors instead of asserting."""

    path: ClassVar[str] = "/"

    def __init__(self, page: Page) -> None:
        self.page = page

    @property
    def url(self) -> str:
        return self.page.url

    def open(self, path: str | None = None) -> Self:
        """Navigate to the page's default relative path or an explicit path."""
        target = self.path if path is None else path
        with allure.step(f"Open {target}"):
            logger.debug("Navigating to {}", target)
            self.page.goto(target, wait_until="domcontentloaded")
        return self

    def wait_until_interactive(self) -> None:
        """Wait for Nuxt hydration; earlier clicks are ignored and typed text is wiped."""
        with allure.step("Wait until the page is interactive"):
            self.page.wait_for_function("() => window.useNuxtApp?.().isHydrating === false")
