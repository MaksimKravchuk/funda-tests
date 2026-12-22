"""Smoke tests for the listing detail page."""

import re

import allure
import pytest
from playwright.sync_api import Page, expect

from models.search import ListingType
from pages.search_results import SearchResultsPage


@allure.feature("Listing detail")
@allure.story("Key listing information")
@pytest.mark.parametrize("listing_type", list(ListingType), ids=lambda value: value.value)
def test_listing_shows_key_information(page: Page, listing_type: ListingType) -> None:
    allure.dynamic.title(f"{listing_type.tab_label} listing shows its key information")

    with allure.step("Setup: find a listing in the search results"):
        results_page = SearchResultsPage(page).open_for(listing_type, "Amsterdam")
        with allure.step("Check: the results are shown"):
            expect(results_page.first_listing).to_be_visible()
        street = results_page.read_first_listing_street()

    listing_page = results_page.open_first_listing()

    with allure.step(f"Check: the opened listing is '{street}'"):
        expect(page).to_have_url(re.compile(rf"/detail/{listing_type.value}/"))
        expect(listing_page.heading).to_contain_text(street)

    with allure.step("Check: price, description and living area are shown"):
        expect(listing_page.price).to_be_visible()
        expect(listing_page.description_heading).to_be_visible()
        expect(listing_page.living_area).to_contain_text("m²")


@allure.feature("Listing detail")
@allure.story("Photo gallery")
@allure.title("Photo gallery opens and loads the first photo")
def test_listing_photo_gallery_opens(page: Page) -> None:
    with allure.step("Setup: open a listing for sale"):
        listing_page = (
            SearchResultsPage(page).open_for(ListingType.BUY, "Amsterdam").open_first_listing()
        )

    listing_page.open_photo_gallery()

    with allure.step("Check: the gallery is open"):
        expect(page).to_have_url(re.compile(r"/media/fotos/"))

    with allure.step("Check: the first photo is loaded"):
        first_photo = listing_page.gallery_photos.first
        expect(first_photo).to_be_visible()
        # A broken image is still "visible"; naturalWidth proves the file really loaded.
        expect(first_photo).not_to_have_js_property("naturalWidth", 0)
