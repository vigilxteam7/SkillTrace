"""Mentor / faculty dashboard."""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user

from backend.controllers import mentor_portal_controller
from backend.security import mentor_required

bp = Blueprint("mentor_portal", __name__, url_prefix="/mentor")


@bp.get("")
@mentor_required
def home():
    return render_template("pages/mentor/dashboard.html", **mentor_portal_controller.dashboard(current_user))


@bp.get("/requests")
@mentor_required
def requests_view():
    return render_template("pages/mentor/requests.html", **mentor_portal_controller.requests_view(current_user))


@bp.post("/requests/<int:request_id>/respond")
@mentor_required
def respond(request_id: int):
    ok, message = mentor_portal_controller.respond(
        current_user, request_id, request.form.get("decision") or "",
        request.form.get("note") or "",
    )
    flash(message, "success" if ok else "error")
    return redirect(url_for("mentor_portal.requests_view"))


@bp.get("/mentees")
@mentor_required
def mentees():
    context = mentor_portal_controller.dashboard(current_user)
    return render_template("pages/mentor/mentees.html", **context)


@bp.get("/mentees/<int:student_id>")
@mentor_required
def mentee_detail(student_id: int):
    context = mentor_portal_controller.mentee_view(current_user, student_id)
    if not context:
        abort(403)
    return render_template("pages/mentor/mentee-detail.html", **context)
