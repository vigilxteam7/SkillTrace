"""SkillTrace application factory.

Run locally with:  python run.py
Run in production: gunicorn "backend:create_app()"
"""
from __future__ import annotations

import logging
import os
import time
from datetime import datetime, timezone
from pathlib import Path

from flask import Flask, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user

from backend.extensions import db, login_manager
from backend.navigation import nav_for, pending_request_count
from backend.security import apply_security_headers, csrf_token, validate_csrf
from backend.services.competency_map import (
    CATEGORIES,
    DIMENSION_CODES,
    DIMENSIONS,
    INTEREST_OPTIONS,
    LEVELS,
    category_label,
    dimension_label,
)
from config import get_config, is_placeholder_secret

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def _onboarding_complete(user) -> bool:
    """True for mentors and for students who finished or skipped onboarding."""
    if not getattr(user, "is_authenticated", False):
        return False
    from backend.controllers import onboarding_controller

    return onboarding_controller.is_complete(user)


def _check_production_settings(app: Flask, is_production: bool) -> None:
    """Refuse to boot production with a placeholder secret, and warn about SQLite.

    These checks exist so a deployment fails loudly at start-up instead of
    silently serving an app whose sessions break after every restart.
    """
    if not is_production:
        return

    if is_placeholder_secret(app.config["SECRET_KEY"]):
        # Do not echo the offending value into the logs.
        raise RuntimeError(
            "SECRET_KEY is missing, too short, or a known placeholder (this includes "
            "the example value in .env.example). Generate a random one with: "
            "python -c \"import secrets; print(secrets.token_hex(32))\" "
            "and set it as an environment variable."
        )

    if app.config["SQLALCHEMY_DATABASE_URI"].startswith("sqlite"):
        app.logger.warning(
            "Running in production with SQLite at %s. On hosts with an ephemeral "
            "filesystem (Render/Railway free plans) this file is deleted on every "
            "deploy, restart and spin-down. See docs/deployment-guide.md for the "
            "SQLite vs PostgreSQL trade-off.",
            app.config["SQLALCHEMY_DATABASE_URI"],
        )


def _initialise_database(app: Flask) -> None:
    """Create tables and, on a first run, seed the demo content.

    Seeding is automatic and idempotent: an empty database is filled, an existing
    one is left alone. No shell command is ever required on the host. A short
    retry loop covers a managed database that is still waking up when the first
    web worker starts (a cold start on a free plan).
    """
    attempts = 3
    for attempt in range(1, attempts + 1):
        try:
            with app.app_context():
                db.create_all()
                from backend.services.schema_service import ensure_schema

                schema_summary = ensure_schema()
                if schema_summary["added"] or schema_summary["legacy_marked"]:
                    app.logger.info("Schema upgrade applied: %s", schema_summary)
                if not app.config.get("TESTING"):
                    from backend.services.seed_service import seed_all

                    # The catalogue (questions, challenges, opportunities) is app
                    # content: it is always filled on an empty database.
                    # SEED_DEMO_DATA only controls the demo student/mentor
                    # accounts, which is handled inside seed_all().
                    summary = seed_all()
                    app.logger.info("Database ready · seed summary: %s", summary)
                else:
                    app.logger.info("Database ready · testing mode, no seeding")
            return
        except Exception as exc:  # pragma: no cover - only hit on a real outage
            if attempt == attempts:
                app.logger.error(
                    "Could not initialise the database after %s attempts: %s", attempts, exc
                )
                raise
            app.logger.warning(
                "Database not reachable yet (attempt %s/%s): %s — retrying", attempt, attempts, exc
            )
            time.sleep(2 * attempt)


def create_app(config_name: str | None = None) -> Flask:
    config_name = config_name or os.environ.get("FLASK_ENV", "development")
    is_production = config_name == "production"

    app = Flask(
        __name__,
        template_folder=str(PROJECT_ROOT / "frontend" / "src"),
        static_folder=str(PROJECT_ROOT / "frontend" / "public"),
        static_url_path="/static",
        instance_path=str(PROJECT_ROOT / "instance"),
    )
    app.config.from_object(get_config(config_name))
    _check_production_settings(app, is_production)

    Path(app.config["UPLOAD_FOLDER"]).mkdir(parents=True, exist_ok=True)
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)

    _register_blueprints(app)
    _register_jinja(app)
    _register_errors(app)
    _register_request_hooks(app)

    _initialise_database(app)

    return app


