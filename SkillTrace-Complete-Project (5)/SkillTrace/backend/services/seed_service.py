"""Idempotent database seeding.

`seed_all()` is called once from the app factory. It only fills tables that are
empty, so restarting the app never duplicates data.

Everything loaded from database/sample-data/demo-users.json is DEMONSTRATION
DATA written by the project team: no real faculty member, mentor or internship
provider is represented. The UI labels these accounts with a "demo" badge, and
README/START-HERE explain how to remove them before a real deployment.
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

from flask import current_app
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from backend.extensions import db
from backend.models import (
    Activity,
    Challenge,
    ChallengeSubmission,
    CollaborationRequest,
    Evidence,
    MentorProfile,
    MentorRequest,
    Opportunity,
    OpportunitySave,
    Question,
    StudentProfile,
    User,
)
from backend.services import profile_service, roadmap_service

DATA_DIR = Path(__file__).resolve().parents[2] / "database" / "sample-data"


def _load(filename: str) -> dict:
    with open(DATA_DIR / filename, encoding="utf-8") as handle:
        return json.load(handle)


def _ago(days: float) -> datetime:
    return datetime.now(timezone.utc) - timedelta(days=days)


# ---------------------------------------------------------------------------
# Catalogue tables
# ---------------------------------------------------------------------------
def seed_questions() -> int:
    payload = _load("questions.json")["questions"]
    existing = {q.external_id for q in Question.query.all()}
    added = 0
    for row in payload:
        if row["external_id"] in existing:
            continue
        db.session.add(Question(**row))
        added += 1
    db.session.commit()
    return added


def seed_challenges() -> int:
    payload = _load("challenges.json")["challenges"]
    existing = {c.slug for c in Challenge.query.all()}
    added = 0
    for row in payload:
        if row["slug"] in existing:
            continue
        db.session.add(Challenge(**row))
        added += 1
    db.session.commit()
    return added


def seed_opportunities() -> int:
    payload = _load("opportunities.json")["opportunities"]
    existing = {o.title for o in Opportunity.query.all()}
    added = 0
    for row in payload:
        if row["title"] in existing:
            continue
        db.session.add(Opportunity(**row))
        added += 1
    db.session.commit()
    return added


# ---------------------------------------------------------------------------
# Demonstration accounts
# ---------------------------------------------------------------------------
def seed_demo_users() -> dict:
    payload = _load("demo-users.json")
    password = payload["password"]
    created = {"mentors": 0, "students": 0}

    # --- Mentors ---------------------------------------------------------
    for row in payload["mentors"]:
        if User.query.filter_by(email=row["email"]).first():
            continue
        user = User(
            name=row["name"],
            email=row["email"],
            role="mentor",
            headline=row["headline"],
            location="India",
            is_demo=True,
            created_at=_ago(60),
        )
        user.set_password(password)
        db.session.add(user)
        db.session.flush()
        db.session.add(
            MentorProfile(
                user_id=user.id,
                professional_role=row["professional_role"],
                organisation=row["organisation"],
                years_experience=row["years_experience"],
                expertise=row["expertise"],
                can_guide=row["can_guide"],
                mentorship_areas=row["mentorship_areas"],
                availability=row["availability"],
                meeting_mode=row["meeting_mode"],
                bio=row["bio"],
                max_mentees=row.get("max_mentees", 4),
            )
        )
        created["mentors"] += 1

    # --- Students --------------------------------------------------------
    challenge_by_slug = {c.slug: c for c in Challenge.query.all()}

    for row in payload["students"]:
        if User.query.filter_by(email=row["email"]).first():
            continue
        user = User(
            name=row["name"],
            email=row["email"],
            role="student",
            headline=row["headline"],
            location="India",
            is_demo=True,
            created_at=_ago(30),
        )
        user.set_password(password)
        db.session.add(user)
        db.session.flush()

        db.session.add(
            StudentProfile(
                user_id=user.id,
                education_stage=row["education_stage"],
                institution=row["institution"],
                interests=row["interests"],
                goal_summary=row["goal_summary"],
                onboarded=True,
            )
        )
        db.session.commit()

        # Skill signals (age them so "last updated" dates look real).
        for signal in row["signals"]:
            entry = profile_service.add_signal(
                user_id=user.id,
                dimension=signal["dimension"],
                competency=signal["competency"],
                source=signal["source"],
                strength=signal["strength"],
                confidence=signal["confidence"],
                note=signal["note"],
                is_evidence=signal["source"] != "discovery",
            )
            entry.created_at = _ago(3 + len(row["signals"]))
            db.session.commit()

        # Evidence records.
        for item in row.get("evidence", []):
            evidence = Evidence(
                user_id=user.id,
                title=item["title"],
                item_type=item["item_type"],
                dimension=item["dimension"],
                competency=item.get("competency"),
                description=item["description"],
                contribution=item["contribution"],
                tools_used=item.get("tools_used"),
                verification_status=item["verification_status"],
                verification_score=item["verification_score"],
                verification_answers=[
                    {"key": "problem", "answer": "See the description above."},
                    {"key": "contribution", "answer": item["contribution"]},
                    {"key": "challenge", "answer": "Documented in the submission notes."},
                ],
                created_at=_ago(6),
                verified_at=_ago(5) if item["verification_status"] == "verified" else None,
            )
            db.session.add(evidence)

        # Challenge submissions.
        for sub in row.get("submissions", []):
            challenge = challenge_by_slug.get(sub["slug"])
            if not challenge:
                continue
            db.session.add(
                ChallengeSubmission(
                    user_id=user.id,
                    challenge_id=challenge.id,
                    content="[Demonstration submission] " + (challenge.summary or ""),
                    score=sub["score"],
                    rubric_result=[],
                    feedback="Demonstration record created by the seeder.",
                    strengths=["Recorded for the demo profile"],
                    improvements=[],
                    created_at=_ago(sub["days_ago"]),
                )
            )

        # Activity feed.
        for kind, summary, days in row.get("activities", []):
            db.session.add(
                Activity(user_id=user.id, kind=kind, summary=summary, created_at=_ago(days))
            )

        db.session.commit()
        created["students"] += 1

    # --- Mentorship, collaboration and saved opportunities (need users) ---
    by_email = {u.email: u for u in User.query.all()}

    for row in payload["students"]:
        student = by_email.get(row["email"])
        if not student:
            continue
        for request in row.get("requests", []):
            mentor = by_email.get(request["mentor_email"])
            if not mentor:
                continue
            if MentorRequest.query.filter_by(student_id=student.id, mentor_id=mentor.id).first():
                continue
            db.session.add(
                MentorRequest(
                    student_id=student.id,
                    mentor_id=mentor.id,
                    focus_area=request["focus_area"],
                    message=request["message"],
                    status=request["status"],
                    match_score=82,
                    match_reason="Matched on the student's growth dimensions and the mentor's declared expertise.",
                    mentor_note=request.get("mentor_note"),
                    created_at=_ago(request["days_ago"]),
                    responded_at=_ago(request["days_ago"] - 1)
                    if request["status"] != "pending" else None,
                )
            )

    for item in payload.get("collaboration_requests", []):
        requester = by_email.get(item["from"])
        recipient = by_email.get(item["to"])
        if not requester or not recipient:
            continue
        if CollaborationRequest.query.filter_by(
            requester_id=requester.id, recipient_id=recipient.id
        ).first():
            continue
        db.session.add(
            CollaborationRequest(
                requester_id=requester.id,
                recipient_id=recipient.id,
                project_idea=item["project_idea"],
                message=item["message"],
                complement_note=item["complement_note"],
                status=item["status"],
                created_at=_ago(item["days_ago"]),
            )
        )

    for item in payload.get("opportunity_saves", []):
        user = by_email.get(item["email"])
        opportunity = Opportunity.query.filter_by(title=item["title"]).first()
        if not user or not opportunity:
            continue
        db.session.add(
            OpportunitySave(
                user_id=user.id,
                opportunity_id=opportunity.id,
                note=item["note"],
                created_at=_ago(item["days_ago"]),
            )
        )

    db.session.commit()

    # --- Roadmaps for the demo students ---------------------------------
    for row in payload["students"]:
        student = by_email.get(row["email"])
        if not student:
            continue
        roadmap_service.sync_roadmap(student)

    return created


# ---------------------------------------------------------------------------
# Entry points
# ---------------------------------------------------------------------------
def seed_all() -> dict:
    """Fill empty catalogue tables and, if enabled, the demo accounts.

    Called automatically from the app factory, so it must be safe to run on every
    boot and safe to run from two gunicorn workers at the same time: catalogue
    seeding only inserts what is missing, and the demo accounts are guarded by a
    unique e-mail constraint — a losing race is rolled back instead of crashing
    the worker.
    """
    summary: dict = {}
    for label, fn in (
        ("questions", seed_questions),
        ("challenges", seed_challenges),
        ("opportunities", seed_opportunities),
    ):
        try:
            summary[label] = fn()
        except (IntegrityError, SQLAlchemyError) as exc:
            db.session.rollback()
            current_app.logger.warning("Skipped %s seeding: %s", label, exc)
            summary[label] = "skipped"

    if current_app.config.get("SEED_DEMO_DATA", True):
        try:
            if not User.query.first():
                summary.update(seed_demo_users())
            else:
                summary["demo_users"] = "already present"
        except (IntegrityError, SQLAlchemyError) as exc:
            db.session.rollback()
            current_app.logger.warning(
                "Demo accounts were created by another worker; continuing. (%s)", exc
            )
            summary["demo_users"] = "seeded by another worker"
    else:
        summary["demo_users"] = "disabled (SEED_DEMO_DATA=0)"
    return summary


def reset_and_seed() -> dict:
    """Drop everything and rebuild - used by `python -m backend.seed --reset`."""
    db.drop_all()
    db.create_all()
    return seed_all()
