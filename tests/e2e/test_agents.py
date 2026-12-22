"""Smoke tests for finding a real estate agent."""

import re

import allure
import pytest
from playwright.sync_api import Page, expect

from models.search import AgentService
from pages.agents import AgentResultsPage, AgentSearchPage


@allure.feature("Find an agent")
@allure.story("Search by area")
@pytest.mark.parametrize("service", list(AgentService), ids=lambda value: value.value)
def test_search_agents_by_area(page: Page, service: AgentService) -> None:
    allure.dynamic.title(f"Search agents in Amsterdam for service '{service.value}'")

    results_page = AgentSearchPage(page).open_for(service).search_by_area("Amsterdam")

    with allure.step(f"Check: results are for Amsterdam and service '{service.value}'"):
        expect(page).to_have_url(
            re.compile(rf"/makelaar-zoeken/zoek/amsterdam/?\?.*service={service.value}")
        )
        expect(results_page.heading).to_contain_text("Amsterdam")

    with allure.step("Check: at least one agent is found"):
        expect(results_page.agent_names.first).to_be_visible()


@allure.feature("Find an agent")
@allure.story("Agent profile")
@allure.title("Agent profile opens from the results")
def test_agent_profile_opens_from_results(page: Page) -> None:
    with allure.step("Setup: find an agent in the results"):
        results_page = AgentResultsPage(page).open()
        with allure.step("Check: the results are shown"):
            expect(results_page.agent_names.first).to_be_visible()
        name = results_page.read_first_agent_name()

    profile_page = results_page.open_first_agent()

    with allure.step(f"Check: the profile belongs to '{name}'"):
        expect(profile_page.office_name).to_have_text(name)

    with allure.step("Check: the agent can be contacted"):
        expect(profile_page.contact_link).to_be_visible()
