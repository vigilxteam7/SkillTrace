"""Student dashboard assembly (kept deliberately uncluttered)."""
from __future__ import annotations

from backend.models import Challenge, ChallengeSubmission
from backend.services import matching_service, profile_service, roadmap_service


def student_dashboard(user) -> dict:
    roadmap_service.sync_roadmap(user)
    profile = profile_service.build_profile(user)

    submitted_ids = {s.challenge_id for s in ChallengeSubmission.query.filter_by(user_id=user.id)}
    next_steps = [i for i in user.roadmap_items if i.status != "completed"][:3]

    # One recommended challenge: roadmap first, otherwise the best fit for the
    # weakest dimension the learner has not tried yet.
    recommended_challenge = None
    for item in next_steps:
        if item.challenge_id:
            recommended_challenge = db_get_challenge(item.challenge_id)
            break
    if recommended_challenge is None:
        gaps = profile_service.profile_gaps(user)
        for gap in gaps:
            candidate = (
                Challenge.query.filter(
                    Challenge.dimension == gap["code"],
                    Challenge.is_active.is_(True),
                    ~Challenge.id.in_(submitted_ids or {-1}),
                )
                .order_by(Challenge.difficulty)
                .first()
            )
            if candidate:
                recommended_challenge = candidate
                break

    mentors = matching_service.recommend_mentors(user, limit=2)
    opportunities = matching_service.recommend_opportunities(user, limit=3)

    return {
        "profile": profile,
        "next_steps": next_steps,
        "progress": roadmap_service.roadmap_progress(user),
        "recommended_challenge": recommended_challenge,
        "mentors": mentors,
        "opportunities": opportunities,
        "recent": user.activities[:5],
        "pending_requests": [r for r in user.mentor_requests_sent if r.status == "pending"],
        "active_mentorships": [r for r in user.mentor_requests_sent if r.status == "accepted"],
        "interests": profile["interests"],
        "has_evidence": bool(profile["assessed_count"]),
    }


def db_get_challenge(identifier):
    from backend.extensions import db

    return db.session.get(Challenge, identifier)
