"""Exploration-first flow."""
from __future__ import annotations

from backend.extensions import db
from backend.models import Challenge, DiscoveryResponse, StudentProfile
from backend.services import activity_service, discovery_service, profile_service

STARTER_DIFFICULTY = 1


def submit_exploration(user, interests: list[str], activities_text: str,
                       energising: str) -> dict:
    result = discovery_service.suggest_from_interests(interests, activities_text)
    suggestions = result["suggestions"]

    record = DiscoveryResponse(
        user_id=user.id,
        interests=interests,
        enjoyed_activities=activities_text,
        energising_moment=energising,
        suggested_dimensions=[s["dimension"] for s in suggestions],
        suggested_categories=[s["category"] for s in suggestions],
        confidence_note=result["note"],
    )
    db.session.add(record)

    # Keep the student profile's interests in sync (used by matching).
    profile = user.student_profile
    if profile is None:
        profile = StudentProfile(user_id=user.id)
        db.session.add(profile)
        db.session.flush()
    merged = list(dict.fromkeys(list(profile.interests or []) + interests))
    profile.interests = merged[:12]
    db.session.commit()

    # Record interests as NON-evidence signals: they influence suggestions only.
    for suggestion in suggestions:
        profile_service.add_signal(
            user_id=user.id,
            dimension=suggestion["dimension"],
            competency=suggestion["category_label"],
            source="discovery",
            source_id=record.id,
            strength=0.2,
            confidence=discovery_service.interest_confidence(),
            note=f"Interest exploration only — not evidence of skill ({suggestion['category_label']})",
            is_evidence=False,
        )

    activity_service.log(
        user.id, "discovery",
        "Explored interests: " + ", ".join(interests[:4]) if interests else "Explored interests",
    )
    return {"suggestions": suggestions, "note": result["note"], "interests": interests}


def starter_challenges(suggestions: list[dict], limit_per_category: int = 1) -> list[Challenge]:
    picked: list[Challenge] = []
    for suggestion in suggestions:
        challenge = (
            Challenge.query.filter_by(category=suggestion["category"], is_active=True)
            .order_by(Challenge.difficulty)
            .first()
        )
        if challenge:
            picked.append(challenge)
    return picked
