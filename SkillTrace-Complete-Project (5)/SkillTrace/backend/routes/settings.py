"""Account settings for students and mentors."""
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from backend.controllers import settings_controller
from backend.services.competency_map import DIMENSIONS, INTEREST_OPTIONS
from backend.services.seed_service import DATA_DIR

bp = Blueprint("settings", __name__, url_prefix="/settings")


@bp.get("")
@login_required
def index():
    return render_template(
        "pages/settings/index.html",
        dimensions=DIMENSIONS,
        interest_options=INTEREST_OPTIONS,
        demo_mode=bool(current_user.is_demo),
    )


@bp.post("")
@login_required
def update():
    ok, message = settings_controller.update_profile(current_user, request.form)
    flash(message, "success" if ok else "error")
    return redirect(url_for("settings.index"))


@bp.post("/password")
@login_required
def password():
    ok, message = settings_controller.change_password(current_user, request.form)
    flash(message, "success" if ok else "error")
    return redirect(url_for("settings.index"))
