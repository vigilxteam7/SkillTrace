"""Aggregate skill signals into the evidence-based SkillTrace profile.

Design rules that keep the profile honest:
  * Interests (source="discovery") are stored but NEVER raise a competency level.
  * A dimension needs a minimum amount of evidence before it can be labelled
    "demonstrated"; below that the learner sees "Insufficient evidence".
  * A weak score is shown as "Developing" with a next step - never as a
    permanent negative label. Every dimension can improve with new evidence.
"""
from __future__ import annotations

from collections import defaultdict

from backend.extensions import db
from backend.models import SkillSignal, utcnow
from backend.services.competency_map import DIMENSION_BY_CODE, DIMENSIONS, LEVELS, SOURCE_LABELS

MIN_CONFIDENCE_DEMONSTRATED = 1.2
MIN_CONFIDENCE_ANY = 0.7
DEMONSTRATED_SCORE = 0.65


def add_signal(user_id: int, dimension: str, competency: str | None, source: str,
               strength: float, confidence: float, source_id: int | None = None,
               note: str | None = None, is_evidence: bool = True) -> SkillSignal:
    """Record one atomic observation behind the profile."""
    signal = SkillSignal(
        user_id=user_id,
        dimension=dimension,
        competency=competency,
        source=source,
        source_id=source_id,
        strength=max(0.0, min(1.0, float(strength))),
        confidence=max(0.0, min(1.0, float(confidence))),
        is_evidence=is_evidence,
        note=(note or "")[:300],
    )
    db.session.add(signal)
    db.session.commit()
    return signal


def _level_for(evidence: list[SkillSignal]) -> tuple[str, float, float]:
    """Return (level_code, score 0..1, confidence_total)."""
    if not evidence:
        return "not_assessed", 0.0, 0.0
    confidence_total = sum(s.confidence for s in evidence)
    weighted = sum(s.strength * s.confidence for s in evidence)
    score = weighted / confidence_total if confidence_total else 0.0

    if confidence_total < MIN_CONFIDENCE_ANY:
        return "insufficient", score, confidence_total
    if score >= DEMONSTRATED_SCORE and confidence_total >= MIN_CONFIDENCE_DEMONSTRATED:
        return "demonstrated", score, confidence_total
    return "developing", score, confidence_total


def _strength_label(confidence_total: float) -> str:
    if confidence_total >= 1.8:
        return "Strong"
    if confidence_total >= 0.9:
        return "Moderate"
    if confidence_total > 0:
        return "Early"
    return "None"


def dimension_summaries(user) -> dict[str, dict]:
    """Per-dimension roll-up used by the profile, radar chart and matching."""
    signals = SkillSignal.query.filter_by(user_id=user.id).all()
    by_dim: dict[str, list[SkillSignal]] = defaultdict(list)
    interests_by_dim: dict[str, list[str]] = defaultdict(list)

    for signal in signals:
        if signal.is_evidence:
            by_dim[signal.dimension].append(signal)
        else:
            interests_by_dim[signal.dimension].append(signal.competency or "")

    summaries: dict[str, dict] = {}
    for dimension in DIMENSIONS:
        code = dimension["code"]
        evidence = sorted(by_dim.get(code, []), key=lambda s: s.created_at, reverse=True)
        level, score, confidence_total = _level_for(evidence)
        level_meta = LEVELS[level]

        # Distinct competencies, strongest first.
        by_competency: dict[str, list[SkillSignal]] = defaultdict(list)
        for signal in evidence:
            by_competency[signal.competency or "General"].append(signal)
        competencies = []
        for name, items in by_competency.items():
            conf = sum(i.confidence for i in items)
            strength = sum(i.strength * i.confidence for i in items) / conf if conf else 0
            competencies.append(
                {
                    "name": name,
                    "strength": round(strength * 100),
                    "confidence": round(min(1.0, conf) * 100),
                    "sources": sorted({SOURCE_LABELS.get(i.source, i.source) for i in items}),
                    "count": len(items),
                    "last_note": items[0].note,
                    "date": items[0].created_at,
                }
            )
        competencies.sort(key=lambda c: c["strength"], reverse=True)

        developing = [c["name"] for c in competencies if c["strength"] < 60]
        sources_used = sorted({SOURCE_LABELS.get(s.source, s.source) for s in evidence})

        summaries[code] = {
            "code": code,
            "label": dimension["label"],
            "short": dimension["short"],
            "blurb": dimension["blurb"],
            "colour": dimension["colour"],
            "level": level,
            "level_label": level_meta["label"],
            "level_tone": level_meta["tone"],
            "level_description": level_meta["description"],
            "advice": level_meta["advice"],
            "score": round(score * 100),
            "confidence_total": round(confidence_total, 2),
            "evidence_strength": _strength_label(confidence_total),
            "evidence_count": len(evidence),
            "competencies": competencies,
            "development_areas": developing,
            "sources": sources_used,
            "interests": [i for i in interests_by_dim.get(code, []) if i],
            "last_updated": evidence[0].created_at if evidence else None,
            "is_evidence_based": bool(evidence),
        }
    return summaries


def radar_points(summaries: dict[str, dict], radius: float = 74.0,
                 centre: tuple[float, float] = (120.0, 110.0),
                 include_unassessed: bool = True) -> list[tuple[float, float]]:
    """Six chart points (one per dimension) for the SVG radar in the UI."""
    import math

    points = []
    count = len(DIMENSIONS)
    for index, dimension in enumerate(DIMENSIONS):
        summary = summaries.get(dimension["code"], {})
        value = summary.get("score", 0) / 100 if include_unassessed else 0
        if summary.get("level") in (None, "not_assessed"):
            value = 0.04  # tiny visible dot so the axis is not blank
        angle = math.pi * 2 * index / count - math.pi / 2
        points.append(
            (
                centre[0] + math.cos(angle) * radius * value,
                centre[1] + math.sin(angle) * radius * value,
            )
        )
    return [(round(x, 1), round(y, 1)) for x, y in points]


