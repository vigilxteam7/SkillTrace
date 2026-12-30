"""Guided onboarding, interactive roadmap and migration tests."""
from __future__ import annotations

from pathlib import Path

from sqlalchemy import inspect, text

from backend.controllers import onboarding_controller
from backend.extensions import db
from backend.models import (
    AssessmentSession,
    Challenge,
    ChallengeSubmission,
    RoadmapItem,
    SkillSignal,
    StudentProfile,
    User,
)
from backend.services import profile_service, roadmap_service
from backend.services.schema_service import ensure_schema

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CSS = PROJECT_ROOT / "frontend" / "public" / "css" / "main.css"

PASSWORD = "OnboardPass123"


def register_student(client, email="new.student@test.local"):
    return client.post(
        "/register",
        data={
            "name": "New Student",
            "email": email,
            "password": PASSWORD,
            "confirm_password": PASSWORD,
            "role": "student",
            "interests": ["coding"],
        },
        follow_redirects=False,
    )


def do_profile(client):
    return client.post(
        "/onboarding/profile",
        data={
            "name": "New Student",
            "institution": "Test Institute of Technology",
            "course": "B.Tech Computer Science",
            "education_stage": "Undergraduate, year 2",
            "academic_year": "Year 2",
            "goal_summary": "Build a portfolio and find an internship.",
        },
        follow_redirects=False,
    )


def do_interests(client, domains=("web-development", "design")):
    return client.post(
        "/onboarding/interests",
        data={"domains": list(domains), "goal_summary": "Get an internship"},
        follow_redirects=False,
    )


def onboarded_client(client):
    register_student(client)
    do_profile(client)
    do_interests(client)
    client.post("/onboarding/finish", follow_redirects=False)
    return client


# ---------------------------------------------------------------------------
# 1. New student onboarding
# ---------------------------------------------------------------------------
def test_new_student_is_sent_to_onboarding_not_dashboard(client, app):
    response = register_student(client)
    assert response.status_code == 302
    assert "/onboarding" in response.headers["Location"]

    dashboard = client.get("/dashboard", follow_redirects=False)
    assert dashboard.status_code == 302
    assert "/onboarding" in dashboard.headers["Location"]

    welcome = client.get("/onboarding", follow_redirects=False)
    assert welcome.status_code == 302
    assert "/onboarding/welcome" in welcome.headers["Location"]

    page = client.get("/onboarding/welcome").get_data(as_text=True)
    assert 'data-welcome-stage' in page
    assert "Your skills are more than just marks." in page
    assert "Discover what you can do." in page
    assert "Build your path with SkillTrace." in page
    assert "Skip intro" in page


def test_welcome_animation_plays_once_per_session(client):
    register_student(client)
    first = client.get("/onboarding/welcome").get_data(as_text=True)
    assert "is-animated" in first
    second = client.get("/onboarding/welcome").get_data(as_text=True)
    assert "is-animated" not in second
    assert "is-static" in second


# ---------------------------------------------------------------------------
# 2. Profile completion
# ---------------------------------------------------------------------------
def test_profile_step_saves_student_details_without_duplicating_users(client, app):
    register_student(client)
    client.post("/onboarding/welcome", follow_redirects=False)
    response = do_profile(client)
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/onboarding/interests")

    with app.app_context():
        assert User.query.count() == 1
        user = User.query.first()
        profile = user.student_profile
        assert profile.institution == "Test Institute of Technology"
        assert profile.course == "B.Tech Computer Science"
        assert profile.education_stage == "Undergraduate, year 2"
        assert profile.academic_year == "Year 2"
        assert profile.onboarding_step == "interests"
        assert profile.onboarded is False
        # Registration interests must survive the profile step.
        assert profile.interest_list == ["coding"]


# ---------------------------------------------------------------------------
# 3. Interest selection
# ---------------------------------------------------------------------------
def test_interest_selection_is_saved_but_never_counts_as_skill(client, app):
    register_student(client)
    do_profile(client)
    response = do_interests(client, domains=("web-development", "cybersecurity"))
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/onboarding/assessment")

    with app.app_context():
        user = User.query.first()
        profile = user.student_profile
        assert "Web development" in profile.interest_list
        assert "Cybersecurity" in profile.interest_list
        assert profile.onboarding_step == "assessment"

        # Non-evidence signals only: no dimension gains a competency level.
        signals = SkillSignal.query.filter_by(user_id=user.id, source="discovery").all()
        assert signals and all(s.is_evidence is False for s in signals)
        summaries = profile_service.dimension_summaries(user)
        for summary in summaries.values():
            assert summary["level"] == "not_assessed"
            assert summary["evidence_count"] == 0


