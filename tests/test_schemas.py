"""Tests for Pydantic travel planning request/response schemas (WBS 2.1.1)."""

from __future__ import annotations

from datetime import date

import pytest
from pydantic import ValidationError

from app.schemas.travel import EstimatedExpenses, TravelPlanRequest


def test_valid_minimal_request_defaults() -> None:
    req = TravelPlanRequest(user_request="  Plan a 3-day trip to Goa  ")
    assert req.user_request == "Plan a 3-day trip to Goa"
    assert req.travellers == 1
    assert req.currency == "USD"
    assert req.preferences == []


def test_valid_full_request_normalization() -> None:
    req = TravelPlanRequest(
        user_request="Weekend food and culture trip to Jaipur",
        origin=" Hyderabad ",
        destination=" Jaipur ",
        departure_date=date(2027, 1, 10),
        return_date=date(2027, 1, 13),
        travellers=2,
        budget=1500.0,
        currency="inr",
        preferences=["Food", " food ", "Heritage", ""],
        thread_id="session_1234",
    )
    assert req.origin == "Hyderabad"
    assert req.destination == "Jaipur"
    assert req.currency == "INR"
    assert req.preferences == ["Food", "Heritage"]
    assert req.thread_id == "session_1234"


def test_rejects_whitespace_only_request() -> None:
    with pytest.raises(ValidationError):
        TravelPlanRequest(user_request="     ")


def test_rejects_return_date_before_departure_date() -> None:
    with pytest.raises(ValidationError, match="return_date cannot be earlier"):
        TravelPlanRequest(
            user_request="Trip to Tokyo for 4 days",
            departure_date=date(2027, 3, 15),
            return_date=date(2027, 3, 10),
        )


def test_rejects_return_date_without_departure_date() -> None:
    with pytest.raises(ValidationError, match="departure_date is required"):
        TravelPlanRequest(
            user_request="Trip to Tokyo for 4 days",
            return_date=date(2027, 3, 10),
        )


def test_rejects_same_origin_and_destination() -> None:
    with pytest.raises(ValidationError, match="origin and destination must be different"):
        TravelPlanRequest(
            user_request="Weekend trip",
            origin="Delhi",
            destination="delhi",
        )


def test_rejects_invalid_travellers_budget_currency_and_thread_id() -> None:
    with pytest.raises(ValidationError):
        TravelPlanRequest(user_request="Trip to Paris", travellers=0)

    with pytest.raises(ValidationError):
        TravelPlanRequest(user_request="Trip to Paris", budget=-100)

    with pytest.raises(ValidationError):
        TravelPlanRequest(user_request="Trip to Paris", currency="12$")

    with pytest.raises(ValidationError):
        TravelPlanRequest(user_request="Trip to Paris", thread_id="bad id with spaces!")


def test_estimated_expenses_computes_deterministic_total() -> None:
    expenses = EstimatedExpenses(
        currency="USD",
        flights=420.50,
        accommodation=300.00,
        food=125.25,
        activities=80.00,
        local_transport=45.00,
        other=10.00,
        total=999999.00,  # Must be recomputed deterministically
    )
    assert expenses.total == 980.75