def _register_blueprints(app: Flask) -> None:
    from backend.routes import register_blueprints

    register_blueprints(app)


def _register_jinja(app: Flask) -> None:
    app.jinja_env.globals.update(
        csrf_token=csrf_token,
        DIMENSIONS=DIMENSIONS,
        DIMENSION_CODES=DIMENSION_CODES,
        LEVELS=LEVELS,
        CATEGORIES=CATEGORIES,
        INTEREST_OPTIONS=INTEREST_OPTIONS,
        category_label=category_label,
        dimension_label=dimension_label,
        onboarding_complete=lambda: _onboarding_complete(current_user),
        nav_items=lambda: nav_for(current_user),
        pending_badge=lambda: pending_request_count(current_user),
        demo_data_enabled=app.config.get("SEED_DEMO_DATA", True),
    )

    @app.template_filter("datefmt")
    def datefmt(value, fmt: str = "%d %b %Y"):
        if not value:
            return "—"
        return value.strftime(fmt)

    @app.template_filter("timefmt")
    def timefmt(value, fmt: str = "%d %b, %H:%M"):
        if not value:
            return "—"
        return value.strftime(fmt)

    @app.template_filter("sentence")
    def sentence(value, limit: int = 160):
        """First complete sentence of a longer explanation, capped at ``limit``.

        Roadmap and matching reasons are two sentences long; lists show only the
        first so cards do not end in mid-word ellipses.
        """
        text = " ".join(str(value or "").split())
        if not text:
            return ""
        cut = text.find(". ")
        if cut != -1 and cut + 1 <= limit:
            return text[: cut + 1]
        if len(text) <= limit:
            return text
        trimmed = text[:limit].rsplit(" ", 1)[0]
        return f"{trimmed}…"

    @app.template_filter("ago")
    def ago(value):
        if not value:
            return "—"
        now = datetime.now(timezone.utc)
        moment = value if value.tzinfo else value.replace(tzinfo=timezone.utc)
        delta = now - moment
        seconds = int(delta.total_seconds())
        if seconds < 60:
            return "just now"
        if seconds < 3600:
            return f"{seconds // 60} min ago"
        if seconds < 86400:
            return f"{seconds // 3600} h ago"
        days = seconds // 86400
        if days == 1:
            return "yesterday"
        if days < 30:
            return f"{days} days ago"
        return moment.strftime("%d %b %Y")

    @app.template_filter("pct")
    def pct(value, total):
        if not total:
            return 0
        return round(value / total * 100)


def _register_request_hooks(app: Flask) -> None:
    @app.before_request
    def _csrf_guard():
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return None
        if request.endpoint and request.endpoint.startswith("static"):
            return None
        if app.config.get("TESTING"):
            return None
        if not validate_csrf():
            flash("Your session expired. Please try that action again.", "error")
            # Send the user back to the form they came from; if there is no
            # referrer, land on the public page instead of a redirect loop.
            return redirect(request.referrer or url_for("dashboard.landing"))
        return None

    @app.after_request
    def _headers(response):
        return apply_security_headers(response)

    @app.context_processor
    def _inject():
        return {
            "current_year": datetime.now().year,
            "app_name": "SkillTrace",
            "pending_count": pending_request_count(current_user) if current_user.is_authenticated else 0,
        }


def _register_errors(app: Flask) -> None:
    @app.errorhandler(400)
    def bad_request(error):
        return render_template("pages/errors/400.html", error=error), 400

    @app.errorhandler(403)
    def forbidden(error):
        return render_template("pages/errors/403.html", error=error), 403

    @app.errorhandler(404)
    def not_found(error):
        return render_template("pages/errors/404.html", error=error), 404

    @app.errorhandler(413)
    def too_large(error):
        flash("That file is larger than the 5 MB limit. Please compress it and try again.", "error")
        return redirect(request.referrer or url_for("dashboard.home"))

    @app.errorhandler(500)
    def server_error(error):  # pragma: no cover - defensive
        db.session.rollback()
        return render_template("pages/errors/500.html", error=error), 500
