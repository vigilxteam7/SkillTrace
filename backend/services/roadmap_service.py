"""Personalised growth roadmap generation.

Each item stores the reason it exists, so the learner always knows *why* a step
was recommended. The roadmap is regenerated gently: existing items keep their
status and only missing steps are added.
"""
from __future__ import annotations

from backend.extensions import db
from backend.models import Challenge, ChallengeSubmission, RoadmapItem
from backend.services import profile_service
from backend.services.competency_map import DIFFICULTY_LABELS, dimension_label

DIFFICULTY_FOR_LEVEL = {
    "not_assessed": 1,
    "insufficient": 1,
    "developing": 2,
    "demonstrated": 3,
}

MAX_ITEMS = 8


def _existing_titles(user) -> set[str]:
    return {item.title for item in user.roadmap_items}


def _pick_challenge(user, dimension: str, level: str):
    done_ids = {s.challenge_id for s in user.submissions}
    preferred = DIFFICULTY_FOR_LEVEL.get(level, 2)
    candidates = [
        c for c in Challenge.query.filter_by(dimension=dimension, is_active=True).all()
        if c.id not in done_ids
    ]
    if not candidates:
        return None
    candidates.sort(key=lambda c: (abs(c.difficulty - preferred), c.id))
    return candidates[0]


def build_suggestions(user) -> list[dict]:
    """Return ordered roadmap step specs without touching the database."""
    summaries = profile_service.dimension_summaries(user)
    gaps = profile_service.profile_gaps(user)
    suggestions: list[dict] = []
    taken = _existing_titles(user)

    # 1) A practical challenge for each of the top growth areas.
    for gap in gaps[:3]:
        challenge = _pick_challenge(user, gap["code"], gap["level"])
        if not challenge:
            continue
        summary = summaries[gap["code"]]
        reasons = [
            f"Your {summary['label'].lower()} profile is “{summary['level_label'].lower()}”"
            + (f" ({summary['score']}/100)" if summary["is_evidence_based"] else "")
            + ".",
            f"This {DIFFICULTY_LABELS[challenge.difficulty].lower()} challenge produces fresh evidence "
            "in that dimension and takes about "
            f"{challenge.estimated_minutes or 20} minutes.",
        ]
        if gap["competencies"]:
            reasons.append("It specifically exercises: " + ", ".join(gap["competencies"][:2]) + ".")
        suggestions.append(
            {
                "title": challenge.title,
                "kind": "challenge",
                "dimension": gap["code"],
                "priority": 1 if gap["weight"] >= 0.9 else 2,
                "reason": " ".join(reasons),
                "link_url": f"/challenges/{challenge.slug}",
                "link_label": "Start challenge",
                "challenge_id": challenge.id,
            }
        )

    # 2) Verification step for demonstrated-but-unverified dimensions.
    for code, summary in summaries.items():
        if summary["level"] == "demonstrated" and summary["evidence_count"] <= 1:
            title = f"Add a verified piece of evidence for {summary['label'].lower()}"
            if title in taken:
                continue
            suggestions.append(
                {
                    "title": title,
                    "kind": "evidence",
                    "dimension": code,
                    "priority": 2,
                    "reason": (
                        "You have demonstrated this once. One more verified submission makes the claim "
                        "strong enough to show a mentor or an internship reviewer."
                    ),
                    "link_url": "/evidence/new",
                    "link_label": "Submit evidence",
                }
            )
            break

    # 3) Explanation practice when communication lags behind technical work.
    comm = summaries.get("communication", {})
    tech = [s for c, s in summaries.items() if c in ("technical", "execution")]
    if comm and comm["level"] in ("developing", "not_assessed", "insufficient") \
            and any(t["level"] == "demonstrated" for t in tech):
        title = "Practise explaining your technical work in plain language"
        if title not in taken:
            suggestions.append(
                {
                    "title": title,
                    "kind": "practice",
                    "dimension": "communication",
                    "priority": 2,
                    "reason": (
                        "Your technical work is stronger than your communication evidence. "
                        "Being able to explain a project in two minutes is what converts a good build "
                        "into an interview or a demo."
                    ),
                    "link_url": "/challenges/explain-a-concept-simply",
                    "link_label": "Open the activity",
                }
            )

    # 4) Untested dimensions: a short assessment gives a baseline.
    untested = [c for c, s in summaries.items() if s["level"] == "not_assessed"]
    if untested:
        code = untested[0]
        title = f"Take a baseline assessment in {dimension_label(code).lower()}"
        if title not in taken:
            suggestions.append(
                {
                    "title": title,
                    "kind": "assessment",
                    "dimension": code,
                    "priority": 3,
                    "reason": (
                        "This dimension has no evidence yet. A 5–9 question adaptive run creates a "
                        "starting point, even if the result is only 'developing'."
                    ),
                    "link_url": "/assess",
                    "link_label": "Start assessment",
                }
            )

    # 5) A human conversation once there is something to talk about.
    if len(gaps) >= 2:
        title = "Talk to a mentor about your two weakest dimensions"
        if title not in taken:
            suggestions.append(
                {
                    "title": title,
                    "kind": "mentorship",
                    "dimension": gaps[0]["code"],
                    "priority": 3,
                    "reason": (
                        "You have enough evidence for a mentor to react to: "
                        + " and ".join(g["label"].lower() for g in gaps[:2])
                        + " are both worth a short conversation. Mentors accept or decline every request, "
                        "so nothing is assumed."
                    ),
                    "link_url": "/mentors",
                    "link_label": "Find mentors",
                }
            )

    return suggestions


def sync_roadmap(user) -> list[RoadmapItem]:
    """Create any missing roadmap items (max MAX_ITEMS) and return the full list."""
    existing = _existing_titles(user)
    suggestions = build_suggestions(user)
    added = 0

    for spec in suggestions:
        if spec["title"] in existing:
            continue
        if len(user.roadmap_items) + added >= MAX_ITEMS:
            break
        db.session.add(
            RoadmapItem(
                user_id=user.id,
                title=spec["title"],
                kind=spec["kind"],
                reason=spec["reason"],
                dimension=spec.get("dimension"),
                priority=spec.get("priority", 3),
                link_url=spec.get("link_url"),
                link_label=spec.get("link_label", "Open"),
                challenge_id=spec.get("challenge_id"),
            )
        )
        added += 1

    if added:
        db.session.commit()
    return sorted(
        user.roadmap_items,
        key=lambda i: (i.status == "completed", i.priority, i.id),
    )


def roadmap_progress(user) -> dict:
    items = user.roadmap_items
    total = len(items)
    done = len([i for i in items if i.status == "completed"])
    active = len([i for i in items if i.status == "in_progress"])
    return {
        "total": total,
        "done": done,
        "active": active,
        "percent": round(done / total * 100) if total else 0,
    }
