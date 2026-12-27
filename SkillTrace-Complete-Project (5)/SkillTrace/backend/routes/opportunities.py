"""Opportunity discovery routes."""
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user

from backend.controllers import opportunity_controller
from backend.security import student_required

bp = Blueprint("opportunities", __name__, url_prefix="/opportunities")


@bp.get("")
@student_required
def index():
    opp_type = request.args.get("type") or None
    saved_only = request.args.get("saved") == "1"
    return render_template(
        "pages/opportunities/index.html",
        **opportunity_controller.overview(current_user, opp_type, saved_only),
    )


@bp.post("/<int:opportunity_id>/save")
@student_required
def toggle_save(opportunity_id: int):
    ok, message = opportunity_controller.toggle_save(
        current_user, opportunity_id, request.form.get("note") or ""
    )
    flash(message, "success" if ok else "error")
    return redirect(request.referrer or url_for("opportunities.index"))
