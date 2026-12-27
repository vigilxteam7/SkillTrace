"""Shared pytest fixtures.

Run the suite from the project root:
    python -m pytest -q
"""
import pytest

from backend import create_app
from backend.extensions import db
from backend.models import MentorProfile, StudentProfile, User
from backend.services.seed_service import seed_challenges, seed_opportunities, seed_questions

STUDENT_PASSWORD = "TestPass123"
MENTOR_PASSWORD = "MentorPass123"


@pytest.fixture()
def app():
    application = create_app("testing")
    with application.app_context():
        db.create_all()
        # Catalogue data only - no demo accounts in tests.
        seed_questions()
        seed_challenges()
        seed_opportunities()
        yield application
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def student(app):
    """A student account. Uses the app fixture's already-active context."""
    user = User(name="Test Student", email="student@test.local", role="student")
    user.set_password(STUDENT_PASSWORD)
    db.session.add(user)
    db.session.flush()
    db.session.add(StudentProfile(user_id=user.id, interests=["coding"], onboarded=True))
    db.session.commit()
    return user


@pytest.fixture()
def mentor(app):
    """A mentor account with declared expertise used by the matching engine."""
    user = User(name="Test Mentor", email="mentor@test.local", role="mentor")
    user.set_password(MENTOR_PASSWORD)
    db.session.add(user)
    db.session.flush()
    db.session.add(
        MentorProfile(
            user_id=user.id,
            professional_role="Backend engineer",
            expertise=["technical", "problem_solving"],
            can_guide=["Debugging", "Data structures"],
            mentorship_areas=["Code review"],
            years_experience=5,
        )
    )
    db.session.commit()
    return user


@pytest.fixture()
def logged_in_client(client, student):
    """A test client already signed in as the student fixture."""
    client.post(
        "/login",
        data={"email": "student@test.local", "password": STUDENT_PASSWORD},
        follow_redirects=True,
    )
    return client
