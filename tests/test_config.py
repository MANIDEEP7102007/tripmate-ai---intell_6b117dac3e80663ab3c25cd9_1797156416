"""Tests for environment configuration and PostgreSQL connectivity helpers (WBS 1.2)."""

from __future__ import annotations

from app.config import Settings
from app.database.connection import check_postgres_connection


def test_placeholder_credentials_are_not_treated_as_configured() -> None:
    settings = Settings(
        _env_file=None,
        groq_api_key="replace_with_groq_api_key",
        aviationstack_api_key="your_key_here",
        tavily_api_key="   ",
        database_url="postgresql://username:password@localhost:5432/tripmate_ai",
    )
    report = settings.validate_environment()
    assert report.credentials == {
        "groq": False,
        "aviationstack": False,
        "tavily": False,
        "database": False,
    }
    assert report.ready_for_live_calls is False
    assert settings.get_database_url() is None


def test_real_like_credentials_report_presence_without_leaking_values() -> None:
    secret_val = "gsk_super_secret_test_value_12345"
    db_val = "postgresql://tripuser:supersecret@db.internal:5432/tripmate"
    settings = Settings(
        _env_file=None,
        groq_api_key=secret_val,
        aviationstack_api_key="av_key_123",
        tavily_api_key="tvly_key_456",
        database_url=db_val,
    )
    report = settings.validate_environment()
    assert report.ready_for_live_calls is True
    assert set(report.configured_services) == {"groq", "aviationstack", "tavily", "database"}
    assert report.missing_services == []

    serialized = report.model_dump_json()
    assert secret_val not in serialized
    assert "supersecret" not in serialized


def test_check_postgres_unconfigured() -> None:
    result = check_postgres_connection(None)
    assert result.configured is False
    assert result.connected is False
    assert result.status == "unconfigured"


def test_check_postgres_invalid_url_does_not_echo_secret() -> None:
    bad_url = "mysql://admin:topsecret@localhost:3306/db"
    result = check_postgres_connection(bad_url)
    assert result.configured is True
    assert result.connected is False
    assert result.status == "invalid_url"
    assert "topsecret" not in result.message
    assert bad_url not in result.message


def test_check_postgres_unreachable_does_not_leak_credentials() -> None:
    # Port 1 on localhost should fail fast without leaking the password.
    bad_url = "postgresql://tripuser:verysecretpassword@127.0.0.1:1/tripmate"
    result = check_postgres_connection(bad_url, timeout_seconds=1)
    assert result.configured is True
    assert result.connected is False
    assert result.status == "unreachable"
    assert "verysecretpassword" not in result.message
