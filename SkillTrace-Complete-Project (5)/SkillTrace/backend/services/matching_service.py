"""Explanation-first matching: mentors, opportunities and collaborators.

Every recommendation carries a human-readable reason string built from the
student's own evidence, so nobody has to guess why something was suggested.
Nothing here guarantees an internship, placement or mentor acceptance.
"""
from __future__ import annotations

from backend.models import Opportunity, User
from backend.services import profile_service
from backend.services.competency_map import DIMENSION_BY_CODE, dimension_label

WEAK_LEVELS = {"not_assessed", "insufficient", "developing"}


def _mentor_tags(mentor_profile) -> set[str]:
    tags = {t.lower() for t in (mentor_profile.expertise or [])}
    tags |= {t.lower() for t in (mentor_profile.can_guide or [])}
    tags |= {t.lower() for t in (mentor_profile.mentorship_areas or [])}
    return tags


def recommend_mentors(student, limit: int = 6) -> list[dict]:
    """Score mentors against the student's growth areas and interests.

    A mentor the student is already talking to is not re-suggested here - active
    and pending requests are listed separately in the UI.
    """
    gaps = profile_service.profile_gaps(student)
    summaries = profile_service.dimension_summaries(student)
    interests = student.student_profile.interest_list if student.student_profile else []

    have_evidence = any(s["is_evidence_based"] for s in summaries.values())

    from backend.models import MentorRequest

    already_contacted = {
        request.mentor_id
        for request in MentorRequest.query.filter(
            MentorRequest.student_id == student.id,
            MentorRequest.status.in_(("pending", "accepted")),
        )
    }

    mentors = User.query.join(User.mentor_profile).filter(User.role == "mentor").all()

    results = []
    for mentor in mentors:
        profile = mentor.mentor_profile
        if not profile or mentor.id in already_contacted:
            continue
        tags = _mentor_tags(profile)
        earned = 0.0
        possible = 0.0
        reasons: list[str] = []
        focus_areas: list[str] = []
        covered = 0

        for gap in gaps:
            possible += 100 * gap["weight"]
            label = gap["label"]
            if gap["code"] in (profile.expertise or []):
                earned += 100 * gap["weight"]
                covered += 1
                if gap["level"] == "developing":
                    reasons.append(
                        f"{label} is still developing on your profile ({gap['score']}/100), and "
                        f"{mentor.first_name} mentors {label.lower()} professionally."
                    )
                else:
                    reasons.append(
                        f"You have no evidence yet in {label.lower()}; {mentor.first_name} works in it, "
                        "so a first conversation would give you a starting point."
                    )
                focus_areas.append(label)
                continue

            hit = next(
                (
                    comp
                    for comp in gap["competencies"]
                    if any(comp.lower() in t or t in comp.lower() for t in tags if len(t) > 3)
                ),
                None,
            )
            if hit:
                earned += 45 * gap["weight"]
                covered += 1
                reasons.append(
                    f"They can coach “{hit}” specifically, which your evidence lists as practice-worthy."
                )
                focus_areas.append(hit)

        interest_hits = [i for i in interests if i.lower() in tags]
        if interest_hits:
            earned += 12 * min(2, len(interest_hits))
            possible += 24
            reasons.append("Shared interest: " + ", ".join(interest_hits[:3]) + ".")

        if possible == 0:
            fallback = [d for d in (profile.expertise or []) if d in DIMENSION_BY_CODE]
            score = 55 if fallback else 35
            reasons.append(
                "Your profile does not yet show enough evidence, so this is based on the areas "
                "this mentor covers rather than on your results."
                if not have_evidence
                else "Suggested from the areas this mentor covers."
            )
            focus_areas = [dimension_label(d) for d in fallback[:2]]
        else:
            score = min(97, round(earned / possible * 100))

        if score <= 0:
            continue

        results.append(
            {
                "mentor": mentor,
                "profile": profile,
                "score": score,
                "reasons": reasons[:3],
                "focus_areas": list(dict.fromkeys(focus_areas))[:3],
                "covered_gaps": covered,
                "total_gaps": len(gaps),
                "basis": "evidence" if have_evidence else "interests",
            }
        )

    results.sort(
        key=lambda r: (r["covered_gaps"], r["score"], r["profile"].years_experience or 0),
        reverse=True,
    )
    return results[:limit]


