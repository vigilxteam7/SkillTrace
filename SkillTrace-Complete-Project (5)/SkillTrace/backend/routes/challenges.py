"""Practical challenge routes."""
from flask import (
    Blueprint, abort, current_app, flash, redirect, render_template, request, url_for,
)
from flask_login import current_user

from backend.controllers import challenge_controller
from backend.extensions import db
from backend.models import Challenge, ChallengeSubmission
from backend.security import student_required
from backend.services.competency_map import CATEGORIES, DIFFICULTY_LABELS

bp = Blueprint("challenges", __name__, url_prefix="/challenges")


@bp.get("")
@student_required
def index():
    category = request.args.get("category") or None
    difficulty = request.args.get("difficulty")
    rows = challenge_controller.list_challenges(
        current_user, category=category,
        difficulty=int(difficulty) if difficulty in ("1", "2", "3") else None,
    )
    return render_template(
        "pages/challenges/index.html",
        rows=rows,
        categories=CATEGORIES,
        difficulties=DIFFICULTY_LABELS,
        selected_category=category,
        selected_difficulty=difficulty,
        completed=len([r for r in rows if r["submission"]]),
    )


@bp.get("/<slug>")
@student_required
def detail(slug: str):
    challenge = Challenge.query.filter_by(slug=slug).first()
    if not challenge:
        abort(404)
    submissions = (
        ChallengeSubmission.query.filter_by(user_id=current_user.id, challenge_id=challenge.id)
        .order_by(ChallengeSubmission.created_at.desc())
        .all()
    )
    return render_template(
        "pages/challenges/detail.html",
        challenge=challenge,
        submissions=submissions,
        result=None,
    )


@bp.post("/<slug>/submit")
@student_required
def submit(slug: str):
    challenge = Challenge.query.filter_by(slug=slug).first()
    if not challenge:
        abort(404)

    outcome, error = challenge_controller.submit(
        current_user, challenge, request.form,
        request.files.get("file"), current_app.config,
    )
    if error:
        flash(error, "error")
        return redirect(url_for("challenges.detail", slug=slug))

    flash("Submission scored. See the rubric breakdown below.", "success")
    submissions = (
        ChallengeSubmission.query.filter_by(user_id=current_user.id, challenge_id=challenge.id)
        .order_by(ChallengeSubmission.created_at.desc())
        .all()
    )
    return render_template(
        "pages/challenges/detail.html",
        challenge=challenge,
        submissions=submissions,
        result=outcome["result"],
        just_submitted=True,
    )
