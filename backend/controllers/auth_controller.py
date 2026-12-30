"""Registration, login and logout logic."""
from __future__ import annotations

import re

from backend.extensions import db
from backend.models import MentorProfile, StudentProfile, User, utcnow
from backend.security import (
    clear_attempts,
    is_throttled,
    register_failed_attempt,
)
from backend.services import activity_service
from backend.services.competency_map import DIMENSION_CODES

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")
MIN_PASSWORD = 8


def validate_registration(form: dict) -> dict[str, str]:
    errors: dict[str, str] = {}
    name = (form.get("name") or "").strip()
    email = (form.get("email") or "").strip().lower()
    password = form.get("password") or ""
    confirm = form.get("confirm_password") or ""
    role = form.get("role") or "student"

    if len(name) < 2:
        errors["name"] = "Please enter your full name (at least 2 characters)."
    if not EMAIL_RE.match(email):
        errors["email"] = "That does not look like a valid email address."
    elif User.query.filter_by(email=email).first():
        errors["email"] = "An account with this email already exists. Try signing in instead."
    if len(password) < MIN_PASSWORD:
        errors["password"] = f"Use at least {MIN_PASSWORD} characters."
    elif password.isdigit() or password.lower() in {"password", "12345678", "qwertyui"}:
        errors["password"] = "Choose something harder to guess than that."
    if password != confirm:
        errors["confirm_password"] = "The two passwords do not match."
    if role not in ("student", "mentor"):
        errors["role"] = "Choose whether you are joining as a student or a mentor."

    if role == "mentor":
        if len((form.get("professional_role") or "").strip()) < 3:
            errors["professional_role"] = "Tell students your professional role."
        expertise = [e for e in form.getlist("expertise") if e in DIMENSION_CODES] \
            if hasattr(form, "getlist") else form.get("expertise", [])
        if not expertise:
            errors["expertise"] = "Select at least one area you can guide students in."
    return errors


def create_account(form: dict) -> User:
    """Create a user plus the matching role profile. Assumes validation passed."""
    email = (form.get("email") or "").strip().lower()
    role = form.get("role") or "student"

    user = User(
        name=(form.get("name") or "").strip(),
        email=email,
        role=role,
        headline=(form.get("headline") or "").strip() or None,
    )
    user.set_password(form.get("password") or "")
    db.session.add(user)
    db.session.flush()

    if role == "student":
        interests = form.get("interests") or []
        if hasattr(form, "getlist"):
            interests = form.getlist("interests")
        db.session.add(
            StudentProfile(
                user_id=user.id,
                education_stage=(form.get("education_stage") or "").strip() or None,
                institution=(form.get("institution") or "").strip() or None,
                interests=[i for i in interests if i][:10],
                onboarded=False,
                onboarding_step="welcome",
            )
        )
    else:
        expertise = form.get("expertise") or []
        if hasattr(form, "getlist"):
            expertise = form.getlist("expertise")
        db.session.add(
            MentorProfile(
                user_id=user.id,
                professional_role=(form.get("professional_role") or "").strip(),
                organisation=(form.get("organisation") or "").strip() or None,
                years_experience=int(form.get("years_experience") or 0),
                expertise=[e for e in expertise if e in DIMENSION_CODES],
                can_guide=[c.strip() for c in (form.get("can_guide") or "").split(",") if c.strip()][:10],
                mentorship_areas=[c.strip() for c in (form.get("mentorship_areas") or "").split(",") if c.strip()][:8],
                availability=(form.get("availability") or "").strip() or None,
                meeting_mode=(form.get("meeting_mode") or "Online"),
                bio=(form.get("bio") or "").strip() or None,
                max_mentees=int(form.get("max_mentees") or 4),
            )
        )

    db.session.commit()
    activity_service.log(user.id, "account", "Created a SkillTrace account")
    return user


def authenticate(email: str, password: str) -> tuple[User | None, str | None]:
    email = (email or "").strip().lower()
    wait = is_throttled(email)
    if wait:
        return None, f"Too many attempts. Please wait {wait} seconds and try again."

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password or ""):
        register_failed_attempt(email)
        return None, "Email or password is incorrect."

    clear_attempts(email)
    user.last_login_at = utcnow()
    db.session.commit()
    return user, None
