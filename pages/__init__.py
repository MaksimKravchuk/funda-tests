"""Page Object models for Funda."""

from pages.account import FavouritesPage, LoginPage
from pages.agents import AgentProfilePage, AgentResultsPage, AgentSearchPage
from pages.base import BasePage
from pages.contact_agent import ContactAgentPage
from pages.home import HomePage
from pages.listing_detail import ListingDetailPage
from pages.search_results import SearchResultsPage

__all__ = [
    "AgentProfilePage",
    "AgentResultsPage",
    "AgentSearchPage",
    "BasePage",
    "ContactAgentPage",
    "FavouritesPage",
    "HomePage",
    "ListingDetailPage",
    "LoginPage",
    "SearchResultsPage",
]
