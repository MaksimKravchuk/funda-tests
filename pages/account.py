"""Page Objects for account access: login and login-gated pages."""

from typing import ClassVar

from playwright.sync_api import Locator

from pages.base import BasePage


class LoginPage(BasePage):
    """Represents the login form on login.funda.nl."""

    @property
    def email_input(self) -> Locator:
        return self.page.get_by_label("E-mailadres")

    @property
    def password_input(self) -> Locator:
        return self.page.get_by_label("Wachtwoord", exact=True)

    @property
    def submit_button(self) -> Locator:
        return self.page.get_by_role("button", name="Log in", exact=True)


class FavouritesPage(BasePage):
    """Represents the Favorieten page, which asks anonymous visitors to log in."""

    path: ClassVar[str] = "/favorieten/"

    @property
    def heading(self) -> Locator:
        return self.page.get_by_role("heading", level=1, name="Favorieten")

    @property
    def email_login_button(self) -> Locator:
        return self.page.get_by_role("button", name="Log in met e-mail")
