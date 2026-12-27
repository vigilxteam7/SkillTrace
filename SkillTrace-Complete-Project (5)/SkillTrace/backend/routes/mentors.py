"""Mentor discovery and consent-based requests."""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user

from backend.controllers import mentor_controller
from backend.security import student_required

bp = Blueprint("mentors", __name__, url_prefix="/mentors")


@bp.get("")
@student_required
def index():
    return render_template("pages/mentors/index.html", **mentor_controller.list_mentors(current_user))


@bp.get("/requests")
@student_required
def requests_view():
    return render_template("pages/mentors/index.html", tab="requests",
                           **mentor_controller.list_mentors(current_user))


@bp.get("/<int:mentor_id>")
@student_required
def detail(mentor_id: int):
    context = mentor_controller.detail(current_user, mentor_id)
    if not context:
        abort(404)
    return render_template("pages/mentors/detail.html", **context)


@bp.post("/<int:mentor_id>/request")
@student_required
def send_request(mentor_id: int):
    ok, message = mentor_controller.send_request(
        current_user, mentor_id,
        request.form.get("message") or "",
        request.form.get("focus_area") or "",
    )
    flash(message, "success" if ok else "error")
    return redirect(url_for("mentors.detail", mentor_id=mentor_id) if not ok
                    else url_for("mentors.index"))


@bp.post("/requests/<int:request_id>/withdraw")
@student_required
def withdraw(request_id: int):
    ok, message = mentor_controller.withdraw(current_user, request_id)
    flash(message, "success" if ok else "error")
    return redirect(url_for("mentors.requests_view"))
