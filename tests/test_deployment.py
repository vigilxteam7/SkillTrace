"""Tests for the deployment-critical behaviour.

These cover the things that break a first deployment and are easy to get wrong:
database URLs from a managed host, pool settings, the production secret guard,
the seeding rules, and the health endpoint a platform probes.
"""
import logging
from pathlib import Path

import pytest

from backend import create_app
from backend.extensions import db
from backend.models import Challenge, Opportunity, Question, User
from backend.routes import dashboard as dashboard_routes
from backend.services.seed_service import seed_all
from config import (
    DEV_SECRET_PLACEHOLDER,
    _engine_options,
    _normalise_db_url,
    is_placeholder_secret,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ENV_EXAMPLE = PROJECT_ROOT / ".env.example"


def _env_example_secret() -> str:
    """Read the SECRET_KEY placeholder straight out of .env.example.

    Reading it keeps the regression test honest: if somebody edits the example
    file, this test starts failing the moment the new value would slip through
    the production guard.
    """
    for line in ENV_EXAMPLE.read_text(encoding="utf-8").splitlines():
        if line.strip().startswith("SECRET_KEY="):
            return line.split("=", 1)[1].strip()
    raise AssertionError("SECRET_KEY is not documented in .env.example")


@pytest.mark.parametrize(
    "raw, expected",
    [
        ("postgres://u:p@host:5432/db", "postgresql+psycopg2://u:p@host:5432/db"),
        ("postgresql://u:p@host/db", "postgresql+psycopg2://u:p@host/db"),
        ("postgresql://u:p@host/db?sslmode=require", "postgresql+psycopg2://u:p@host/db?sslmode=require"),
        # A driver that is already named must be left untouched.
        ("postgresql+psycopg2://u:p@host/db", "postgresql+psycopg2://u:p@host/db"),
        ("sqlite:////tmp/demo.db", "sqlite:////tmp/demo.db"),
    ],
)
def test_database_url_is_normalised(raw, expected):
    assert _normalise_db_url(raw) == expected


def test_postgres_gets_pool_pre_ping_but_sqlite_does_not():
    assert _engine_options("sqlite:///instance/skilltrace.db") == {}
    options = _engine_options("postgresql+psycopg2://u:p@host/db")
    assert options["pool_pre_ping"] is True
    assert options["pool_recycle"] < 300


def test_production_refuses_the_development_secret(monkeypatch):
    monkeypatch.delenv("SECRET_KEY", raising=False)
    with pytest.raises(RuntimeError):
        create_app("production")


@pytest.mark.parametrize(
    "placeholder",
    [
        DEV_SECRET_PLACEHOLDER,
        "replace-me-with-a-long-random-string",
        "REPLACE-ME-WITH-A-LONG-RANDOM-STRING",
        "change-me-please-this-is-long",
        "CHANGE_ME_please_this_is_long",
        "your-secret-key-here",
        "not-a-secret-but-long-enough",
        "placeholder-value-that-is-long",
        "short",
        "testing",
    ],
)
def test_placeholder_secret_detection(placeholder):
    assert is_placeholder_secret(placeholder) is True


@pytest.mark.parametrize(
    "random_key",
    [
        "8f2c1d4b6a9e8f0c3b7d5a2e9c4f1b8d7a3e6c9f2b5d8a1e4c7f0b3d6a9e2c5f",
        "Zx9_q2Wm7Lp4Rt8Yv3Nb6Kc1",
        "x" * 64,
    ],
)
def test_real_random_keys_are_not_rejected(random_key):
    """The guard must not punish a genuine key: a false positive blocks a deploy."""
    assert is_placeholder_secret(random_key) is False


def test_production_rejects_the_env_example_placeholder(monkeypatch, tmp_path):
    """REGRESSION: the .env.example placeholder used to pass the guard.

    It is longer than 16 characters and does not start with "dev-only", so the
    old check accepted it — production could start with a repository value that
    anybody can read.
    """
    placeholder = _env_example_secret()
    assert placeholder, "the example file should document a placeholder value"
    monkeypatch.setenv("SECRET_KEY", placeholder)
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'placeholder.db'}")

    with pytest.raises(RuntimeError) as error:
        create_app("production")
    assert "placeholder" in str(error.value).lower()


def test_production_boots_once_the_env_example_value_is_replaced(monkeypatch, tmp_path):
    """The same file with a real key must work — the guard rejects values, not files."""
    monkeypatch.setenv("SECRET_KEY", "Zx9_q2Wm7Lp4Rt8Yv3Nb6Kc1")
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'fresh.db'}")
    application = create_app("production")
    assert application.config["SECRET_KEY"] == "Zx9_q2Wm7Lp4Rt8Yv3Nb6Kc1"


def test_production_accepts_a_real_secret(monkeypatch, tmp_path):
    monkeypatch.setenv("SECRET_KEY", "x" * 64)
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'prod.db'}")
    application = create_app("production")
    assert application.config["SESSION_COOKIE_SECURE"] is True
    assert application.config["DEBUG"] is False


def test_health_endpoint_reports_a_working_database(client):
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.get_json() == {"status": "ok", "database": "ok"}


def test_health_endpoint_hides_database_errors(monkeypatch, client, caplog):
    """A public health check must return 503 with a generic body, not a traceback.

    Driver messages can carry hostnames, usernames or the full connection string.
    """
    secret_detail = (
        "could not connect to server: host=db.internal user=skilltrace "
        "password=hunter2 connection string=postgresql://skilltrace:hunter2@db.internal/skilltrace"
    )

    def failing_ping():
        raise RuntimeError(secret_detail)

    monkeypatch.setattr(dashboard_routes, "_database_ping", failing_ping)

    with caplog.at_level(logging.ERROR):
        response = client.get("/healthz")

    assert response.status_code == 503
    body = response.get_json()
    assert body == {"status": "error", "message": "database unavailable"}

    raw = response.get_data(as_text=True)
    for leak in ("hunter2", "db.internal", "postgresql://", "could not connect", "RuntimeError"):
        assert leak not in raw
    assert body["message"] == dashboard_routes.PUBLIC_HEALTH_ERROR

    # The full exception is still recorded server-side for the operator.
    logged = caplog.text
    assert "Health check failed" in logged
    assert "hunter2" in logged


def test_catalogue_seeding_is_idempotent(app):
    """A second boot must not duplicate the question/challenge/opportunity bank."""
    with app.app_context():
        before = (Question.query.count(), Challenge.query.count(), Opportunity.query.count())
        summary = seed_all()          # the fixtures already seeded the catalogue
        after = (Question.query.count(), Challenge.query.count(), Opportunity.query.count())

    assert before == after
    assert summary["questions"] == 0
    assert summary["challenges"] == 0
    assert summary["opportunities"] == 0


def test_demo_accounts_are_never_seeded_in_tests(app):
    """TestingConfig disables demo data, so the suite never depends on it."""
    with app.app_context():
        assert User.query.filter_by(is_demo=True).count() == 0


def test_testing_config_never_seeds(monkeypatch):
    """create_app('testing') must not write demo rows, even on an empty database."""
    application = create_app("testing")
    with application.app_context():
        assert Question.query.count() == 0
        assert User.query.count() == 0
