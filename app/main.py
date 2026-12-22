"""FastAPI application entry point (WBS 2.1.1).

Run locally with:
    uvicorn app.main:app --reload
"""

from __future__ import annotations

from fastapi import FastAPI

from app.api.routes import router as travel_router
from app.config import get_settings


def create_app() -> FastAPI:
    """Create and configure the TripMate AI FastAPI application."""
    settings = get_settings()
    application = FastAPI(
        title=settings.app_name,
        description="Intelligent Multi-Agent Travel Planning and Recommendation System",
        version="0.1.0",
        debug=settings.app_debug,
    )

    # WBS 2.1.2: Travel planning API routes
    application.include_router(travel_router)

    # Extension points for team owners:
    # - M3 (WBS 2.2): Register centralized exception handlers and GET /health router here.
    # - M1 (WBS 4.1-4.2): Mount static files and Jinja2 web interface routes here.

    return application


app = create_app()
