"""Search tests: Koop/Huur and rental filters."""

import re

import allure
import pytest
from playwright.sync_api import Page, expect

from helpers.pairwise import generate_pairwise
from models.search import ListingType, PriceRange, PropertyType, RentalSearchCriteria
from pages.home import HomePage
from pages.search_results import SearchResultsPage

RENTAL_FILTER_PARAMETERS = {
    "location": ("Amsterdam", "Rotterdam"),
    "price": (
        None,
        PriceRange(min_price=1000, max_price=3000),
        PriceRange(min_price=1500),
    ),
    "property_type": (None, PropertyType.APARTMENT, PropertyType.HOUSE),
    "min_floor_area": (None, 50, 75),
    "min_bedrooms": (None, 1, 2),
    "listed_within_days": (None, 10, 30),
}

RENTAL_PAIRWISE_CASES = [
    RentalSearchCriteria(**combo) for combo in generate_pairwise(RENTAL_FILTER_PARAMETERS)
]


@allure.feature("Search")
@allure.story("Buy vs Rent search")
@pytest.mark.parametrize(
    "listing_type",
    [ListingType.BUY, ListingType.RENT],
    ids=[ListingType.BUY.value, ListingType.RENT.value],
)
def test_search_listings_by_type(page: Page, listing_type: ListingType) -> None:
    location = "Amsterdam"
    allure.dynamic.title(f"Search {listing_type.tab_label} listings in {location}")

    home_page = HomePage(page).open()
    results_page = home_page.search(location, listing_type=listing_type)

    with allure.step(f"Check: the URL is a {listing_type.tab_label} search in {location}"):
        expect(page).to_have_url(
            re.compile(rf"/zoeken/{listing_type.value}/?\?.*selected_area={location.lower()}", re.I)
        )

    with allure.step(f"Check: the heading names {listing_type.heading_keyword} in {location}"):
        expect(results_page.heading).to_be_visible()
        expect(results_page.heading).to_contain_text(listing_type.heading_keyword, ignore_case=True)
        expect(results_page.heading).to_contain_text(location, ignore_case=True)

    with allure.step(f"Check: the first result is a {listing_type.tab_label} listing"):
        expect(results_page.first_listing).to_be_visible()
        expect(results_page.first_listing).to_have_attribute(
            "href",
            re.compile(rf"/detail/{listing_type.value}/"),
        )


@allure.feature("Search")
@allure.story("Rental pairwise filters")
@pytest.mark.parametrize("criteria", RENTAL_PAIRWISE_CASES, ids=lambda criteria: criteria.test_id)
def test_rental_search_pairwise_filters(page: Page, criteria: RentalSearchCriteria) -> None:
    allure.dynamic.title(f"Rental search filters: {criteria.test_id}")

    with allure.step("Setup: search rental listings"):
        home_page = HomePage(page).open()
        results_page = home_page.search(criteria.location, listing_type=ListingType.RENT)
        with allure.step(f"Check: the URL is a rental search in {criteria.location}"):
            expect(page).to_have_url(
                re.compile(rf"/zoeken/huur/?\?.*selected_area={criteria.location.lower()}", re.I)
            )

    results_page.apply_rental_filters(criteria)

    with allure.step("Check: every filter is in the URL"):
        expect(page).to_have_url(re.compile(r"/zoeken/huur"))
        expect(page).to_have_url(
            re.compile(rf"[?&]selected_area={re.escape(criteria.location.lower())}(?:&|$)")
        )
        if criteria.price is not None:
            expect(page).to_have_url(
                re.compile(rf"[?&]price={re.escape(criteria.price.url_param)}(?:&|$)")
            )
        if criteria.property_type is not None:
            expect(page).to_have_url(
                re.compile(rf"[?&]object_type={re.escape(criteria.property_type.value)}(?:&|$)")
            )
        if criteria.min_floor_area is not None:
            expect(page).to_have_url(
                re.compile(rf"[?&]floor_area={criteria.min_floor_area}-(?:&|$)")
            )
        if criteria.min_bedrooms is not None:
            expect(page).to_have_url(re.compile(rf"[?&]bedrooms={criteria.min_bedrooms}-(?:&|$)"))
        if criteria.listed_within_days is not None:
            expect(page).to_have_url(
                re.compile(rf"[?&]publication_date={criteria.listed_within_days}(?:&|$)")
            )

    with allure.step(f"Check: the heading names rental homes in {criteria.location}"):
        expect(results_page.heading).to_be_visible()
        expect(results_page.heading).to_contain_text(
            ListingType.RENT.heading_keyword, ignore_case=True
        )
        expect(results_page.heading).to_contain_text(criteria.location, ignore_case=True)

    with allure.step("Check: rental listings or zero results are shown"):
        expect(results_page.first_listing.or_(results_page.zero_results_heading)).to_be_visible()

        if results_page.first_listing.is_visible():
            expect(results_page.first_listing).to_have_attribute(
                "href", re.compile(r"/detail/huur/")
            )


# The pairwise test proves that filters reach the URL; this one, that the results respect the URL.
@allure.feature("Search")
@allure.story("Results match the filters")
@allure.title("Rental results match price, floor area and bedroom filters")
def test_rental_results_match_filters(page: Page) -> None:
    results_page = SearchResultsPage(page).open(
        "/zoeken/huur/?selected_area=amsterdam&price=1000-2000&floor_area=75-&bedrooms=2-"
    )

    for name, values, allowed in (
        ("price is € 1.000 to € 2.000", results_page.prices, r"€ (1\.\d{3}|2\.000) "),
        ("floor area is at least 75 m²", results_page.floor_areas, r"^(7[5-9]|[89]\d|\d{3,}) m²"),
        ("home has at least 2 bedrooms", results_page.bedrooms, r"^([2-9]|\d{2,})$"),
    ):
        with allure.step(f"Check: every {name}"):
            expect(values.first).to_be_visible()
            expect(values.filter(has_not_text=re.compile(allowed))).to_have_count(0)
