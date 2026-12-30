"""Growth roadmap routes."""
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user

from backend.controllers import roadmap_controller
from backend.security import student_required

bp = Blueprint("roadmap", __name__, url_prefix="/roadmap")


@bp.get("")
@student_required
def index():
    return render_template("pages/roadmap/index.html", **roadmap_controller.overview(current_user))


@bp.post("/<int:item_id>/status")
@student_required
def set_status(item_id: int):
    ok, message = roadmap_controller.set_status(
        current_user, item_id, request.form.get("status") or ""
    )
    flash(message, "success" if ok else "error")
    next_url = request.form.get("next") or ""
    if next_url.startswith("/") and not next_url.startswith("//"):
        return redirect(next_url)
    return redirect(url_for("roadmap.index"))