def test_interests_require_at_least_one_domain(client):
    register_student(client)
    do_profile(client)
    response = client.post("/onboarding/interests", data={"domains": []}, follow_redirects=True)
    assert response.status_code == 200
    assert b"Choose at least one area" in response.data


# ---------------------------------------------------------------------------
# 4 & 5. Saving and resuming onboarding progress
# ---------------------------------------------------------------------------
def test_progress_is_saved_and_resumes_at_the_saved_step(client):
    register_student(client)
    do_profile(client)
    do_interests(client)

    # Student leaves and comes back later.
    resumed = client.get("/onboarding", follow_redirects=False)
    assert resumed.status_code == 302
    assert resumed.headers["Location"].endswith("/onboarding/assessment")


def test_mentor_cannot_be_pulled_into_student_onboarding(client, mentor):
    client.post("/login", data={"email": "mentor@test.local", "password": "MentorPass123"},
                follow_redirects=False)
    response = client.get("/onboarding", follow_redirects=False)
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/mentor")
    profile = client.get("/onboarding/profile", follow_redirects=False)
    assert profile.status_code == 302
    assert profile.headers["Location"].endswith("/mentor")


# ---------------------------------------------------------------------------
# 6 & 7. Skipping optional steps
# ---------------------------------------------------------------------------
def test_skipping_assessment_still_allows_results_and_roadmap(client):
    register_student(client)
    do_profile(client)
    do_interests(client)

    response = client.post("/onboarding/assessment/skip", follow_redirects=False)
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/onboarding/results")

    results = client.get("/onboarding/results")
    assert results.status_code == 200
    assert b"No assessment yet" in results.data

    client.post("/onboarding/results/continue", follow_redirects=False)
    roadmap = client.get("/onboarding/roadmap")
    assert roadmap.status_code == 200
    assert b"Your learning path" in roadmap.data


def test_skipping_roadmap_reaches_dashboard_without_redirect_loop(client):
    register_student(client)
    do_profile(client)
    do_interests(client)
    client.post("/onboarding/assessment/skip", follow_redirects=False)

    finish = client.post("/onboarding/finish", follow_redirects=False)
    assert finish.status_code == 302
    assert finish.headers["Location"].endswith("/dashboard")

    dashboard = client.get("/dashboard")
    assert dashboard.status_code == 200
    assert b"dashboard" in dashboard.data.lower()


def test_finish_is_blocked_until_required_steps_are_done(client, app):
    register_student(client)
    response = client.post("/onboarding/finish", follow_redirects=False)
    assert response.status_code == 302
    assert "/onboarding" in response.headers["Location"]
    with app.app_context():
        assert User.query.first().student_profile.onboarded is False


# ---------------------------------------------------------------------------
# 8 & 9. Assessment integration and results display
# ---------------------------------------------------------------------------
def test_assessment_start_uses_the_existing_engine(client, app):
    register_student(client)
    do_profile(client)
    do_interests(client, domains=("web-development",))

    response = client.post(
        "/onboarding/assessment/start",
        data={"category": "programming", "self_rating": "comfortable"},
        follow_redirects=False,
    )
    assert response.status_code == 302
    assert "/assess/session/" in response.headers["Location"]

    with app.app_context():
        session_obj = AssessmentSession.query.first()
        assert session_obj is not None
        assert session_obj.category == "programming"
        assert session_obj.user_id == User.query.first().id


def test_results_distinguish_assessed_knowledge_from_verified_evidence(app, client):
    with app.app_context():
        user = User(name="Result Student", email="result@test.local", role="student")
        user.set_password(PASSWORD)
        db.session.add(user)
        db.session.flush()
        db.session.add(StudentProfile(
            user_id=user.id, interests=["Web development"], onboarded=False,
            onboarding_step="results", institution="Test College",
        ))
        db.session.commit()
        user_id = user.id
        profile_service.add_signal(
            user_id=user_id, dimension="technical", competency="Debugging",
            source="assessment", strength=0.6, confidence=0.8,
        )

    client.post("/login", data={"email": "result@test.local", "password": PASSWORD})
    page = client.get("/onboarding/results").get_data(as_text=True)
    assert "Dimensions with evidence" in page
    assert "Verified practical evidence" in page
    assert "Debugging" in page
    # No verified evidence was fabricated.
    assert "Nothing is verified yet" in page
    assert "not verified practical ability" in page


