"""Tests for the rule-based adaptive assessment engine."""
import pytest

from backend.extensions import db
from backend.models import AssessmentSession, Question, SkillSignal
from backend.services import assessment_engine, profile_service


def _session(app, student, category="programming", rating="comfortable"):
    with app.app_context():
        return assessment_engine.start_session(student, category, rating)


def test_start_difficulty_respects_self_rating(app, student):
    with app.app_context():
        exploring = assessment_engine.start_session(student, "programming", "exploring")
        assert exploring.difficulty == 1
        comfortable = assessment_engine.start_session(student, "programming", "comfortable")
        assert comfortable.difficulty == 2


def test_correct_answers_raise_difficulty(app, student):
    with app.app_context():
        session = assessment_engine.start_session(student, "programming", "exploring")
        assert session.difficulty == 1

        first = db.session.get(Question, session.current_question_id)
        assessment_engine.submit_answer(session, first, answer_index=first.correct_index)
        assessment_engine.next_question(session)
        # One correct answer is not enough (rule R2: streak of two).
        assert session.difficulty == 1

        second = db.session.get(Question, session.current_question_id)
        assert second.id != first.id, "the same question must not be re-served"
        assessment_engine.submit_answer(session, second, answer_index=second.correct_index)
        assert session.difficulty >= 2


def test_wrong_answer_lowers_difficulty(app, student):
    with app.app_context():
        session = assessment_engine.start_session(student, "programming", "comfortable")
        assert session.difficulty == 2
        question = db.session.get(Question, session.current_question_id)
        wrong = (question.correct_index + 1) % len(question.options_list)
        assessment_engine.submit_answer(session, question, answer_index=wrong)
        assert session.difficulty == 1


def test_questions_are_never_repeated(app, student):
    with app.app_context():
        session = assessment_engine.start_session(student, "programming", "comfortable")
        seen = []
        for _ in range(6):
            if not session.current_question_id:
                break
            question = db.session.get(Question, session.current_question_id)
            seen.append(question.id)
            assessment_engine.submit_answer(session, question, answer_index=question.correct_index)
            assessment_engine.next_question(session)
        assert len(seen) == len(set(seen))


def test_short_answer_uses_keyword_rubric(app):
    with app.app_context():
        question = Question.query.filter_by(qtype="short_answer").first()
        strong = " ".join(question.expected_keywords + ["and", "so", "because", "therefore", "again"])
        awarded, matched, feedback = assessment_engine.score_response(question, answer_text=strong)
        assert awarded >= assessment_engine.CORRECT_THRESHOLD
        assert matched
        assert feedback

        empty_awarded, _, _ = assessment_engine.score_response(question, answer_text="")
        assert empty_awarded == 0.0


def test_session_completes_and_writes_signals(app, student):
    with app.app_context():
        session = assessment_engine.start_session(student, "programming", "comfortable")
        guard = 0
        while session.status == "in_progress" and guard < 20:
            guard += 1
            question = db.session.get(Question, session.current_question_id)
            if question.is_open_ended:
                assessment_engine.submit_answer(
                    session, question,
                    answer_text=" ".join(question.expected_keywords + ["because", "so", "then"]),
                )
            else:
                assessment_engine.submit_answer(session, question, answer_index=question.correct_index)
            if assessment_engine.should_finish(session):
                assessment_engine.complete_session(session)
            else:
                assessment_engine.next_question(session)

        assert session.status == "completed"
        assert session.question_count >= 5
        result = session.result
        assert result["competencies"]
        assert result["limitations"]  # limits are always disclosed
        assert len(result["limitations"]) >= 3
        assert result["method"].startswith("Rule-based")

        signals = SkillSignal.query.filter_by(user_id=student.id, source="assessment").all()
        assert signals, "assessment must create skill signals"
        assert all(0 <= signal.strength <= 1 for signal in signals)


def test_session_stops_before_frustration(app, student):
    """Three wrong answers at foundation level end the session early (rule R6)."""
    with app.app_context():
        session = assessment_engine.start_session(student, "programming", "exploring")
        guard = 0
        while session.status == "in_progress" and guard < 12:
            guard += 1
            question = db.session.get(Question, session.current_question_id)
            if question.is_open_ended:
                assessment_engine.submit_answer(session, question, answer_text="no idea")
            else:
                wrong = (question.correct_index + 1) % len(question.options_list)
                assessment_engine.submit_answer(session, question, answer_index=wrong)
            if assessment_engine.should_finish(session):
                assessment_engine.complete_session(session)
            else:
                assessment_engine.next_question(session)
        assert session.status == "completed"
        assert session.question_count <= 9
