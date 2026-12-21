"""Page Objects for finding a real estate agent (makelaar)."""

import re
from typing import ClassVar

import allure
from playwright.sync_api import Locator

from models.search import AgentService
from pages.base import BasePage


class AgentProfilePage(BasePage):
    """Represents an agent office's public profile."""

    @property
    def office_name(self) -> Locator:
        return self.page.get_by_test_id("office-name")

    @property
    def contact_link(self) -> Locator:
        """Link to the office contact form. For visibility checks only."""
        return self.page.get_by_role("link", name="Stuur e-mail").first


class AgentResultsPage(BasePage):
    """Represents the list of agents active in an area."""

    path: ClassVar[str] = "/makelaar-zoeken/zoek/amsterdam/?service=aankoop"

    @property
    def heading(self) -> Locator:
        return self.page.get_by_role("heading", level=1)

    @property
    def agent_names(self) -> Locator:
        return self.page.locator('a[href*="/makelaar/"]').get_by_role("heading", level=3)

    def read_first_agent_name(self) -> str:
        with allure.step("Read the name of the first agent"):
            return self.agent_names.first.inner_text().strip()

    def open_first_agent(self) -> AgentProfilePage:
        with allure.step("Open first agent profile"):
            self.agent_names.first.click()
        return AgentProfilePage(self.page)


class AgentSearchPage(BasePage):
    """Represents the 'Zoek een NVM-makelaar' wizard."""

    path: ClassVar[str] = "/makelaar-zoeken/"

    def open_for(self, service: AgentService) -> AgentSearchPage:
        """Open the wizard with the service (buying or selling help) preselected."""
        with allure.step(f"Open agent search for service '{service.value}'"):
            return self.open(f"{self.path}{service.value}/")

    def search_by_area(self, area: str) -> AgentResultsPage:
        """Search agents by city ('Plaats') using the area autocomplete."""
        with allure.step(f"Search agents in '{area}'"):
            self.wait_until_interactive()
            wizard = self.page.get_by_test_id("wizard-step-two")
            wizard.get_by_text("In gebied", exact=True).click()
            wizard.get_by_role("combobox").press_sequentially(area)
            city = re.compile(rf"^\s*{re.escape(area)}\s*Plaats\s*$")
            wizard.get_by_role("option").filter(has_text=city).click()
            wizard.get_by_role("button", name="Zoeken", exact=True).click()
        return AgentResultsPage(self.page)
