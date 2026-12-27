"""Registration, login, session and access-control tests."""
from backend.extensions import db
from backend.models import User
from backend.security import csrf_token, validate_csrf


def test_registration_creates_student(client, app):
    response = client.post(
        "/register",
        data={
            "name": "New Learner",
            "email": "new@test.local",
            "password": "StrongPass123",
            "confirm_password": "StrongPass123",
            "role": "student",
            "interests": ["coding", "puzzles"],
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    with app.app_context():
        user = User.query.filter_by(email="new@test.local").first()
        assert user is not None
        assert user.role == "student"
        assert user.student_profile.interest_list == ["coding", "puzzles"]
        # Password must never be stored in plain text.
        assert user.password_hash != "StrongPass123"
        assert user.check_password("StrongPass123")


def test_registration_rejects_duplicate_email(client, student):
    response = client.post(
        "/register",
        data={
            "name": "Copy Cat",
            "email": "student@test.local",
            "password": "StrongPass123",
            "confirm_password": "StrongPass123",
            "role": "student",
        },
    )
    assert b"already exists" in response.data


def test_registration_rejects_weak_password(client, app):
    response = client.post(
        "/register",
        data={
            "name": "Weak Pass",
            "email": "weak@test.local",
            "password": "12345678",
            "confirm_password": "12345678",
            "role": "student",
        },
    )
    with app.app_context():
        assert User.query.filter_by(email="weak@test.local").first() is None
    assert b"harder to guess" in response.data


def test_login_and_logout(client, student):
    response = client.post(
        "/login",
        data={"email": "student@test.local", "password": "TestPass123"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Dashboard" in response.data

    response = client.post("/logout", follow_redirects=True)
    assert b"Signed out" in response.data or b"Sign in" in response.data


def test_login_rejects_wrong_password(client, student):
    response = client.post(
        "/login", data={"email": "student@test.local", "password": "nope"}
    )
    assert b"incorrect" in response.data


def test_student_cannot_reach_mentor_portal(logged_in_client):
    response = logged_in_client.get("/mentor")
    assert response.status_code == 403


def test_anonymous_user_redirected_to_login(client):
    response = client.get("/profile")
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_csrf_validation_logic(app):
    with app.test_request_context("/"):
        from flask import session

        token = csrf_token()
        assert session["_csrf_token"] == token
        # A mismatched token must be rejected.
        from flask import request

        request.form = {"csrf_token": "forged"}
        assert validate_csrf() is False


def test_password_is_hashed_not_plaintext(student):
    assert "TestPass123" not in student.password_hash
    assert student.password_hash.startswith("pbkdf2:") or student.password_hash.startswith("scrypt:")