def recommend_opportunities(student, limit: int = 8) -> list[dict]:
    """Compare each opportunity's required skills with demonstrated competencies."""
    summaries = profile_service.dimension_summaries(student)
    opportunities = Opportunity.query.all()
    results = []

    for opp in opportunities:
        required = [s for s in (opp.skills or []) if s in DIMENSION_BY_CODE]
        if not required:
            score = 40
            matched, developing, gaps = [], [], []
        else:
            matched = [d for d in required if summaries[d]["level"] == "demonstrated"]
            developing = [d for d in required if summaries[d]["level"] == "developing"]
            gaps = [d for d in required if summaries[d]["level"] in ("not_assessed", "insufficient")]
            score = round(
                100 * (len(matched) + 0.5 * len(developing)) / len(required)
            )

        if matched:
            reason = (
                "Recommended because your profile demonstrates "
                + ", ".join(dimension_label(d).lower() for d in matched)
                + ", which this opportunity asks for."
            )
        elif developing:
            reason = (
                "A stretch opportunity: your "
                + ", ".join(dimension_label(d).lower() for d in developing)
                + " is developing and this listing would exercise it."
            )
        else:
            reason = (
                "Shown for exploration — your profile does not yet contain evidence for the "
                "skills this opportunity lists."
            )

        gap_note = ""
        if gaps:
            gap_note = (
                "You may want to strengthen "
                + ", ".join(dimension_label(d).lower() for d in gaps)
                + " before applying — a challenge or verified project in that area would help."
            )

        results.append(
            {
                "opportunity": opp,
                "score": score,
                "reason": reason,
                "gap_note": gap_note,
                "matched": matched,
                "developing": developing,
                "gaps": gaps,
            }
        )

    results.sort(key=lambda r: r["score"], reverse=True)
    return results[:limit]


def recommend_collaborators(student, limit: int = 4) -> list[dict]:
    """Suggest peers whose demonstrated strengths complement this learner's gaps.

    Roles are never assigned automatically and requests always need consent.
    """
    my = profile_service.dimension_summaries(student)
    my_interests = set(i.lower() for i in (student.student_profile.interest_list if student.student_profile else []))
    others = User.query.filter(User.role == "student", User.id != student.id).all()

    results = []
    for other in others:
        theirs = profile_service.dimension_summaries(other)
        reasons: list[str] = []
        score = 0
        pairings = []

        for dim, meta in DIMENSION_BY_CODE.items():
            mine, their = my.get(dim, {}), theirs.get(dim, {})
            if not mine or not their:
                continue
            if their.get("level") == "demonstrated" and mine.get("level") in WEAK_LEVELS:
                score += 22
                pairings.append(dim)
                reasons.append(
                    f"{other.first_name} has demonstrated {meta['label'].lower()}, "
                    f"which is an area your profile is still building."
                )
            elif mine.get("level") == "demonstrated" and their.get("level") in WEAK_LEVELS:
                score += 12
                reasons.append(
                    f"You could support {other.first_name} with "
                    f"{meta['label'].lower()}, where they are still building evidence."
                )

        other_interests = set(
            i.lower() for i in (other.student_profile.interest_list if other.student_profile else [])
        )
        shared = my_interests & other_interests
        if shared:
            score += 8 * min(3, len(shared))
            reasons.append("Shared interests: " + ", ".join(sorted(shared)[:3]) + ".")

        if not pairings and not shared:
            continue

        idea = "A small shared build"
        if shared:
            idea = f"A joint mini-project around {sorted(shared)[0]}"
        elif pairings:
            idea = f"A project pairing {DIMENSION_BY_CODE[pairings[0]]['label'].lower()} with your stronger areas"

        results.append(
            {
                "student": other,
                "score": min(97, score),
                "reasons": reasons[:3],
                "pairing_dimensions": pairings,
                "project_idea": idea,
            }
        )

    results.sort(key=lambda r: r["score"], reverse=True)
    return results[:limit]
