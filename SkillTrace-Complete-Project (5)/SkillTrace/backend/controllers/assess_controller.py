"""Adaptive assessment flow controller."""
from __future__ import annotations

from backend.extensions import db
from backend.models import AssessmentSession, Question
from backend.services import activity_service, assessment_engine
from backend.services.competency_map import CATEGORY_BY_CODE


def category_cards(user) -> list[dict]:
    rows = []
    for code, category in CATEGORY_BY_CODE.items():
        bank = Question.query.filter_by(category=code).count()
        last = (
            AssessmentSession.query.filter_by(user_id=user.id, category=code, status="completed")
            .order_by(AssessmentSession.completed_at.desc())
            .first()
        )
        rows.append(
            {
                "code": code,
                "label": category["label"],
                "blurb": category["blurb"],
                "dimension": category["dimension"],
                "bank_size": bank,
                "last_result": last,
            }
        )
    return rows


def start(user, category: str, self_rating: str) -> AssessmentSession:
    session = assessment_engine.start_session(user, category, self_rating)
    activity_service.log(
        user.id, "assessment",
        f"Started a {CATEGORY_BY_CODE.get(category, {}).get('label', category)} assessment",
    )
    return session


def handle_answer(session: AssessmentSession, form) -> dict:
    """Submit one answer; returns state the route needs to redirect correctly."""
    question = db.session.get(Question, session.current_question_id)
    if question is None:
        return {"finished": True}

    answer_index = form.get("answer_index")
    answer_text = form.get("answer_text")
    response = assessment_engine.submit_answer(
        session, question,
        answer_index=int(answer_index) if answer_index not in (None, "") else None,
        answer_text=answer_text,
    )

    if assessment_engine.should_finish(session):
        result = assessment_engine.complete_session(session)
        activity_service.log(
            session.user_id, "assessment",
            f"Completed an adaptive assessment — {result['question_count']} questions, "
            f"{result['accuracy']}% correct",
        )
        return {"finished": True, "session": session, "result": result, "response": response}

    assessment_engine.next_question(session)
    return {"finished": False, "session": session, "response": response}
