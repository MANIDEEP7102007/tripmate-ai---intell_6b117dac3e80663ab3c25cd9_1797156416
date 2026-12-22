"""Tests for FastAPI application initialization and POST /api/plan (WBS 2.1.2)."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.main import create_app


def test_post_plan_valid_request_returns_honest_pending_workflow_response() -> None:
    client = TestClient(create_app())
    response = client.post(
        "/api/plan",
        json={
            "user_request": "Plan a 4-day trip from Hyderabad to Goa for 2 people",
            "origin": "Hyderabad",
            "destination": "Goa",
            "departure_date": "2027-02-10",
            "return_date": "2027-02-14",
            "travellers": 2,
            "budget": 1200,
            "currency": "usd",
            "preferences": ["beaches", "seafood"],
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["thread_id"].startswith("trip-")
    assert body["status"] == "pending_workflow"
    assert body["flight_status"] == "not_run"
    assert body["hotel_status"] == "not_run"
    assert body["flight_results"] == []
    assert body["hotel_results"] == []
    assert body["normalized_request"]["currency"] == "USD"
    assert len(body["warnings"]) >= 1


def test_post_plan_preserves_caller_thread_id() -> None:
    client = TestClient(create_app())
    response = client.post(
        "/api/plan",
        json={
            "user_request": "3-day heritage trip to Hampi",
            "thread_id": "custom_thread_01",
        },
    )
    assert response.status_code == 200
    assert response.json()["thread_id"] == "custom_thread_01"


def test_post_plan_rejects_empty_and_invalid_inputs_with_422() -> None:
    client = TestClient(create_app())

    empty_resp = client.post("/api/plan", json={"user_request": "   "})
    assert empty_resp.status_code == 422

    bad_dates = client.post(
        "/api/plan",
        json={
            "user_request": "Trip to Kerala",
            "departure_date": "2027-05-10",
            "return_date": "2027-05-05",
        },
    )
    assert bad_dates.status_code == 422

    bad_budget = client.post(
        "/api/plan",
        json={"user_request": "Trip to Kerala", "budget": 0},
    )
    assert bad_budget.status_code == 422
