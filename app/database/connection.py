"""PostgreSQL connectivity verification helpers (WBS 1.2.2).

LangGraph PostgreSQL checkpointing (WBS 3.3.2) is owned by M5 and should
live in a dedicated module (e.g. `app/database/checkpointer.py`) using
`Settings.get_database_url()`.
"""

from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel

DatabaseState = Literal["connected", "unconfigured", "invalid_url", "unreachable", "driver_unavailable"]


class DatabaseStatus(BaseModel):
    """Secret-free result of a PostgreSQL connectivity check."""

    configured: bool
    connected: bool
    status: DatabaseState
    message: str


def check_postgres_connection(
    database_url: Optional[str],
    timeout_seconds: int = 5,
) -> DatabaseStatus:
    """Verify PostgreSQL connectivity using a short `SELECT 1` probe.

    Never echoes `database_url` or credentials in the returned message.
    """
    if not database_url or not database_url.strip():
        return DatabaseStatus(
            configured=False,
            connected=False,
            status="unconfigured",
            message="DATABASE_URL is not configured.",
        )

    cleaned = database_url.strip()
    if not (cleaned.startswith("postgresql://") or cleaned.startswith("postgres://")):
        return DatabaseStatus(
            configured=True,
            connected=False,
            status="invalid_url",
            message="DATABASE_URL must use the postgresql:// or postgres:// scheme.",
        )

    try:
        import psycopg
    except ImportError:
        return DatabaseStatus(
            configured=True,
            connected=False,
            status="driver_unavailable",
            message="psycopg driver is not installed in the current environment.",
        )

    try:
        with psycopg.connect(cleaned, connect_timeout=timeout_seconds) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                cur.fetchone()
        return DatabaseStatus(
            configured=True,
            connected=True,
            status="connected",
            message="PostgreSQL connection verified.",
        )
    except Exception as exc:
        # Expose only the exception type so credentials/hosts in driver messages cannot leak.
        return DatabaseStatus(
            configured=True,
            connected=False,
            status="unreachable",
            message=f"PostgreSQL connection failed ({type(exc).__name__}).",
        )
