"""Personalised growth roadmap generation.

Each item stores the reason it exists, so the learner always knows *why* a step
was recommended. The roadmap is regenerated gently: existing items keep their
status and only missing steps are added.

Integrity rules
---------------
* A step is only marked complete when there is real completion data for it
  (a submitted challenge, a completed assessment in that dimension, or verified
  evidence). Nothing is invented.
* Interest-only signals never complete a step.
"""
from __future__ import annotations

from backend.extensions import db
from backend.models import Challenge, RoadmapItem
from backend.services import profile_service
from backend.services.competency_map import (
    CATEGORY_BY_CODE,
    DIFFICULTY_LABELS,
    dimension_colour,
    dimension_label,
)

DIFFICULTY_FOR_LEVEL = {
    "not_assessed": 1,
    "insufficient": 1,
    "developing": 2,
    "demonstrated": 3,
}

MAX_ITEMS = 8

# Plain-language explanation of what each kind of step involves. Used by the
# interactive roadmap when there is no challenge summary to show.
KIND_SUMMARIES = {
    "challenge": "Open the challenge, read its published rubric and submit your working and reasoning.",
    "assessment": "Answer 5–9 adaptive questions. You get a competency breakdown with its limits.",
    "evidence": "Upload your work, explain your contribution and answer three follow-up questions.",
    "practice": "A short practice exercise you can do right now and write down what you learned.",
    "mentorship": "Read a mentor’s profile, choose one who matches your goal and send a short request.",
    "learning": "Work through a focused learning activity in this area.",
}

KIND_LABELS = {
    "challenge": "Practical challenge",
    "assessment": "Adaptive assessment",
    "evidence": "Verified evidence",
    "practice": "Practice activity",
    "mentorship": "Mentor conversation",
    "learning": "Learning activity",
}

STATE_LABELS = {
    "completed": "Completed",
    "current": "Up next",
    "available": "Available",
    "locked": "Locked",
}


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
                "estimated_minutes": challenge.estimated_minutes or 20,
                "is_optional": False,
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
                    "estimated_minutes": 15,
                    "is_optional": False,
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
                    "estimated_minutes": 15,
                    "is_optional": True,
                }
            )

    # 4) Untested dimensions: a short assessment gives a baseline. Prefer the
    #    dimension behind an interest the student chose during onboarding.
    untested = [c for c, s in summaries.items() if s["level"] == "not_assessed"]
    if untested:
        ordered = sorted(untested, key=lambda c: (len(summaries[c]["interests"]) == 0, c))
        code = ordered[0]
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
                    "estimated_minutes": 10,
                    "is_optional": False,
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
                    "estimated_minutes": 15,
                    "is_optional": True,
                }
            )

    return suggestions


def _auto_complete_items(user) -> int:
    """Complete steps that have real completion data behind them."""
    submitted = {s.challenge_id for s in user.submissions}
    completed_dimensions = {
        CATEGORY_BY_CODE[s.category]["dimension"]
        for s in user.sessions
        if s.status == "completed" and s.category in CATEGORY_BY_CODE
    }
    verified_dimensions = {
        e.dimension for e in user.evidence if e.verification_status == "verified"
    }
    changed = 0
    for item in user.roadmap_items:
        if item.status == "completed":
            continue
        done = False
        if item.kind == "challenge" and item.challenge_id and item.challenge_id in submitted:
            done = True
        elif item.kind == "assessment" and item.dimension in completed_dimensions:
            done = True
        elif item.kind == "evidence" and item.dimension in verified_dimensions:
            done = True
        if done:
            item.status = "completed"
            changed += 1
    return changed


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
                is_optional=bool(spec.get("is_optional", False)),
                estimated_minutes=spec.get("estimated_minutes"),
                link_url=spec.get("link_url"),
                link_label=spec.get("link_label", "Open"),
                challenge_id=spec.get("challenge_id"),
            )
        )
        added += 1

    auto_completed = _auto_complete_items(user)

    if added or auto_completed:
        db.session.commit()
    return sorted(
        user.roadmap_items,
        key=lambda i: (i.status == "completed", i.priority, i.id),
    )


def path_nodes(user) -> list[dict]:
    """Ordered roadmap nodes for the interactive learning path.

    States:
      completed  - real completion data exists
      current    - the next required step the student should do now
      available  - an optional recommended activity (open at any time)
      locked     - a required step after the current one (prerequisite first)
    """
    items = sync_roadmap(user)
    ordered = sorted(items, key=lambda i: (i.priority, i.id))
    nodes: list[dict] = []
    current_found = False

    for index, item in enumerate(ordered, start=1):
        if item.is_done:
            state = "completed"
        elif item.is_optional:
            state = "available"
        elif not current_found:
            state = "current"
            current_found = True
        else:
            state = "locked"

        challenge = item.challenge
        summary = (
            challenge.summary if challenge
            else KIND_SUMMARIES.get(item.kind, "A focused activity recommended from your profile.")
        )
        minutes = item.estimated_minutes or (challenge.estimated_minutes if challenge else None)

        nodes.append(
            {
                "item": item,
                "number": index,
                "state": state,
                "state_label": STATE_LABELS[state],
                "is_optional": bool(item.is_optional),
                "kind_label": KIND_LABELS.get(item.kind, item.kind.title()),
                "summary": summary,
                "estimated_minutes": minutes,
                "dimension_label": dimension_label(item.dimension) if item.dimension else None,
                "dimension_colour": dimension_colour(item.dimension) if item.dimension else None,
            }
        )
    return nodes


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