# ---------------------------------------------------------------------------
# 10 & 11. Roadmap generation and milestone states
# ---------------------------------------------------------------------------
def _roadmap_user(app):
    with app.app_context():
        user = User(name="Roadmap Student", email="roadmap@test.local", role="student")
        user.set_password(PASSWORD)
        db.session.add(user)
        db.session.flush()
        db.session.add(StudentProfile(
            user_id=user.id, interests=["Web development", "Design"], onboarded=True,
            onboarding_step="done", institution="Test College",
        ))
        db.session.commit()
        return user.id


def test_roadmap_generates_reasoned_milestones_with_states(app):
    user_id = _roadmap_user(app)
    with app.app_context():
        user = db.session.get(User, user_id)
        nodes = roadmap_service.path_nodes(user)
        assert nodes, "a student with no evidence must receive starter milestones"
        first = nodes[0]
        assert first["state"] == "current"
        assert first["item"].reason
        assert first["item"].link_url
        assert first["estimated_minutes"]
        states = {n["state"] for n in nodes}
        assert "current" in states
        # Required milestones after the current one are locked until it is done.
        assert "locked" in states or all(n["is_optional"] or n["state"] == "completed" for n in nodes[1:])
        assert all(n["summary"] for n in nodes)
        assert all(n["dimension_label"] for n in nodes if n["item"].dimension)


def test_completing_a_milestone_unlocks_the_next_one(app):
    user_id = _roadmap_user(app)
    with app.app_context():
        user = db.session.get(User, user_id)
        nodes = roadmap_service.path_nodes(user)
        current = nodes[0]["item"]
        roadmap_service.sync_roadmap(user)
        current.status = "completed"
        db.session.commit()

        after = roadmap_service.path_nodes(user)
        assert after[0]["state"] == "completed"
        next_required = next((n for n in after if not n["is_optional"]), None)
        assert next_required is None or next_required["state"] in ("current", "completed")


def test_challenge_submission_completes_linked_milestone_without_fabrication(app):
    user_id = _roadmap_user(app)
    with app.app_context():
        user = db.session.get(User, user_id)
        nodes = roadmap_service.path_nodes(user)
        challenge_item = next((n["item"] for n in nodes if n["item"].challenge_id), None)
        assert challenge_item is not None
        challenge = db.session.get(Challenge, challenge_item.challenge_id)
        db.session.add(ChallengeSubmission(
            user_id=user_id, challenge_id=challenge.id, content="A real attempt.",
            score=72, rubric_result=[], feedback="ok",
        ))
        db.session.commit()

        refreshed = roadmap_service.sync_roadmap(user)
        item = next(i for i in refreshed if i.id == challenge_item.id)
        assert item.status == "completed"


def test_student_can_reopen_a_completed_milestone(client, app):
    user_id = _roadmap_user(app)
    with app.app_context():
        user = db.session.get(User, user_id)
        item = roadmap_service.path_nodes(user)[0]["item"]
        item_id = item.id
    client.post("/login", data={"email": "roadmap@test.local", "password": PASSWORD})
    client.post(f"/roadmap/{item_id}/status", data={"status": "completed"})
    with app.app_context():
        item = db.session.get(RoadmapItem, item_id)
        assert item.status == "completed"
    page = client.get("/roadmap").get_data(as_text=True)
    assert "Reopen milestone" in page
    assert "state-completed" in page

    client.post(f"/roadmap/{item_id}/status", data={"status": "not_started", "next": "/onboarding/roadmap"})
    with app.app_context():
        assert db.session.get(RoadmapItem, item_id).status == "not_started"


def test_locked_milestone_does_not_offer_a_start_action(client, app):
    user_id = _roadmap_user(app)
    client.post("/login", data={"email": "roadmap@test.local", "password": PASSWORD})
    page = client.get("/roadmap").get_data(as_text=True)
    assert "state-current" in page
    assert "state-locked" in page or "state-available" in page
    assert "Finish the step marked" in page or "state-locked" not in page


# ---------------------------------------------------------------------------
# 12 & 14. Returning users and dashboard redirects
# ---------------------------------------------------------------------------
def test_returning_onboarded_student_goes_straight_to_dashboard(logged_in_client):
    response = logged_in_client.get("/dashboard", follow_redirects=False)
    assert response.status_code == 200
    response = logged_in_client.get("/onboarding", follow_redirects=False)
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/dashboard")


def test_anonymous_user_is_sent_to_login_for_onboarding(client):
    response = client.get("/onboarding", follow_redirects=False)
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


