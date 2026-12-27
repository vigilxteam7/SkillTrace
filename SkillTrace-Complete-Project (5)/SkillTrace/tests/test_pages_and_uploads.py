"""Route coverage, role separation and private file access."""
from backend.extensions import db
from backend.models import Evidence

STUDENT_PAGES = [
    "/dashboard", "/start", "/discover", "/assess", "/challenges", "/evidence", "/evidence/new",
    "/profile", "/roadmap", "/mentors", "/opportunities", "/collaborators", "/settings",
]
PUBLIC_PAGES = ["/", "/login", "/register"]


def test_public_pages_render(client):
    for path in PUBLIC_PAGES:
        assert client.get(path).status_code == 200, path


def test_student_pages_render(logged_in_client):
    for path in STUDENT_PAGES:
        response = logged_in_client.get(path)
        assert response.status_code == 200, f"{path} -> {response.status_code}"


def test_mentor_pages_render(client, mentor):
    client.post("/login", data={"email": "mentor@test.local", "password": "MentorPass123"},
                follow_redirects=True)
    for path in ["/mentor", "/mentor/requests", "/mentor/mentees"]:
        assert client.get(path).status_code == 200, path


def test_challenge_detail_renders(logged_in_client):
    assert logged_in_client.get("/challenges/triage-three-deadlines").status_code == 200


def test_unknown_challenge_returns_404(logged_in_client):
    assert logged_in_client.get("/challenges/does-not-exist").status_code == 404


def test_evidence_download_is_owner_only(app, student):
    """The evidence-file view must refuse anyone but the owner.

    This is tested at the view level because Flask-Login caches the current user
    on ``g`` for the duration of the pushed app context used by the fixtures.
    """
    import pytest
    from flask_login import login_user
    from werkzeug.exceptions import Forbidden

    from backend.models import User
    from backend.routes.evidence import _owned

    evidence = Evidence(
        user_id=student.id, title="Private doc", item_type="document", dimension="technical",
        description="secret", contribution="I built it", file_name="secret.txt",
        file_stored_name="secret.txt",
    )
    db.session.add(evidence)
    other = User(name="Other Student", email="other@test.local", role="student")
    other.set_password("OtherPass123")
    db.session.add(other)
    db.session.commit()

    with app.test_request_context(f"/evidence/{evidence.id}/file"):
        login_user(student)
        assert _owned(evidence.id).id == evidence.id

    with app.test_request_context(f"/evidence/{evidence.id}/file"):
        login_user(other)
        with pytest.raises(Forbidden):
            _owned(evidence.id)


def test_anonymous_cannot_download_evidence(client):
    response = client.get("/evidence/1/file")
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]
