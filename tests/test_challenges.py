"""Practical challenge evaluation tests (rule-based rubrics)."""
from backend.extensions import db
from backend.models import Challenge, ChallengeSubmission, SkillSignal
from backend.services import evaluation_service


STRONG = (
    "First I would do the graded assignment because it carries the highest consequence if delayed. "
    "Second the competition entry, because my team depends on it and I can reduce the scope to a smaller "
    "demo. Third the travel, which I would defer. The risk is that the assignment slips anyway, so plan B "
    "is to tell the lecturer early and submit a partial version on time."
)


def test_rubric_scores_a_complete_answer_higher(app):
    with app.app_context():
        challenge = Challenge.query.filter_by(slug="triage-three-deadlines").first()
        strong = evaluation_service.evaluate_challenge(challenge, STRONG)
        weak = evaluation_service.evaluate_challenge(challenge, "I would do the assignment first.")
        assert strong["score"] > weak["score"]
        assert strong["score"] >= 60
        assert strong["criteria"]
        assert strong["method"] == "rule_based_rubric"


def test_challenge_submission_creates_signal(app, logged_in_client, student):
    with app.app_context():
        before = SkillSignal.query.filter_by(user_id=student.id, source="challenge").count()
    response = logged_in_client.post(
        "/challenges/triage-three-deadlines/submit",
        data={"content": STRONG},
        follow_redirects=True,
    )
    assert response.status_code == 200
    with app.app_context():
        submissions = ChallengeSubmission.query.filter_by(user_id=student.id).all()
        assert len(submissions) == 1
        assert submissions[0].score > 0
        assert submissions[0].rubric_result  # per-criterion breakdown stored
        after = SkillSignal.query.filter_by(user_id=student.id, source="challenge").count()
        assert after == before + 1


def test_too_short_submission_is_rejected(app, logged_in_client):
    response = logged_in_client.post(
        "/challenges/triage-three-deadlines/submit",
        data={"content": "done"},
        follow_redirects=True,
    )
    assert b"at least a few sentences" in response.data


def test_retry_is_allowed(app, logged_in_client):
    for _ in range(2):
        response = logged_in_client.post(
            "/challenges/triage-three-deadlines/submit", data={"content": STRONG}, follow_redirects=True
        )
        assert response.status_code == 200
    with app.app_context():
        assert ChallengeSubmission.query.count() == 2
