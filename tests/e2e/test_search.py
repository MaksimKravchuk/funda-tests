"""Search tests: Koop/Huur and rental filters (one smoke case, the rest regression)."""

import re

import allure
import pytest
from playwright.sync_api import Page, expect

from helpers.pairwise import generate_pairwise
from models.search import ListingType, PriceRange, PropertyType, RentalSearchCriteria
from pages.home import HomePage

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
# One case that uses every filter is enough for smoke; the other combinations are regression.
SMOKE_CASE = next(case for case in RENTAL_PAIRWISE_CASES if None not in dict(case).values())


@pytest.mark.smoke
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
@pytest.mark.parametrize(
    "criteria",
    [
        pytest.param(
            case,
            id=case.test_id,
            marks=pytest.mark.smoke if case is SMOKE_CASE else pytest.mark.regression,
        )
        for case in RENTAL_PAIRWISE_CASES
    ],
)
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
