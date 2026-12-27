"""Complementary collaborator matching routes."""
from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user

from backend.controllers import collaborator_controller
from backend.security import student_required

bp = Blueprint("collaborators", __name__, url_prefix="/collaborators")


@bp.get("")
@student_required
def index():
    return render_template("pages/collaborators/index.html", **collaborator_controller.overview(current_user))


@bp.post("/<int:student_id>/request")
@student_required
def send_request(student_id: int):
    ok, message = collaborator_controller.send_request(
        current_user, student_id,
        request.form.get("message") or "",
        request.form.get("project_idea") or "",
    )
    flash(message, "success" if ok else "error")
    return redirect(url_for("collaborators.index"))


@bp.post("/requests/<int:request_id>/respond")
@student_required
def respond(request_id: int):
    ok, message = collaborator_controller.respond(
        current_user, request_id, request.form.get("decision") or ""
    )
    flash(message, "success" if ok else "error")
    return redirect(url_for("collaborators.index"))
