"""Page Object for Funda's homepage."""

from typing import ClassVar, Self

import allure
from loguru import logger
from playwright.sync_api import Locator

from models.search import ListingType
from pages.account import LoginPage
from pages.base import BasePage
from pages.search_results import SearchResultsPage


class HomePage(BasePage):
    """Represents Funda's landing page with Koop/Huur tabs and primary location search."""

    path: ClassVar[str] = "/"

    @property
    def search_input(self) -> Locator:
        """Primary location search input on the homepage."""
        return self.page.get_by_test_id("search-box")

    @property
    def location_suggestions(self) -> Locator:
        """Autocomplete location suggestions displayed below the search input."""
        return self.page.get_by_test_id("SearchBox-location-suggestion")

    def open_login(self) -> LoginPage:
        """Go to the login form through the header."""
        with allure.step("Open login"):
            self.wait_until_interactive()
            self.page.get_by_role("button", name="Inloggen", exact=True).click()
        return LoginPage(self.page)

    def listing_type_tab(self, listing_type: ListingType) -> Locator:
        """Return the Koop or Huur tab button above the homepage search box."""
        return self.page.get_by_role("tab", name=listing_type.tab_label, exact=True)

    def select_listing_type(self, listing_type: ListingType) -> Self:
        """Switch the homepage search form to Buy (Koop) or Rent (Huur)."""
        with allure.step(f"Select '{listing_type.tab_label}' search tab"):
            logger.debug("Selecting '{}' tab on homepage", listing_type.tab_label)
            self.wait_until_interactive()
            tab = self.listing_type_tab(listing_type)
            tab.click()
            tab.and_(self.page.locator('[aria-selected="true"]')).wait_for()
        return self

    def search(
        self,
        location: str,
        *,
        listing_type: ListingType = ListingType.BUY,
    ) -> SearchResultsPage:
        """Select Koop or Huur, enter a location, and pick the top autocomplete suggestion."""
        query = location.strip()
        if not query:
            raise ValueError("Search location must not be empty.")

        with allure.step(f"Search {listing_type.tab_label} listings for '{query}'"):
            self.select_listing_type(listing_type)
            logger.info("Searching Funda {} listings for '{}'", listing_type.value, query)
            self.search_input.click()
            self.search_input.fill(query)
            self.location_suggestions.first.click()

        return SearchResultsPage(self.page)
