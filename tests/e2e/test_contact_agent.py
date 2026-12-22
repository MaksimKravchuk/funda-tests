"""Smoke tests for the contact and viewing request forms. Nothing is ever submitted."""

import re

import allure
import pytest
from playwright.sync_api import Page, expect

from models.search import ListingType
from pages.search_results import SearchResultsPage

pytestmark = pytest.mark.usefixtures("block_agent_requests")


@allure.feature("Contact agent")
@allure.story("Request form")
@pytest.mark.parametrize("viewing", [False, True], ids=["contact", "viewing"])
def test_request_form_opens_for_listing(page: Page, viewing: bool) -> None:
    allure.dynamic.title(
        f"{'Viewing request' if viewing else 'Contact'} form opens for the listing"
    )

    with allure.step("Setup: open a listing for sale"):
        listing_page = (
            SearchResultsPage(page).open_for(ListingType.BUY, "Amsterdam").open_first_listing()
        )
        with allure.step("Check: the listing is open"):
            expect(page).to_have_url(re.compile(r"/detail/koop/"))
        street = listing_page.read_street()

    contact_page = (
        listing_page.open_viewing_request_form() if viewing else listing_page.open_contact_form()
    )

    with allure.step(f"Check: the form is about the listing '{street}'"):
        expect(page).to_have_url(re.compile(r"/makelaar-contact/\?listingId=\d+"))
        expect(contact_page.listing_card).to_contain_text(street)

    with allure.step("Check: the form can be filled in"):
        expect(contact_page.question_input).to_be_visible()
        expect(contact_page.email_input).to_be_editable()
        expect(contact_page.first_name_input).to_be_editable()
        expect(contact_page.last_name_input).to_be_editable()
        expect(contact_page.phone_input).to_be_editable()
        expect(contact_page.submit_button).to_be_visible()


@allure.feature("Contact agent")
@allure.story("Validation")
@allure.title("Contact form rejects an invalid e-mail address")
def test_contact_form_validates_email(page: Page) -> None:
    with allure.step("Setup: open the contact form of a listing for sale"):
        contact_page = (
            SearchResultsPage(page)
            .open_for(ListingType.BUY, "Amsterdam")
            .open_first_listing()
            .open_contact_form()
        )

    contact_page.enter_email("not-an-email")

    with allure.step("Check: the invalid e-mail is rejected"):
        expect(contact_page.email_error).to_contain_text("geen geldig mailadres")

    contact_page.enter_email("smoke-test@example.com")

    with allure.step("Check: the valid e-mail is accepted"):
        expect(contact_page.email_error).not_to_be_visible()
