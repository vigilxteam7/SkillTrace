"""Profile page assembly."""
from __future__ import annotations

from backend.models import AssessmentSession
from backend.services import profile_service


def profile_view(user) -> dict:
    profile = profile_service.build_profile(user)
    sessions = (
        AssessmentSession.query.filter_by(user_id=user.id, status="completed")
        .order_by(AssessmentSession.completed_at.desc())
        .limit(6)
        .all()
    )
    return {
        "profile": profile,
        "sessions": sessions,
        "evidence": sorted(
            user.evidence, key=lambda e: e.created_at, reverse=True
        )[:8],
        "submissions": sorted(
            user.submissions, key=lambda s: s.created_at, reverse=True
        )[:8],
    }
