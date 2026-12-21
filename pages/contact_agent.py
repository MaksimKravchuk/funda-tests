"""Page Object for the contact / viewing request form."""

import allure
from playwright.sync_api import Locator

from pages.base import BasePage


class ContactAgentPage(BasePage):
    """Contact form of a listing. Deliberately has no submit action: requests reach real agents."""

    @property
    def listing_card(self) -> Locator:
        """Summary of the listing the request is about."""
        return self.page.get_by_test_id("listing-detail-card-container")

    @property
    def question_input(self) -> Locator:
        return self.page.locator("#questionInput")

    @property
    def email_input(self) -> Locator:
        return self.page.locator("#emailAddress")

    @property
    def email_error(self) -> Locator:
        return self.page.locator("#emailAddress-error")

    @property
    def first_name_input(self) -> Locator:
        return self.page.locator("#firstName")

    @property
    def last_name_input(self) -> Locator:
        return self.page.locator("#lastName")

    @property
    def phone_input(self) -> Locator:
        return self.page.locator("#phoneNumber")

    @property
    def submit_button(self) -> Locator:
        """For visibility checks only. Never click it."""
        return self.page.get_by_role("button", name="Verstuur", exact=True)

    def enter_email(self, email: str) -> None:
        """Fill the e-mail field and leave it, which triggers client-side validation."""
        with allure.step(f"Enter e-mail '{email}'"):
            self.wait_until_interactive()
            self.email_input.fill(email)
            self.email_input.blur()
