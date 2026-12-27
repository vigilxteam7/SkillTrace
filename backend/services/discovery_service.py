"""Exploration-first suggestions.

An interest only produces a *suggestion* of where to look. It is recorded as a
non-evidence signal (confidence 0.15) and can never create a competency level.
"""
from __future__ import annotations

from backend.services.competency_map import CATEGORIES, INTEREST_OPTIONS

# Extra activity phrases that hint at a category (used only for suggestions).
ACTIVITY_HINTS = {
    "programming": ["code", "coding", "app", "website", "software", "python", "script"],
    "problem-solving": ["puzzle", "solve", "strategy", "logic", "chess", "plan"],
    "communication": ["speak", "debate", "explain", "present", "teach", "team"],
    "creative-design": ["draw", "design", "art", "edit", "video", "music", "sketch"],
    "research-analysis": ["research", "read", "data", "survey", "experiment", "study"],
    "electronics": ["circuit", "arduino", "robot", "solder", "sensor", "repair"],
    "writing": ["write", "blog", "story", "essay", "journal", "content"],
}


def suggest_from_interests(interests: list[str], activities_text: str = "") -> dict:
    """Return ranked category + dimension suggestions with plain-language reasons."""
    chosen = [i.lower() for i in interests]
    text = (activities_text or "").lower()

    scored = []
    for category in CATEGORIES:
        reasons = []
        score = 0
        for tag in category["interests"]:
            if tag in chosen:
                score += 3
                reasons.append(f"you selected “{tag}”")
        for hint in ACTIVITY_HINTS.get(category["code"], []):
            if hint in text:
                score += 1
                if f"you described something related to “{hint}”" not in reasons:
                    reasons.append(f"you described something related to “{hint}”")
        if score:
            scored.append({"category": category, "score": score, "reasons": reasons})

    scored.sort(key=lambda s: s["score"], reverse=True)
    top = scored[:3]

    suggestions = [
        {
            "category": item["category"]["code"],
            "category_label": item["category"]["label"],
            "dimension": item["category"]["dimension"],
            "blurb": item["category"]["blurb"],
            "reason": "Because " + " and ".join(dict.fromkeys(item["reasons"])) + ".",
        }
        for item in top
    ]

    return {
        "suggestions": suggestions,
        "note": (
            "These are starting points, not conclusions. An interest is not proof of skill — "
            "each suggestion opens a mini-challenge so you can find out by doing."
        ),
    }


def interest_confidence() -> float:
    """Deliberately low: exploration never counts as evidence."""
    return 0.15
