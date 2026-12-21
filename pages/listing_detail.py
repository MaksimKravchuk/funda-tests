"""Page Object for a single property listing (Koop or Huur)."""

import re

import allure
from playwright.sync_api import Locator

from pages.base import BasePage
from pages.contact_agent import ContactAgentPage

_PRICE_RE = re.compile(r"€\s*[\d.]+\s*(k\.k\.|v\.o\.n\.|/mnd)")


class ListingDetailPage(BasePage):
    """Represents a listing's detail page; reached from search results, so it has no fixed path."""

    @property
    def heading(self) -> Locator:
        """Listing address heading."""
        return self.page.get_by_role("heading", level=1)

    @property
    def price(self) -> Locator:
        """Asking price or monthly rent."""
        return self.page.get_by_text(_PRICE_RE).first

    @property
    def description_heading(self) -> Locator:
        return self.page.get_by_role("heading", name="Omschrijving", exact=True)

    @property
    def living_area(self) -> Locator:
        """Surface area section of the Kenmerken (features) block."""
        return self.page.get_by_test_id("category-afmetingen")

    @property
    def gallery_photos(self) -> Locator:
        """Photos shown in the full media gallery."""
        return self.page.locator('a[href*="/media/foto/"] img')

    def read_street(self) -> str:
        """Street and house number from the listing heading."""
        with allure.step("Read the street of the listing"):
            return self.heading.locator("span").first.inner_text()

    def open_photo_gallery(self) -> None:
        with allure.step("Open photo gallery"):
            self.page.get_by_test_id("photos").get_by_role("link").click()

    def open_contact_form(self) -> ContactAgentPage:
        """Follow the general 'Neem contact op' link."""
        with allure.step("Open contact form"):
            self.page.get_by_role("link", name="Neem contact op").first.click()
            self.page.wait_for_url("**/makelaar-contact/**")
        return ContactAgentPage(self.page)

    def open_viewing_request_form(self) -> ContactAgentPage:
        """Follow the viewing request link."""
        with allure.step("Open viewing request form"):
            self.page.locator('a[href*="viewingRequest=true"]').first.click()
            self.page.wait_for_url("**/makelaar-contact/**")
        return ContactAgentPage(self.page)
