"""Pydantic schemas for TripMate AI API contracts."""

from app.schemas.travel import (
    ErrorDetail,
    EstimatedExpenses,
    FlightItem,
    HotelItem,
    ItineraryDay,
    ProviderStatus,
    TravelPlanRequest,
    TravelPlanResponse,
)

__all__ = [
    "ErrorDetail",
    "EstimatedExpenses",
    "FlightItem",
    "HotelItem",
    "ItineraryDay",
    "ProviderStatus",
    "TravelPlanRequest",
    "TravelPlanResponse",
]
