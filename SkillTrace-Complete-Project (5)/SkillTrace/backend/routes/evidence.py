"""Evidence routes, including login-protected file access."""
from flask import (
    Blueprint, abort, current_app, flash, redirect, render_template,
    request, send_from_directory, url_for,
)
from flask_login import current_user

from backend.controllers import evidence_controller
from backend.extensions import db
from backend.models import Evidence
from backend.security import student_required
from backend.services.competency_map import DIMENSIONS
from backend.services.evaluation_service import VERIFICATION_QUESTIONS

bp = Blueprint("evidence", __name__, url_prefix="/evidence")


@bp.get("")
@student_required
def index():
    items = evidence_controller.list_evidence(current_user)
    verified = [e for e in items if e.verification_status == "verified"]
    return render_template(
        "pages/evidence/index.html",
        items=items,
        verified=verified,
        pending=[e for e in items if e.verification_status != "verified"],
    )


@bp.route("/new", methods=("GET", "POST"))
@student_required
def new():
    if request.method == "POST":
        evidence, error = evidence_controller.create_evidence(
            current_user, request.form, request.files.get("file"), current_app.config
        )
        if error:
            flash(error, "error")
        else:
            flash(
                "Evidence saved. Now answer three follow-up questions — an upload alone is never "
                "treated as proof of skill.",
                "info",
            )
            return redirect(url_for("evidence.detail", evidence_id=evidence.id))

    return render_template(
        "pages/evidence/new.html",
        dimensions=DIMENSIONS,
        item_types=[
            ("project", "Project / build"),
            ("document", "Document or report"),
            ("image", "Image or photo"),
            ("link", "Link to a hosted project"),
        ],
    )


def _owned(evidence_id: int) -> Evidence:
    evidence = db.session.get(Evidence, evidence_id)
    if not evidence:
        abort(404)
    if evidence.user_id != current_user.id:
        abort(403)
    return evidence


@bp.get("/<int:evidence_id>")
@student_required
def detail(evidence_id: int):
    evidence = _owned(evidence_id)
    return render_template(
        "pages/evidence/detail.html",
        evidence=evidence,
        questions=VERIFICATION_QUESTIONS,
    )


@bp.post("/<int:evidence_id>/verify")
@student_required
def verify(evidence_id: int):
    evidence = _owned(evidence_id)
    outcome = evidence_controller.verify(evidence, request.form)
    flash(outcome["note"], "success" if outcome["status"] == "verified" else "info")
    return redirect(url_for("evidence.detail", evidence_id=evidence.id))


@bp.get("/<int:evidence_id>/file")
@student_required
def download(evidence_id: int):
    evidence = _owned(evidence_id)
    if not evidence.file_stored_name:
        abort(404)
    return send_from_directory(
        current_app.config["UPLOAD_FOLDER"],
        evidence.file_stored_name,
        as_attachment=True,
        download_name=evidence.file_name or "evidence",
    )
