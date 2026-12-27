"""Mentor discovery, requests and the matching explanation."""
from __future__ import annotations

from backend.extensions import db
from backend.models import MentorRequest, User, utcnow
from backend.services import activity_service, matching_service, profile_service


def list_mentors(user, limit: int = 12) -> dict:
    recommended = matching_service.recommend_mentors(user, limit=limit)
    recommended_ids = {r["mentor"].id for r in recommended}

    others = [
        m for m in User.query.filter(User.role == "mentor").all()
        if m.id not in recommended_ids
    ]
    requests = (
        MentorRequest.query.filter_by(student_id=user.id)
        .order_by(MentorRequest.created_at.desc())
        .all()
    )
    return {
        "recommended": recommended,
        "others": others,
        "requests": requests,
        "active": [r for r in requests if r.status == "accepted"],
    }


def detail(user, mentor_id: int) -> dict | None:
    mentor = db.session.get(User, mentor_id)
    if not mentor or mentor.role != "mentor" or not mentor.mentor_profile:
        return None
    match = next(
        (r for r in matching_service.recommend_mentors(user, limit=25) if r["mentor"].id == mentor.id),
        None,
    )
    existing = MentorRequest.query.filter_by(student_id=user.id, mentor_id=mentor.id).first()
    return {
        "mentor": mentor,
        "profile": mentor.mentor_profile,
        "match": match,
        "existing_request": existing,
        "student_summary": profile_service.dimension_summaries(user),
    }


def send_request(user, mentor_id: int, message: str, focus_area: str) -> tuple[bool, str]:
    mentor = db.session.get(User, mentor_id)
    if not mentor or mentor.role != "mentor":
        return False, "That mentor could not be found."
    if MentorRequest.query.filter_by(student_id=user.id, mentor_id=mentor.id).first():
        return False, "You already have a request with this mentor."
    if len((message or "").split()) < 15:
        return False, "Write at least a couple of sentences so the mentor knows what you need."

    match = next(
        (r for r in matching_service.recommend_mentors(user, limit=25) if r["mentor"].id == mentor.id),
        None,
    )
    request = MentorRequest(
        student_id=user.id,
        mentor_id=mentor.id,
        focus_area=(focus_area or "").strip() or None,
        message=message.strip(),
        match_score=match["score"] if match else 0,
        match_reason=" ".join(match["reasons"]) if match else None,
        status="pending",
    )
    db.session.add(request)
    db.session.commit()

    activity_service.log(user.id, "mentor", f"Sent a mentorship request to {mentor.name}")
    activity_service.log(mentor.id, "mentor", f"New mentorship request from {user.name}")
    return True, "Request sent. The mentor decides whether to accept — you can track it below."


def withdraw(user, request_id: int) -> tuple[bool, str]:
    request = db.session.get(MentorRequest, request_id)
    if not request or request.student_id != user.id:
        return False, "Request not found."
    if request.status != "pending":
        return False, "Only pending requests can be withdrawn."
    request.status = "withdrawn"
    request.responded_at = utcnow()
    db.session.commit()
    activity_service.log(user.id, "mentor", f"Withdrew a mentorship request to {request.mentor.name}")
    return True, "Request withdrawn."
