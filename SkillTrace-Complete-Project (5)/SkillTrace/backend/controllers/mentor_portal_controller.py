"""The mentor / faculty side of SkillTrace."""
from __future__ import annotations

from backend.extensions import db
from backend.models import MentorRequest, User, utcnow
from backend.services import activity_service, profile_service


def _request_row(request: MentorRequest) -> dict:
    student = request.student
    summaries = profile_service.dimension_summaries(student)
    strengths = [s["label"] for s in summaries.values() if s["level"] == "demonstrated"][:3]
    growing = [s["label"] for s in summaries.values() if s["level"] in ("developing", "insufficient")][:3]
    return {
        "request": request,
        "student": student,
        "strengths": strengths,
        "growing": growing,
        "evidence_count": len(student.evidence),
        "assessed": sum(1 for s in summaries.values() if s["is_evidence_based"]),
    }


def dashboard(user) -> dict:
    pending = (
        MentorRequest.query.filter_by(mentor_id=user.id, status="pending")
        .order_by(MentorRequest.created_at.desc())
        .all()
    )
    accepted = (
        MentorRequest.query.filter_by(mentor_id=user.id, status="accepted")
        .order_by(MentorRequest.responded_at.desc())
        .all()
    )
    capacity = user.mentor_profile.max_mentees if user.mentor_profile else 4
    return {
        "pending": [_request_row(r) for r in pending],
        "accepted": [_request_row(r) for r in accepted],
        "capacity": capacity,
        "slots_left": max(0, capacity - len(accepted)),
        "activity": user.activities[:6],
    }


def requests_view(user) -> dict:
    rows = (
        MentorRequest.query.filter_by(mentor_id=user.id)
        .order_by(MentorRequest.created_at.desc())
        .all()
    )
    return {"rows": [_request_row(r) for r in rows]}


def respond(user, request_id: int, decision: str, note: str) -> tuple[bool, str]:
    request = db.session.get(MentorRequest, request_id)
    if not request or request.mentor_id != user.id:
        return False, "Request not found."
    if request.status != "pending":
        return False, "That request has already been answered."
    if decision not in ("accepted", "declined"):
        return False, "Choose accept or decline."

    if decision == "accepted":
        accepted_count = MentorRequest.query.filter_by(mentor_id=user.id, status="accepted").count()
        capacity = user.mentor_profile.max_mentees if user.mentor_profile else 4
        if accepted_count >= capacity:
            return False, "You are at your stated mentoring capacity. Raise it in Settings first."

    request.status = decision
    request.mentor_note = (note or "").strip() or None
    request.responded_at = utcnow()
    db.session.commit()

    activity_service.log(user.id, "mentor", f"{decision.title()} a mentorship request from {request.student.name}")
    activity_service.log(
        request.student_id, "mentor",
        f"{request.mentor.name} {('accepted' if decision == 'accepted' else 'declined')} your mentorship request",
    )
    return True, f"Request {decision}. The student can see this in their dashboard."


def mentee_view(user, student_id: int) -> dict | None:
    """Read-only view of a mentee's evidence profile (only if accepted)."""
    accepted = MentorRequest.query.filter_by(
        mentor_id=user.id, student_id=student_id, status="accepted"
    ).first()
    if not accepted:
        return None
    student = db.session.get(User, student_id)
    if not student:
        return None
    return {
        "student": student,
        "request": accepted,
        "profile": profile_service.build_profile(student),
        "roadmap": sorted(student.roadmap_items, key=lambda i: i.priority)[:5],
    }
