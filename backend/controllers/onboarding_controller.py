"""Guided onboarding state, profile completion, interests and results.

Reuses the existing profile form handler (``settings_controller.update_profile``),
the existing adaptive assessment engine and the existing profile/roadmap services.
No second assessment engine or duplicate profile table is created.
"""
from __future__ import annotations

from backend.controllers import settings_controller
from backend.extensions import db
from backend.models import AssessmentSession, SkillSignal, StudentProfile, utcnow
from backend.services import activity_service, profile_service, roadmap_service
from backend.services.competency_map import (
    CATEGORIES,
    CATEGORY_BY_CODE,
    DOMAIN_BY_CODE,
    DOMAIN_BY_LABEL,
    ONBOARDING_DOMAINS,
)

STEP_ORDER = ("welcome", "profile", "interests", "assessment", "results", "roadmap", "done")

STEP_ENDPOINTS = {
    "welcome": "onboarding.welcome",
    "profile": "onboarding.profile",
    "interests": "onboarding.interests",
    "assessment": "onboarding.assessment",
    "results": "onboarding.results",
    "roadmap": "onboarding.roadmap",
    "done": "dashboard.home",
}

# Steps 1-3 are required. Assessment, results and roadmap can be skipped.
REQUIRED_DONE_INDEX = STEP_ORDER.index("assessment")


def ensure_profile(user) -> StudentProfile:
    profile = user.student_profile
    if profile is None:
        profile = StudentProfile(user_id=user.id, interests=[])
        db.session.add(profile)
        db.session.commit()
    return profile


def step_index(user) -> int:
    return STEP_ORDER.index(current_step(user))


def current_step(user) -> str:
    if not user or getattr(user, "role", None) != "student":
        return "done"
    profile = getattr(user, "student_profile", None)
    if profile is None:
        return "welcome"
    if profile.onboarded:
        return "done"
    step = profile.onboarding_step
    return step if step in STEP_ORDER else "welcome"


def is_complete(user) -> bool:
    return current_step(user) == "done"


def required_complete(user) -> bool:
    return STEP_ORDER.index(current_step(user)) >= REQUIRED_DONE_INDEX


def set_step(user, step: str) -> None:
    if step not in STEP_ORDER:
        return
    profile = ensure_profile(user)
    profile.onboarding_step = step
    db.session.commit()


# ---------------------------------------------------------------------------
# Step 2 - profile
# ---------------------------------------------------------------------------
def complete_profile(user, form) -> tuple[bool, str]:
    ok, message = settings_controller.update_profile(user, form)
    if not ok:
        return False, message
    profile = ensure_profile(user)
    profile.onboarding_step = "interests"
    db.session.commit()
    activity_service.log(user.id, "onboarding", "Completed the onboarding profile")
    return True, "Profile saved."


# ---------------------------------------------------------------------------
# Step 3 - interests
# ---------------------------------------------------------------------------
def save_interests(user, selected_codes: list[str], goal_text: str = "") -> tuple[bool, str]:
    codes = [c for c in selected_codes if c in DOMAIN_BY_CODE]
    if not codes:
        return False, "Choose at least one area you want to explore."
    profile = ensure_profile(user)

    labels = [DOMAIN_BY_CODE[c]["label"] for c in codes]
    previous_domains = [i for i in profile.interest_list if i in DOMAIN_BY_LABEL]
    raw_tags = [i for i in profile.interest_list if i not in DOMAIN_BY_LABEL]
    profile.interests = list(dict.fromkeys(labels + previous_domains + raw_tags))[:12]
    if (goal_text or "").strip():
        profile.goal_summary = (goal_text or "").strip()[:600]

    # Record interests as NON-evidence signals, exactly like the discovery flow:
    # they shape suggestions but can never create or raise a competency level.
    existing = {
        s.competency
        for s in SkillSignal.query.filter_by(
            user_id=user.id, source="discovery", is_evidence=False
        ).all()
    }
    for code in codes:
        domain = DOMAIN_BY_CODE[code]
        if domain["label"] in existing:
            continue
        profile_service.add_signal(
            user_id=user.id,
            dimension=domain["dimension"],
            competency=domain["label"],
            source="discovery",
            strength=0.2,
            confidence=0.15,
            note=f"Interest chosen during onboarding — not evidence of skill ({domain['label']})",
            is_evidence=False,
        )

    profile.onboarding_step = "assessment"
    db.session.commit()
    activity_service.log(user.id, "onboarding", "Chose interests: " + ", ".join(labels[:4]))
    return True, "Interests saved."


