"""Travel planning API routes (WBS 2.1.2)."""

from __future__ import annotations

from typing import Protocol
from uuid import uuid4

from fastapi import APIRouter, Depends

from app.schemas.travel import TravelPlanRequest, TravelPlanResponse

router = APIRouter(prefix="/api", tags=["travel"])


class WorkflowRunner(Protocol):
    """Interface for executing the multi-agent travel planning workflow.

    M4/M1 should provide the compiled LangGraph runner via FastAPI dependency
    override or by replacing `get_workflow_runner`.
    """

    def run(self, request: TravelPlanRequest, thread_id: str) -> TravelPlanResponse: ...


class PlaceholderWorkflowRunner:
    """Honest default runner used before the LangGraph workflow (WBS 3.1-3.3) is wired in."""

    def run(self, request: TravelPlanRequest, thread_id: str) -> TravelPlanResponse:
        normalized = request.model_dump(mode="json")
        normalized["thread_id"] = thread_id
        return TravelPlanResponse(
            thread_id=thread_id,
            status="pending_workflow",
            normalized_request=normalized,
            flight_results=[],
            flight_status="not_run",
            hotel_results=[],
            hotel_status="not_run",
            itinerary=[],
            estimated_expenses=None,
            recommendations=[],
            warnings=[
                "Request validated and normalized, but the multi-agent LangGraph workflow "
                "(WBS 3.1-3.3) is not connected yet. No live flight, hotel, or itinerary data was generated."
            ],
            errors=[],
        )


def get_workflow_runner() -> WorkflowRunner:
    """FastAPI dependency returning the active workflow runner."""
    return PlaceholderWorkflowRunner()


@router.post("/plan", response_model=TravelPlanResponse)
def create_travel_plan(
    payload: TravelPlanRequest,
    runner: WorkflowRunner = Depends(get_workflow_runner),
) -> TravelPlanResponse:
    """Validate and process a natural-language travel planning request."""
    thread_id = payload.thread_id or f"trip-{uuid4().hex[:12]}"
    return runner.run(payload, thread_id=thread_id)