# ---------------------------------------------------------------------------
# 15. Database migration compatibility
# ---------------------------------------------------------------------------
def test_migration_adds_columns_and_keeps_existing_rows(app):
    with app.app_context():
        db.drop_all()
        db.session.execute(text(
            "CREATE TABLE student_profiles ("
            "id INTEGER PRIMARY KEY, user_id INTEGER, education_stage VARCHAR(80), "
            "institution VARCHAR(140), interests JSON, goal_summary TEXT, "
            "preferred_contact VARCHAR(40), onboarded BOOLEAN DEFAULT 0, created_at TIMESTAMP)"
        ))
        db.session.execute(text(
            "CREATE TABLE roadmap_items ("
            "id INTEGER PRIMARY KEY, user_id INTEGER, title VARCHAR(180), kind VARCHAR(30), "
            "reason TEXT, dimension VARCHAR(40), priority INTEGER, status VARCHAR(20), "
            "link_url VARCHAR(400), link_label VARCHAR(80), challenge_id INTEGER, "
            "created_at TIMESTAMP)"
        ))
        db.session.execute(text(
            "INSERT INTO student_profiles (id, user_id, institution, onboarded, created_at) "
            "VALUES (1, 1, 'Old College', 0, '2025-01-01 00:00:00')"
        ))
        db.session.execute(text(
            "INSERT INTO roadmap_items (id, user_id, title, kind, reason, priority, status) "
            "VALUES (1, 1, 'Old step', 'challenge', 'Existing reason', 2, 'in_progress')"
        ))
        db.session.commit()

        summary = ensure_schema()
        assert "student_profiles.course" in summary["added"]
        assert "student_profiles.onboarding_step" in summary["added"]
        assert "roadmap_items.is_optional" in summary["added"]

        columns = {c["name"] for c in inspect(db.engine).get_columns("student_profiles")}
        assert {"course", "academic_year", "onboarding_step", "onboarding_completed_at"} <= columns
        roadmap_columns = {c["name"] for c in inspect(db.engine).get_columns("roadmap_items")}
        assert {"is_optional", "estimated_minutes"} <= roadmap_columns

        # Existing data is preserved, and legacy students are not forced into onboarding.
        legacy = db.session.execute(text(
            "SELECT institution, onboarded, onboarding_step FROM student_profiles WHERE id = 1"
        )).fetchone()
        assert legacy[0] == "Old College"
        assert bool(legacy[1]) is True
        assert legacy[2] == "done"

        item = db.session.execute(text(
            "SELECT title, status, reason FROM roadmap_items WHERE id = 1"
        )).fetchone()
        assert item[0] == "Old step"
        assert item[1] == "in_progress"
        assert item[2] == "Existing reason"

        # The helper is idempotent.
        second = ensure_schema()
        assert second["added"] == []

        db.session.execute(text("DROP TABLE roadmap_items"))
        db.session.execute(text("DROP TABLE student_profiles"))
        db.session.commit()


# ---------------------------------------------------------------------------
# 16. Desktop and mobile UI behaviour
# ---------------------------------------------------------------------------
def test_registration_role_card_fix_is_present():
    css = CSS.read_text()
    assert ".radio-card-body {\n  display: block;" in css
    assert ".radio-card-body .rc-desc { display: block;" in css


def test_roadmap_ui_is_responsive_and_accessible(client, app):
    user_id = _roadmap_user(app)
    client.post("/login", data={"email": "roadmap@test.local", "password": PASSWORD})
    html = client.get("/roadmap").get_data(as_text=True)

    # Semantic structure: one h1, an ordered path, keyboard-friendly details nodes.
    assert html.count("<h1") == 1
    assert '<ol class="path"' in html
    assert '<details class="path-node"' in html
    assert 'name="viewport"' in html
    assert 'aria-label="Learning path"' in html

    css = CSS.read_text()
    # Desktop: alternating nodes around a centre line. Mobile: single left track.
    assert ".path-stop:nth-child(odd) .path-node" in css
    assert ".path-stop:nth-child(even) .path-node" in css
    assert "@media (max-width: 720px)" in css
    assert "body {\n  margin: 0;" in css and "overflow-x: clip;" in css
    # Reduced motion support covers welcome and roadmap animations.
    assert "prefers-reduced-motion: reduce" in css
    assert ".welcome-stage.is-animated .welcome-line" in css


def test_onboarding_pages_have_required_accessibility_basics(client):
    register_student(client)
    for path in ["/onboarding/welcome", "/onboarding/profile"]:
        page = client.get(path).get_data(as_text=True)
        assert page.count("<h1") == 1
        assert "<title>" in page
    do_profile(client)
    page = client.get("/onboarding/interests").get_data(as_text=True)
    assert page.count("<h1") == 1
    do_interests(client)
    for path in ["/onboarding/assessment", "/onboarding/results", "/onboarding/roadmap"]:
        page = client.get(path).get_data(as_text=True)
        assert page.count("<h1") == 1, path
        assert "<title>" in page
        assert 'name="viewport"' in page
