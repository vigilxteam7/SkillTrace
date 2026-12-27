"""Mentor, opportunity and collaborator matching tests."""
from backend.extensions import db
from backend.models import MentorRequest, User
from backend.services import matching_service, profile_service


def _give_signal(app, user_id, dimension, competency, strength=0.8, confidence=0.8):
    with app.app_context():
        profile_service.add_signal(
            user_id=user_id, dimension=dimension, competency=competency,
            source="challenge", strength=strength, confidence=confidence,
        )


def test_mentor_matching_explains_itself(app, student, mentor):
    _give_signal(app, student.id, "technical", "Debugging", 0.35, 0.7)
    with app.app_context():
        results = matching_service.recommend_mentors(student)
        assert results, "a mentor covering a growth area must be suggested"
        top = results[0]
        assert top["mentor"].id == mentor.id
        assert top["reasons"], "every recommendation needs a reason"
        assert 0 < top["score"] <= 97
        assert top["basis"] == "evidence"


def test_contacted_mentors_are_not_re_suggested(app, student, mentor):
    _give_signal(app, student.id, "technical", "Debugging", 0.35, 0.7)
    with app.app_context():
        db.session.add(
            MentorRequest(student_id=student.id, mentor_id=mentor.id, message="Please help me.",
                          status="pending")
        )
        db.session.commit()
        results = matching_service.recommend_mentors(student)
        assert all(row["mentor"].id != mentor.id for row in results)


def test_opportunity_matching_reports_gaps(app, student, mentor):
    _give_signal(app, student.id, "technical", "Reading code", 0.8, 0.9)
    _give_signal(app, student.id, "technical", "Debugging", 0.8, 0.9)
    with app.app_context():
        results = matching_service.recommend_opportunities(student)
        assert results
        top = results[0]
        assert "Recommended because your profile demonstrates" in top["reason"] or "stretch" in top["reason"]
        assert top["score"] > 0
        # Something must always be either matched, developing or a stated gap.
        assert top["matched"] or top["developing"] or top["gaps"]


def test_collaborator_matching_needs_complementary_evidence(app, student):
    with app.app_context():
        peer = User(name="Peer Student", email="peer@test.local", role="student")
        peer.set_password("PeerPass123")
        db.session.add(peer)
        db.session.commit()
        peer_id = peer.id

    # Peer demonstrates technical; student shows only weakness there.
    _give_signal(app, peer_id, "technical", "Debugging", 0.9, 0.9)
    _give_signal(app, peer_id, "technical", "Reading code", 0.9, 0.9)
    _give_signal(app, student.id, "technical", "Debugging", 0.2, 0.7)

    with app.app_context():
        results = matching_service.recommend_collaborators(student)
        assert results
        assert results[0]["student"].id == peer_id
        assert results[0]["pairing_dimensions"] == ["technical"]
        assert "demonstrated" in results[0]["reasons"][0]