def domains_for_user(user) -> set[str]:
    profile = getattr(user, "student_profile", None)
    if profile is None:
        return set()
    return {DOMAIN_BY_LABEL[label]["code"] for label in profile.interest_list if label in DOMAIN_BY_LABEL}


# ---------------------------------------------------------------------------
# Step 4 - assessment recommendations (uses the existing engine)
# ---------------------------------------------------------------------------
def recommended_categories(user) -> list[dict]:
    profile = getattr(user, "student_profile", None)
    labels = profile.interest_list if profile else []
    domains = [DOMAIN_BY_LABEL[label] for label in labels if label in DOMAIN_BY_LABEL]

    codes: list[str] = []
    for domain in domains:
        category = domain["category"]
        if category in CATEGORY_BY_CODE and category not in codes:
            codes.append(category)
    if not codes:
        tags = {label.lower() for label in labels}
        for category in CATEGORIES:
            if tags & set(category["interests"]) and category["code"] not in codes:
                codes.append(category["code"])
    if not codes:
        codes = [c["code"] for c in CATEGORIES[:3]]
    return [CATEGORY_BY_CODE[code] for code in codes[:3]]


def assessment_context(user) -> dict:
    sessions = (
        AssessmentSession.query.filter_by(user_id=user.id, status="completed")
        .order_by(AssessmentSession.completed_at.desc())
        .limit(3)
        .all()
    )
    in_progress = (
        AssessmentSession.query.filter_by(user_id=user.id, status="in_progress")
        .order_by(AssessmentSession.started_at.desc())
        .first()
    )
    return {
        "recommended": recommended_categories(user),
        "sessions": sessions,
        "in_progress": in_progress,
        "category_labels": {c["code"]: c["label"] for c in CATEGORY_BY_CODE.values()},
    }


# ---------------------------------------------------------------------------
# Step 5 - skill discovery results
# ---------------------------------------------------------------------------
def results_context(user) -> dict:
    profile = profile_service.build_profile(user)
    sessions = (
        AssessmentSession.query.filter_by(user_id=user.id, status="completed")
        .order_by(AssessmentSession.completed_at.desc())
        .limit(3)
        .all()
    )
    return {
        "profile": profile,
        "sessions": sessions,
        "latest_session": sessions[0] if sessions else None,
        "has_assessment": bool(sessions),
    }


# ---------------------------------------------------------------------------
# Step 6 - roadmap
# ---------------------------------------------------------------------------
def roadmap_context(user) -> dict:
    nodes = roadmap_service.path_nodes(user)
    return {
        "nodes": nodes,
        "progress": roadmap_service.roadmap_progress(user),
    }


# ---------------------------------------------------------------------------
# Finishing / skipping
# ---------------------------------------------------------------------------
def finish(user) -> tuple[bool, str]:
    if not required_complete(user):
        return False, "Complete your profile and interests first — the other steps are optional."
    profile = ensure_profile(user)
    profile.onboarding_step = "done"
    profile.onboarded = True
    profile.onboarding_completed_at = utcnow()
    db.session.commit()
    activity_service.log(user.id, "onboarding", "Finished the guided setup")
    return True, "Setup complete. Explore SkillTrace at your own pace."
