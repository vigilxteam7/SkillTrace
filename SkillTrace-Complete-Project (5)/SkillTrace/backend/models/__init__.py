"""Database models for SkillTrace.

Every model is defined in its own small module so that the schema stays easy to
read for a first-year team. Import them from here:

    from backend.models import User, SkillSignal
"""
from datetime import datetime, timezone

from backend.extensions import db  # noqa: F401  (re-exported for convenience)


def utcnow() -> datetime:
    """Timezone-aware UTC timestamp used for all created_at columns."""
    return datetime.now(timezone.utc)


from backend.models.user import User, StudentProfile, MentorProfile  # noqa: E402
from backend.models.assessment import (  # noqa: E402
    AssessmentResponse,
    AssessmentSession,
    Question,
)
from backend.models.challenge import Challenge, ChallengeSubmission  # noqa: E402
from backend.models.evidence import Evidence, SkillSignal  # noqa: E402
from backend.models.discovery import DiscoveryResponse  # noqa: E402
from backend.models.roadmap import RoadmapItem  # noqa: E402
from backend.models.mentor import MentorRequest  # noqa: E402
from backend.models.opportunity import Opportunity, OpportunitySave  # noqa: E402
from backend.models.collaboration import CollaborationRequest  # noqa: E402
from backend.models.activity import Activity  # noqa: E402

__all__ = [
    "db",
    "utcnow",
    "User",
    "StudentProfile",
    "MentorProfile",
    "Question",
    "AssessmentSession",
    "AssessmentResponse",
    "Challenge",
    "ChallengeSubmission",
    "Evidence",
    "SkillSignal",
    "DiscoveryResponse",
    "RoadmapItem",
    "MentorRequest",
    "Opportunity",
    "OpportunitySave",
    "CollaborationRequest",
    "Activity",
]
