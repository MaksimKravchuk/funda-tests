"""Smoke tests for the listing detail page."""

import re

import allure
import pytest
from playwright.sync_api import Page, expect

from models.search import ListingType
from pages.search_results import SearchResultsPage


@pytest.mark.smoke
@allure.feature("Listing detail")
@allure.story("Key listing information")
@pytest.mark.parametrize("listing_type", list(ListingType), ids=lambda value: value.value)
def test_listing_shows_key_information(page: Page, listing_type: ListingType) -> None:
    results_page = SearchResultsPage(page).open_for(listing_type, "Amsterdam")
    expect(results_page.first_listing).to_be_visible()
    street = results_page.first_listing.inner_text().splitlines()[0].strip()

    listing_page = results_page.open_first_listing()

    expect(page).to_have_url(re.compile(rf"/detail/{listing_type.value}/"))
    expect(listing_page.heading).to_contain_text(street)
    expect(listing_page.price).to_be_visible()
    expect(listing_page.description_heading).to_be_visible()
    expect(listing_page.living_area).to_contain_text("m²")


@pytest.mark.smoke
@allure.feature("Listing detail")
@allure.story("Photo gallery")
def test_listing_photo_gallery_opens(page: Page) -> None:
    listing_page = (
        SearchResultsPage(page).open_for(ListingType.BUY, "Amsterdam").open_first_listing()
    )

    listing_page.open_photo_gallery()

    expect(page).to_have_url(re.compile(r"/media/fotos/"))
    first_photo = listing_page.gallery_photos.first
    expect(first_photo).to_be_visible()
    # A broken image is still "visible"; naturalWidth proves the file really loaded.
    expect(first_photo).not_to_have_js_property("naturalWidth", 0)
