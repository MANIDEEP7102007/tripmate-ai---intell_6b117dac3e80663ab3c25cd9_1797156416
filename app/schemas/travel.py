"""Canonical Pydantic request and response schemas for `/api/plan` (WBS 2.1.1)."""

from __future__ import annotations

import re
from datetime import date
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field, field_validator, model_validator

ProviderStatus = Literal["live", "cached", "mock", "unavailable", "not_run"]
PlanStatus = Literal["completed", "partial", "pending_workflow", "failed"]

_THREAD_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{4,128}$")
_CURRENCY_PATTERN = re.compile(r"^[A-Za-z]{3}$")


class TravelPlanRequest(BaseModel):
    """Validated natural-language travel request with optional structured preferences."""

    user_request: str = Field(
        ...,
        min_length=5,
        max_length=2000,
        description="Natural-language description of the desired trip.",
    )
    origin: Optional[str] = Field(
        default=None,
        min_length=2,
        max_length=100,
        description="Departure city or airport code.",
    )
    destination: Optional[str] = Field(
        default=None,
        min_length=2,
        max_length=100,
        description="Destination city or airport code.",
    )
    departure_date: Optional[date] = Field(
        default=None,
        description="Trip departure date (ISO YYYY-MM-DD).",
    )
    return_date: Optional[date] = Field(
        default=None,
        description="Trip return date (ISO YYYY-MM-DD).",
    )
    travellers: int = Field(
        default=1,
        ge=1,
        le=20,
        description="Number of travellers (1 to 20).",
    )
    budget: Optional[float] = Field(
        default=None,
        gt=0,
        le=1_000_000,
        description="Optional trip budget in the specified currency.",
    )
    currency: str = Field(
        default="USD",
        min_length=3,
        max_length=3,
        description="Three-letter ISO-4217 currency code.",
    )
    preferences: list[str] = Field(
        default_factory=list,
        max_length=20,
        description="Optional list of travel preferences (e.g. food, museums, budget).",
    )
    thread_id: Optional[str] = Field(
        default=None,
        min_length=4,
        max_length=128,
        description="Optional session thread identifier for checkpoint continuity.",
    )

    @field_validator("user_request")
    @classmethod
    def validate_user_request(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 5:
            raise ValueError("user_request must contain at least 5 non-whitespace characters.")
        return cleaned

    @field_validator("origin", "destination")
    @classmethod
    def normalize_location(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Location must contain at least 2 non-whitespace characters.")
        return cleaned

    @field_validator("currency")
    @classmethod
    def validate_currency(cls, value: str) -> str:
        cleaned = value.strip().upper()
        if not _CURRENCY_PATTERN.match(cleaned):
            raise ValueError("currency must be a 3-letter ISO code (e.g. USD, INR, EUR).")
        return cleaned

    @field_validator("preferences")
    @classmethod
    def normalize_preferences(cls, values: list[str]) -> list[str]:
        seen: set[str] = set()
        cleaned: list[str] = []
        for item in values:
            text = item.strip()
            if not text:
                continue
            key = text.lower()
            if key not in seen:
                seen.add(key)
                cleaned.append(text)
        return cleaned

    @field_validator("thread_id")
    @classmethod
    def validate_thread_id(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        cleaned = value.strip()
        if not _THREAD_ID_PATTERN.match(cleaned):
            raise ValueError(
                "thread_id must be 4-128 characters using only letters, digits, hyphens, or underscores."
            )
        return cleaned

    @model_validator(mode="after")
    def validate_trip_consistency(self) -> "TravelPlanRequest":
        if self.return_date is not None and self.departure_date is None:
            raise ValueError("departure_date is required when return_date is provided.")
        if (
            self.departure_date is not None
            and self.return_date is not None
            and self.return_date < self.departure_date
        ):
            raise ValueError("return_date cannot be earlier than departure_date.")
        if (
            self.origin is not None
            and self.destination is not None
            and self.origin.lower() == self.destination.lower()
        ):
            raise ValueError("origin and destination must be different.")
        return self


class FlightItem(BaseModel):
    """Normalised flight research result item."""

    airline: Optional[str] = None
    flight_number: Optional[str] = None
    departure_airport: Optional[str] = None
    arrival_airport: Optional[str] = None
    departure_time: Optional[str] = None
    arrival_time: Optional[str] = None
    status: Optional[str] = None
    source: ProviderStatus = "unavailable"
    notes: Optional[str] = None


class HotelItem(BaseModel):
    """Normalised accommodation research result item."""

    name: str
    location: Optional[str] = None
    summary: Optional[str] = None
    url: Optional[str] = None
    estimated_nightly_cost: Optional[float] = Field(default=None, ge=0)
    source: ProviderStatus = "unavailable"


class ItineraryDay(BaseModel):
    """Structured plan for a single day of the trip."""

    day: int = Field(..., ge=1)
    title: str
    activities: list[str] = Field(default_factory=list)
    notes: Optional[str] = None


class EstimatedExpenses(BaseModel):
    """Deterministic expense breakdown computed in application code."""

    currency: str = "USD"
    flights: float = Field(default=0.0, ge=0)
    accommodation: float = Field(default=0.0, ge=0)
    food: float = Field(default=0.0, ge=0)
    activities: float = Field(default=0.0, ge=0)
    local_transport: float = Field(default=0.0, ge=0)
    other: float = Field(default=0.0, ge=0)
    total: float = Field(default=0.0, ge=0)
    is_estimate: bool = True

    @model_validator(mode="after")
    def compute_total(self) -> "EstimatedExpenses":
        self.total = round(
            self.flights
            + self.accommodation
            + self.food
            + self.activities
            + self.local_transport
            + self.other,
            2,
        )
        return self


class ErrorDetail(BaseModel):
    """Structured non-sensitive error entry."""

    source: str
    code: str
    message: str


class TravelPlanResponse(BaseModel):
    """Structured response returned by `POST /api/plan`."""

    thread_id: str
    status: PlanStatus
    normalized_request: dict[str, Any]
    flight_results: list[FlightItem] = Field(default_factory=list)
    flight_status: ProviderStatus = "not_run"
    hotel_results: list[HotelItem] = Field(default_factory=list)
    hotel_status: ProviderStatus = "not_run"
    itinerary: list[ItineraryDay] = Field(default_factory=list)
    estimated_expenses: Optional[EstimatedExpenses] = None
    recommendations: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    errors: list[ErrorDetail] = Field(default_factory=list)
