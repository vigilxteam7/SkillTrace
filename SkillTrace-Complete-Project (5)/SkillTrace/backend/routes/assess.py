"""Adaptive assessment routes."""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from backend.controllers import assess_controller
from backend.extensions import db
from backend.models import AssessmentSession, Question
from backend.security import student_required
from backend.services import assessment_engine
from backend.services.competency_map import CATEGORY_BY_CODE

bp = Blueprint("assess", __name__)


@bp.get("/assess")
@student_required
def index():
    return render_template(
        "pages/assess/index.html",
        cards=assess_controller.category_cards(current_user),
    )


@bp.post("/assess/start")
@student_required
def start():
    category = request.form.get("category") or ""
    if category not in CATEGORY_BY_CODE:
        abort(400)
    session_obj = assess_controller.start(
        current_user, category, request.form.get("self_rating") or "comfortable"
    )
    return redirect(url_for("assess.session_view", session_id=session_obj.id))


def _load(session_id: int) -> AssessmentSession:
    session_obj = db.session.get(AssessmentSession, session_id)
    if not session_obj or session_obj.user_id != current_user.id:
        abort(404)
    return session_obj


@bp.get("/assess/session/<int:session_id>")
@student_required
def session_view(session_id: int):
    session_obj = _load(session_id)
    if session_obj.status != "in_progress":
        return redirect(url_for("assess.result", session_id=session_obj.id))

    question = db.session.get(Question, session_obj.current_question_id) if session_obj.current_question_id else None
    if question is None:
        assessment_engine.complete_session(session_obj)
        return redirect(url_for("assess.result", session_id=session_obj.id))

    last_response = session_obj.responses[-1] if session_obj.responses else None
    return render_template(
        "pages/assess/session.html",
        session=session_obj,
        question=question,
        category=CATEGORY_BY_CODE.get(session_obj.category, {}),
        last_response=last_response,
        answered=session_obj.question_count,
        total=session_obj.question_count + 1,
    )


@bp.post("/assess/session/<int:session_id>")
@student_required
def session_answer(session_id: int):
    session_obj = _load(session_id)
    if session_obj.status != "in_progress":
        return redirect(url_for("assess.result", session_id=session_obj.id))

    outcome = assess_controller.handle_answer(session_obj, request.form)
    if outcome["finished"]:
        return redirect(url_for("assess.result", session_id=session_obj.id))
    return redirect(url_for("assess.session_view", session_id=session_obj.id))


@bp.get("/assess/result/<int:session_id>")
@student_required
def result(session_id: int):
    session_obj = _load(session_id)
    if session_obj.status != "completed" or not session_obj.result:
        flash("That assessment is still in progress.", "info")
        return redirect(url_for("assess.session_view", session_id=session_obj.id))
    return render_template(
        "pages/assess/result.html",
        session=session_obj,
        result=session_obj.result,
        category=CATEGORY_BY_CODE.get(session_obj.category, {}),
    )
