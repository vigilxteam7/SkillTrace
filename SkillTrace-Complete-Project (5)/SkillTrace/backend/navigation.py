"""Sidebar navigation definitions (kept in one place for both roles)."""
from flask_login import current_user

STUDENT_NAV = [
    {"match": "dashboard.", "endpoint": "dashboard.home", "label": "Dashboard", "icon": "grid", "group": "Start"},
    {"match": "discover.", "endpoint": "discover.index", "label": "Discover skills", "icon": "compass", "group": "Build evidence"},
    {"match": "assess.", "endpoint": "assess.index", "label": "Assess skills", "icon": "pulse", "group": "Build evidence"},
    {"match": "challenges.", "endpoint": "challenges.index", "label": "Practical challenges", "icon": "tool", "group": "Build evidence"},
    {"match": "evidence.", "endpoint": "evidence.index", "label": "Submit evidence", "icon": "upload", "group": "Build evidence"},
    {"match": "profile.", "endpoint": "profile.index", "label": "My SkillTrace profile", "icon": "radar", "group": "Your signal"},
    {"match": "roadmap.", "endpoint": "roadmap.index", "label": "Growth roadmap", "icon": "route", "group": "Your signal"},
    {"match": "mentors.", "endpoint": "mentors.index", "label": "Find mentors", "icon": "user", "group": "Connect"},
    {"match": "opportunities.", "endpoint": "opportunities.index", "label": "Opportunities", "icon": "briefcase", "group": "Connect"},
    {"match": "collaborators.", "endpoint": "collaborators.index", "label": "Collaborators", "icon": "users", "group": "Connect"},
    {"match": "settings.", "endpoint": "settings.index", "label": "Settings", "icon": "settings", "group": "Account"},
]

MENTOR_NAV = [
    {"match": "mentor_portal.", "endpoint": "mentor_portal.home", "label": "Mentor dashboard", "icon": "grid", "group": "Start"},
    {"match": "mentor_portal.requests_view", "endpoint": "mentor_portal.requests_view", "label": "Mentorship requests", "icon": "inbox", "group": "Mentorship"},
    {"match": "mentor_portal.mentees", "endpoint": "mentor_portal.mentees", "label": "My mentees", "icon": "users", "group": "Mentorship"},
    {"match": "settings.", "endpoint": "settings.index", "label": "Settings", "icon": "settings", "group": "Account"},
]


def nav_for(user) -> list[dict]:
    if not user or not getattr(user, "is_authenticated", False):
        return []
    return MENTOR_NAV if user.role == "mentor" else STUDENT_NAV


def pending_request_count(user) -> int:
    from backend.extensions import db
    from backend.models import CollaborationRequest, MentorRequest

    if not user or not getattr(user, "is_authenticated", False):
        return 0
    if user.role == "mentor":
        return db.session.query(MentorRequest).filter_by(mentor_id=user.id, status="pending").count()
    mentor = db.session.query(MentorRequest).filter_by(student_id=user.id, status="pending").count()
    collab = db.session.query(CollaborationRequest).filter(
        db.or_(
            CollaborationRequest.requester_id == user.id,
            CollaborationRequest.recipient_id == user.id,
        ),
        CollaborationRequest.status == "pending",
    ).count()
    return mentor + collab
