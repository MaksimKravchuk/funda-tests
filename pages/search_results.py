"""Page Object for Funda's search results page (Koop and Huur)."""

import re
from typing import ClassVar, Self

import allure
from loguru import logger
from playwright.sync_api import Locator

from models.search import (
    ListingType,
    PriceRange,
    PropertyType,
    PublicationDays,
    RentalSearchCriteria,
)
from pages.base import BasePage
from pages.listing_detail import ListingDetailPage

_ZERO_RESULTS_RE = re.compile(r"^\s*0\s+")


class SearchResultsPage(BasePage):
    """Represents Funda's property search results page and its quick filter bar."""

    path: ClassVar[str] = "/zoeken/koop"

    def open_for(self, listing_type: ListingType, location: str) -> Self:
        """Open results directly by URL; the price filter skips 'price on request' listings."""
        with allure.step(f"Open {listing_type.tab_label} search results for '{location}'"):
            return self.open(
                f"/zoeken/{listing_type.value}/?selected_area={location.lower()}&price=500-"
            )

    def read_first_listing_street(self) -> str:
        """Street and house number of the first organic listing."""
        with allure.step("Read the street of the first listing"):
            return self.first_listing.inner_text().splitlines()[0].strip()

    def open_first_listing(self) -> ListingDetailPage:
        """Open the first organic listing."""
        with allure.step("Open first listing"):
            self.first_listing.click()
        return ListingDetailPage(self.page)

    @property
    def heading(self) -> Locator:
        """Primary results page heading (e.g. '1.009 huurwoningen in Amsterdam')."""
        return self.page.get_by_test_id("pageHeader")

    @property
    def zero_results_heading(self) -> Locator:
        """Heading state shown when a filter combination matches 0 listings."""
        return self.heading.filter(has_text=_ZERO_RESULTS_RE)

    @property
    def listing_links(self) -> Locator:
        """Organic property listing links in the search results."""
        return self.page.get_by_test_id("listingDetailsAddress")

    @property
    def first_listing(self) -> Locator:
        """First visible organic property listing link."""
        return self.listing_links.first

    def listing_facts(self, icon_label: str) -> Locator:
        """One fact of every listing, found by the label of its icon."""
        icon = self.page.get_by_role("img", name=icon_label, exact=True)
        return self.page.get_by_role("listitem").filter(has=icon)

    @property
    def prices(self) -> Locator:
        """Price of every listing: the block above the address link."""
        return self.listing_links.locator("xpath=preceding-sibling::div")

    @property
    def floor_areas(self) -> Locator:
        """Floor area of every listing."""
        return self.listing_facts("Woonoppervlakte")

    @property
    def bedrooms(self) -> Locator:
        """Number of bedrooms of every listing."""
        return self.listing_facts("Slaapkamers")

    @property
    def _open_popover(self) -> Locator:
        return self.page.locator('[data-reka-popper-content-wrapper] [role="dialog"]')

    def _open_filter_popover(self, label: str) -> Locator:
        # shortcut: opens quick filters by default Dutch label (assumes unfiltered bar);
        # switch to the "Alle filters" drawer if tests ever modify an already-set filter.
        with allure.step(f"Open the '{label}' filter"):
            self.wait_until_interactive()
            self.page.get_by_role("button", name=label, exact=True).click()
            popover = self._open_popover
            popover.wait_for()
        return popover

    def _close_filter_popover(self, popover: Locator) -> None:
        with allure.step("Close the filter"):
            self.page.keyboard.press("Escape")
            popover.wait_for(state="hidden")

    def _fill_range_input(self, test_id: str, value: int) -> None:
        with allure.step(f"Enter {value} in {test_id}"):
            field = self.page.get_by_test_id(test_id).get_by_role("combobox")
            field.fill(str(value))
            field.press("Enter")

    def filter_by_price(self, price: PriceRange) -> Self:
        """Apply minimum and/or maximum price in the Prijs quick filter."""
        with allure.step(f"Filter by price: {price.url_param}"):
            logger.debug("Applying price filter {}", price.url_param)
            popover = self._open_filter_popover("Prijs")
            if price.min_price is not None:
                self._fill_range_input("FilterRangepriceMin", price.min_price)
            if price.max_price is not None:
                self._fill_range_input("FilterRangepriceMax", price.max_price)
            self._close_filter_popover(popover)
        return self

    def filter_by_property_type(self, property_type: PropertyType) -> Self:
        """Select a Woningtype checkbox (Woonhuis or Appartement)."""
        with allure.step(f"Filter by property type: {property_type.value}"):
            logger.debug("Applying property type filter {}", property_type.value)
            popover = self._open_filter_popover("Woningtype")
            self.page.locator(f"#checkbox-object_type-{property_type.value}").check()
            self._close_filter_popover(popover)
        return self

    def filter_by_min_floor_area(self, min_sqm: int) -> Self:
        """Set minimum floor area (m²) in the Woonoppervlakte quick filter."""
        if min_sqm <= 0:
            raise ValueError("min_sqm must be a positive integer.")
        with allure.step(f"Filter by min floor area: {min_sqm} m²"):
            logger.debug("Applying min floor area filter {} m²", min_sqm)
            popover = self._open_filter_popover("Woonoppervlakte")
            self._fill_range_input("FilterRangefloor_areaMin", min_sqm)
            self._close_filter_popover(popover)
        return self

    def filter_by_min_bedrooms(self, min_bedrooms: int) -> Self:
        """Set minimum bedrooms in the Slaapkamers quick filter."""
        if min_bedrooms <= 0:
            raise ValueError("min_bedrooms must be a positive integer.")
        with allure.step(f"Filter by min bedrooms: {min_bedrooms}"):
            logger.debug("Applying min bedrooms filter {}", min_bedrooms)
            popover = self._open_filter_popover("Slaapkamers")
            self._fill_range_input("FilterRangebedroomsMin", min_bedrooms)
            self._close_filter_popover(popover)
        return self

    def filter_by_listed_within(self, days: PublicationDays) -> Self:
        """Select publication recency in the Aangeboden quick filter."""
        with allure.step(f"Filter by listed within: {days} days"):
            logger.debug("Applying publication date filter {} days", days)
            popover = self._open_filter_popover("Aangeboden")
            self.page.locator(f"#radiogroup-publication_date-{days}").click()
            self._close_filter_popover(popover)
        return self

    def apply_rental_filters(self, criteria: RentalSearchCriteria) -> Self:
        """Apply all non-empty quick filters from a RentalSearchCriteria object."""
        with allure.step("Apply rental filters"):
            if criteria.price is not None:
                self.filter_by_price(criteria.price)
            if criteria.property_type is not None:
                self.filter_by_property_type(criteria.property_type)
            if criteria.min_floor_area is not None:
                self.filter_by_min_floor_area(criteria.min_floor_area)
            if criteria.min_bedrooms is not None:
                self.filter_by_min_bedrooms(criteria.min_bedrooms)
            if criteria.listed_within_days is not None:
                self.filter_by_listed_within(criteria.listed_within_days)
        return self
