"""Smoke tests for account access as an anonymous visitor. No login is attempted."""

import re

import allure
from playwright.sync_api import Page, expect

from pages.account import FavouritesPage
from pages.home import HomePage


# Only proves that visitors can reach the login form: logging in needs a test account.
@allure.feature("Account access")
@allure.story("Login form")
@allure.title("Login form opens from the header")
def test_login_form_opens_from_header(page: Page) -> None:
    login_page = HomePage(page).open().open_login()

    with allure.step("Check: the login page is open"):
        expect(page).to_have_url(re.compile(r"^https://login\.funda\.nl/account/login"))

    with allure.step("Check: the login form can be filled in and submitted"):
        expect(login_page.email_input).to_be_editable()
        expect(login_page.password_input).to_be_editable()
        expect(login_page.submit_button).to_be_enabled()


@allure.feature("Account access")
@allure.story("Login-gated pages")
@allure.title("Favorieten asks an anonymous visitor to log in")
def test_favourites_ask_anonymous_visitor_to_log_in(page: Page) -> None:
    favourites_page = FavouritesPage(page).open()

    with allure.step("Check: Favorieten asks the visitor to log in"):
        expect(favourites_page.heading).to_be_visible()
        expect(favourites_page.email_login_button).to_be_visible()