def radar_rings(radius: float = 74.0, centre: tuple[float, float] = (120.0, 110.0),
                levels: int = 4) -> list[str]:
    """Grid polygons for the radar chart, as ready-to-use SVG point strings."""
    import math

    rings = []
    count = len(DIMENSIONS)
    for level in range(1, levels + 1):
        scale = level / levels
        points = []
        for index in range(count):
            angle = math.pi * 2 * index / count - math.pi / 2
            points.append(
                f"{round(centre[0] + math.cos(angle) * radius * scale, 1)},"
                f"{round(centre[1] + math.sin(angle) * radius * scale, 1)}"
            )
        rings.append(" ".join(points))
    return rings


def radar_axes(radius: float = 74.0, centre: tuple[float, float] = (120.0, 110.0)):
    """Axis end-points and label anchors for the radar chart."""
    import math

    axes = []
    count = len(DIMENSIONS)
    for index, dimension in enumerate(DIMENSIONS):
        angle = math.pi * 2 * index / count - math.pi / 2
        x = centre[0] + math.cos(angle) * radius
        y = centre[1] + math.sin(angle) * radius
        # Labels sit outside the rings and are always centre-anchored so that
        # long names such as "Problem solving" stay inside the chart box.
        lx = centre[0] + math.cos(angle) * (radius + 22)
        ly = centre[1] + math.sin(angle) * (radius + 17)
        anchor = "middle"
        axes.append(
            {
                "code": dimension["code"],
                "short": dimension["short"],
                "x": round(x, 1),
                "y": round(y, 1),
                "label_x": round(lx, 1),
                "label_y": round(ly, 1),
                "anchor": anchor,
            }
        )
    return axes


def build_profile(user) -> dict:
    """Everything the profile page and dashboard need, in one dict."""
    summaries = dimension_summaries(user)
    dimensions = []
    for dimension in DIMENSIONS:
        summary = summaries[dimension["code"]]
        summary["meta"] = dimension
        dimensions.append(summary)

    assessed = [d for d in dimensions if d["level"] != "not_assessed"]
    demonstrated = [d for d in dimensions if d["level"] == "demonstrated"]
    developing = [d for d in dimensions if d["level"] == "developing"]
    strengths = sorted(demonstrated, key=lambda d: d["score"], reverse=True)
    growth = sorted(
        developing + [d for d in dimensions if d["level"] == "insufficient"],
        key=lambda d: d["score"],
    )

    verified_evidence = [e for e in user.evidence if e.verification_status == "verified"]
    completed_challenges = [s for s in user.submissions]
    completed_assessments = [s for s in user.sessions if s.status == "completed"]
    roadmap_done = [i for i in user.roadmap_items if i.status == "completed"]

    # Profile completeness is a nudge, never a grade.
    completion = 0
    completion += int(len(assessed) / len(DIMENSIONS) * 55)
    completion += 10 if verified_evidence else 0
    completion += 10 if completed_challenges else 0
    completion += 10 if completed_assessments else 0
    completion += 10 if roadmap_done else 0
    completion += 5 if (user.student_profile and user.student_profile.interests) else 0
    completion = min(100, completion)

    return {
        "summary_map": summaries,
        "dimensions": dimensions,
        "radar": radar_points(summaries),
        "radar_axes": radar_axes(),
        "radar_rings": radar_rings(),
        "assessed_count": len(assessed),
        "demonstrated_count": len(demonstrated),
        "developing_count": len(developing),
        "strengths": strengths,
        "growth_areas": growth,
        "verified_evidence": verified_evidence,
        "unverified_evidence": [e for e in user.evidence if e.verification_status != "verified"],
        "completed_challenges": completed_challenges,
        "completed_assessments": completed_assessments,
        "roadmap_done": roadmap_done,
        "roadmap_total": len(user.roadmap_items),
        "completion": completion,
        "interests": (user.student_profile.interest_list if user.student_profile else []),
        "last_activity": max(
            [d["last_updated"] for d in dimensions if d["last_updated"]], default=None
        ),
        "generated_at": utcnow(),
    }


def profile_gaps(user) -> list[dict]:
    """Dimensions worth working on next, with a weight for the matching engine."""
    summaries = dimension_summaries(user)
    gaps = []
    for dimension in DIMENSIONS:
        summary = summaries[dimension["code"]]
        if summary["level"] == "developing" and summary["score"] >= 70:
            # Strong but thinly evidenced: the fix is more evidence, not a mentor
            # or a foundation challenge, so this is not treated as a growth gap.
            continue
        if summary["level"] == "developing":
            weight = 1.0
        elif summary["level"] == "insufficient":
            weight = 0.9
        elif summary["level"] == "not_assessed":
            weight = 0.6 if summary["interests"] else 0.45
        else:
            continue
        gaps.append(
            {
                "code": dimension["code"],
                "label": dimension["label"],
                "weight": weight,
                "level": summary["level"],
                "score": summary["score"],
                "competencies": summary["development_areas"],
            }
        )
    gaps.sort(key=lambda g: g["weight"] * (1 - g["score"] / 100), reverse=True)
    return gaps
