"""Landing page, entry-experience chooser and the student dashboard."""
from flask import Blueprint, redirect, render_template, url_for
from flask_login import current_user, login_required

from backend.controllers import dashboard_controller
from backend.models import User
from backend.services.competency_map import CATEGORIES

bp = Blueprint("dashboard", __name__)


PUBLIC_HEALTH_ERROR = "database unavailable"


def _database_ping() -> None:
    """Run the cheapest possible query. Raises if the database is unreachable."""
    from sqlalchemy import text

    from backend.extensions import db

    db.session.execute(text("SELECT 1"))


@bp.get("/healthz")
def healthz():
    """Liveness/readiness probe used by Render/Railway health checks.

    Returns 200 only when the database answers, so a broken DATABASE_URL shows up
    as a failed check instead of a half-working site.

    On failure the exception is written to the server log and the response stays
    deliberately generic: this endpoint is public, and driver messages can contain
    hostnames, usernames or connection strings.
    """
    from flask import current_app

    from backend.extensions import db

    try:
        _database_ping()
    except Exception:  # pragma: no cover - exercised by tests via monkeypatch
        current_app.logger.exception("Health check failed: the database is not reachable")
        try:
            db.session.rollback()
        except Exception:  # pragma: no cover - the session may already be gone
            pass
        return {"status": "error", "message": PUBLIC_HEALTH_ERROR}, 503
    return {"status": "ok", "database": "ok"}


@bp.get("/")
def landing():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.home"))
    demo_users = User.query.filter_by(is_demo=True).limit(4).all()
    return render_template("pages/landing.html", demo_users=demo_users, categories=CATEGORIES)


@bp.get("/start")
@login_required
def start():
    return render_template("pages/start.html", categories=CATEGORIES)


@bp.get("/dashboard")
@login_required
def home():
    if current_user.role == "mentor":
        return redirect(url_for("mentor_portal.home"))
    from backend.controllers import onboarding_controller

    # First-time students finish the guided setup before they land on the
    # dashboard. Optional steps can be skipped from inside onboarding, and the
    # step is saved, so this redirect can never loop with /onboarding.
    if not onboarding_controller.is_complete(current_user):
        return redirect(url_for("onboarding.start"))
    context = dashboard_controller.student_dashboard(current_user)
    return render_template("pages/dashboard.html", **context)
