"""Domain models for Funda property search criteria."""

from __future__ import annotations

from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class ListingType(StrEnum):
    """Primary Funda listing categories on the homepage and search results."""

    BUY = "koop"
    RENT = "huur"

    @property
    def tab_label(self) -> str:
        """Visible Dutch tab label on Funda's homepage."""
        return "Koop" if self is ListingType.BUY else "Huur"

    @property
    def heading_keyword(self) -> str:
        """Expected Dutch plural keyword in the results heading."""
        return "koopwoningen" if self is ListingType.BUY else "huurwoningen"


class AgentService(StrEnum):
    """Service a visitor needs from an agent, as used in Funda's URLs."""

    BUYING = "aankoop"
    SELLING = "verkoop"


class PropertyType(StrEnum):
    """Supported Woningtype filter values on Funda."""

    HOUSE = "house"
    APARTMENT = "apartment"


PublicationDays = Literal[1, 3, 5, 10, 30]


class PriceRange(BaseModel):
    """Optional minimum and/or maximum price filter (EUR)."""

    model_config = ConfigDict(frozen=True)

    min_price: int | None = Field(default=None, ge=0)
    max_price: int | None = Field(default=None, gt=0)

    @model_validator(mode="after")
    def _validate_bounds(self) -> PriceRange:
        if self.min_price is None and self.max_price is None:
            raise ValueError("PriceRange requires at least min_price or max_price.")
        if (
            self.min_price is not None
            and self.max_price is not None
            and self.min_price > self.max_price
        ):
            raise ValueError("min_price must not exceed max_price.")
        return self

    @property
    def url_param(self) -> str:
        """Format as Funda's `price` query parameter value (e.g. '1000-3000', '1500-')."""
        low = "" if self.min_price is None else str(self.min_price)
        high = "" if self.max_price is None else str(self.max_price)
        return f"{low}-{high}"


class RentalSearchCriteria(BaseModel):
    """Structured filter set for a Funda rental (Huur) search."""

    model_config = ConfigDict(frozen=True)

    location: str
    price: PriceRange | None = None
    property_type: PropertyType | None = None
    min_floor_area: int | None = Field(default=None, gt=0)
    min_bedrooms: int | None = Field(default=None, gt=0)
    listed_within_days: PublicationDays | None = None

    @field_validator("location")
    @classmethod
    def _strip_location(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("location must not be empty.")
        return cleaned

    @property
    def test_id(self) -> str:
        """Readable pytest parameter ID summarizing the active filters."""
        parts = [self.location.lower()]
        if self.price is not None:
            parts.append(f"price={self.price.url_param}")
        if self.property_type is not None:
            parts.append(f"type={self.property_type.value}")
        if self.min_floor_area is not None:
            parts.append(f"area={self.min_floor_area}+")
        if self.min_bedrooms is not None:
            parts.append(f"beds={self.min_bedrooms}+")
        if self.listed_within_days is not None:
            parts.append(f"days={self.listed_within_days}")
        return "|".join(parts)
