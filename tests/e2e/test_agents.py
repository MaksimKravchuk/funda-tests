"""Smoke tests for finding a real estate agent."""

import re

import allure
import pytest
from playwright.sync_api import Page, expect

from models.search import AgentService
from pages.agents import AgentResultsPage, AgentSearchPage


@pytest.mark.smoke
@allure.feature("Find an agent")
@allure.story("Search by area")
@pytest.mark.parametrize("service", list(AgentService), ids=lambda value: value.value)
def test_search_agents_by_area(page: Page, service: AgentService) -> None:
    results_page = AgentSearchPage(page).open_for(service).search_by_area("Amsterdam")

    expect(page).to_have_url(
        re.compile(rf"/makelaar-zoeken/zoek/amsterdam/?\?.*service={service.value}")
    )
    expect(results_page.heading).to_contain_text("Amsterdam")
    expect(results_page.agent_names.first).to_be_visible()


@pytest.mark.smoke
@allure.feature("Find an agent")
@allure.story("Agent profile")
def test_agent_profile_opens_from_results(page: Page) -> None:
    results_page = AgentResultsPage(page).open()
    expect(results_page.agent_names.first).to_be_visible()
    name = results_page.agent_names.first.inner_text().strip()

    profile_page = results_page.open_first_agent()

    expect(profile_page.office_name).to_have_text(name)
    expect(profile_page.contact_link).to_be_visible()
