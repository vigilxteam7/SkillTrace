"""Account settings for both roles."""
from __future__ import annotations

from backend.extensions import db
from backend.models import MentorProfile, StudentProfile, User
from backend.services.competency_map import DIMENSION_CODES


def update_profile(user, form) -> tuple[bool, str]:
    name = (form.get("name") or "").strip()
    if len(name) < 2:
        return False, "Please enter your full name."
    user.name = name
    user.headline = (form.get("headline") or "").strip()[:160] or None
    user.location = (form.get("location") or "").strip()[:120] or None

    if user.role == "student":
        profile = user.student_profile or StudentProfile(user_id=user.id)
        profile.education_stage = (form.get("education_stage") or "").strip() or None
        profile.institution = (form.get("institution") or "").strip() or None
        profile.course = (form.get("course") or "").strip()[:140] or None
        profile.academic_year = (form.get("academic_year") or "").strip()[:40] or None
        profile.goal_summary = (form.get("goal_summary") or "").strip() or None
        # Interests are only replaced when the sending form included the
        # interest section (the settings page does; the onboarding profile
        # step does not, so it must not wipe interests chosen at registration).
        if hasattr(form, "getlist") and form.get("interests_submitted"):
            interests = form.getlist("interests")
            profile.interests = [i for i in interests if i][:12]
        if profile.id is None:
            db.session.add(profile)
    else:
        profile = user.mentor_profile or MentorProfile(user_id=user.id, professional_role="Mentor")
        profile.professional_role = (form.get("professional_role") or profile.professional_role).strip()
        profile.organisation = (form.get("organisation") or "").strip() or None
        profile.availability = (form.get("availability") or "").strip() or None
        profile.meeting_mode = form.get("meeting_mode") or "Online"
        profile.bio = (form.get("bio") or "").strip() or None
        expertise = form.getlist("expertise") if hasattr(form, "getlist") else form.get("expertise", [])
        profile.expertise = [e for e in expertise if e in DIMENSION_CODES] or profile.expertise
        can_guide = (form.get("can_guide") or "").strip()
        if can_guide:
            profile.can_guide = [c.strip() for c in can_guide.split(",") if c.strip()][:10]
        try:
            profile.max_mentees = max(1, min(20, int(form.get("max_mentees") or 4)))
        except (TypeError, ValueError):
            profile.max_mentees = 4
        if profile.id is None:
            db.session.add(profile)

    db.session.commit()
    return True, "Profile updated."


def change_password(user, form) -> tuple[bool, str]:
    current = form.get("current_password") or ""
    new = form.get("new_password") or ""
    confirm = form.get("confirm_password") or ""

    if not user.check_password(current):
        return False, "Your current password is not correct."
    if len(new) < 8:
        return False, "The new password needs at least 8 characters."
    if new != confirm:
        return False, "The new passwords do not match."
    if new == current:
        return False, "Choose a password you have not used here before."
    user.set_password(new)
    db.session.commit()
    return True, "Password changed."
