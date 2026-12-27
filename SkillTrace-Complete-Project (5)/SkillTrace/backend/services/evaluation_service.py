"""Transparent, rule-based evaluation for challenges and evidence verification.

There is NO external AI service in this pipeline. Every score is produced by
deterministic keyword / structure checks that are published in the UI, so a
learner can see exactly why a criterion was met. The documentation and the UI say
this plainly - we never imply a human or an LLM reviewed the work.
"""
from __future__ import annotations

import re

REFLECTION_WORDS = (
    "would", "next time", "improv", "learn", "instead", "better", "regret",
    "change", "hardest", "difficult", "struggl",
)
ACTION_WORDS = (
    "i built", "i wrote", "i designed", "i coded", "i tested", "i measured",
    "i used", "i drew", "i analysed", "i analyzed", "i created", "i debug",
)


def word_count(text: str) -> int:
    return len(re.findall(r"[A-Za-z0-9']+", text or ""))


def _keyword_hits(text: str, keywords: list[str]) -> list[str]:
    lowered = (text or "").lower()
    return [k for k in keywords if k.lower() in lowered]


def evaluate_criterion(criterion: dict, text: str, has_file: bool = False,
                       has_link: bool = False) -> dict:
    """Score one rubric criterion between 0 and 1."""
    text = text or ""
    words = word_count(text)
    keywords = criterion.get("keywords", []) or []
    min_words = int(criterion.get("min_words", 0) or 0)
    needs_file = bool(criterion.get("requires_file"))
    threshold = float(criterion.get("threshold", 0.75))
    hits = _keyword_hits(text, keywords)

    score = 0.0
    notes = []

    if needs_file:
        if has_file or has_link:
            score += 0.5
            notes.append("A file or link was attached.")
        else:
            notes.append("This criterion expects an attachment, and none was found.")

    if keywords:
        ratio = len(hits) / len(keywords)
        score += 0.7 * ratio
        if hits:
            notes.append("Your answer covered: " + ", ".join(hits[:5]) + ".")
        else:
            notes.append("None of the expected ideas appeared: " + ", ".join(keywords[:5]) + ".")
    else:
        # Structure-only criterion: length stands in for depth.
        if words >= min_words:
            score += 0.6
            notes.append(f"Length requirement met ({words} words).")
        else:
            score += 0.25
            notes.append(f"A little more depth would help ({words}/{min_words} words).")

    if min_words:
        if words >= min_words:
            if not keywords:
                pass
            else:
                score += 0.3
                notes.append(f"Length requirement met ({words} words).")
        else:
            notes.append(f"Length requirement not met ({words}/{min_words} words).")

    score = max(0.0, min(1.0, score))
    return {
        "criterion": criterion.get("criterion", "Criterion"),
        "weight": int(criterion.get("weight", 0)),
        "hint": criterion.get("hint", ""),
        "score": round(score * 100),
        "met": score >= threshold,
        "notes": notes,
    }


def evaluate_challenge(challenge, content: str, has_file: bool = False,
                       has_link: bool = False) -> dict:
    """Apply the challenge's published rubric. Returns score 0-100 + feedback."""
    rows = []
    total_weight = 0
    earned = 0.0

    rubric = challenge.rubric_list or [
        {"criterion": "Answer recorded", "weight": 100, "min_words": 40,
         "hint": "Explain your reasoning in your own words."}
    ]

    for criterion in rubric:
        row = evaluate_criterion(criterion, content, has_file=has_file, has_link=has_link)
        rows.append(row)
        total_weight += max(1, row["weight"])
        earned += row["weight"] * (row["score"] / 100)

    score = round(earned / total_weight * 100, 1) if total_weight else 0.0
    strengths = [r["criterion"] for r in rows if r["score"] >= 80]
    improvements = [
        f"{r['criterion']}: {r['hint']}" for r in rows if r["score"] < 60 and r["hint"]
    ]

    if score >= 85:
        headline = "Strong submission — the rubric criteria were clearly covered."
    elif score >= 65:
        headline = "Solid submission — most criteria were met, with room to sharpen a couple."
    elif score >= 45:
        headline = "Partial submission — the core idea is there but the rubric asks for more."
    else:
        headline = "Very little of the rubric was covered in this attempt."

    feedback = (
        f"{headline} Scored {score}/100 by the published rubric using keyword and "
        "structure checks (no AI model or human marker was involved). "
        f"Attempt status: {'complete' if score >= 45 else 'try again — a second attempt is always allowed'}."
    )

    return {
        "score": score,
        "criteria": rows,
        "strengths": strengths,
        "improvements": improvements,
        "feedback": feedback,
        "method": "rule_based_rubric",
    }


# ---------------------------------------------------------------------------
# Evidence verification
# ---------------------------------------------------------------------------
VERIFICATION_QUESTIONS = [
    {
        "key": "problem",
        "question": "What real problem does this work solve, and who has the problem?",
        "hint": "Name the problem and the person affected.",
    },
    {
        "key": "contribution",
        "question": "Which parts did you personally build, and which tools or methods did you use?",
        "hint": "Use 'I built…' / 'I used…' so your own contribution is clear.",
    },
    {
        "key": "challenge",
        "question": "What was the hardest part, and what would you do differently next time?",
        "hint": "Reflection words like 'next time' or 'would' help the rubric read this.",
    },
]


def verify_evidence(contribution: str, answers: list[dict]) -> dict:
    """Rule-based plausibility check - NOT proof of authorship on its own.

    score >= 0.75 -> verified, >= 0.4 -> partial, else pending.
    """
    contribution_words = word_count(contribution)
    checked = []

    contribution_ok = contribution_words >= 30
    checked.append(
        {
            "label": "Contribution statement (30+ words)",
            "met": contribution_ok,
            "detail": f"{contribution_words} words written about your own role.",
        }
    )
    score = 0.25 if contribution_ok else 0.1

    by_key = {a.get("key"): (a.get("answer") or "") for a in answers}
    rules = [
        ("problem", lambda t: word_count(t) >= 15, 0.25, "Problem described in 15+ words"),
        (
            "contribution",
            lambda t: word_count(t) >= 15
            and (any(w in t.lower() for w in ACTION_WORDS) or any(w in t.lower() for w in ("i ", "my "))),
            0.25,
            "First-person contribution + tools described (15+ words)",
        ),
        (
            "challenge",
            lambda t: word_count(t) >= 12 and any(w in t.lower() for w in REFLECTION_WORDS),
            0.25,
            "Reflection on difficulty and next steps (12+ words)",
        ),
    ]
    for key, rule, weight, label in rules:
        text = by_key.get(key, "")
        ok = bool(rule(text))
        score += weight if ok else 0.0
        checked.append(
            {
                "label": label,
                "met": ok,
                "detail": f"{word_count(text)} words recorded."
                + ("" if ok else " Add more specific detail."),
            }
        )

    score = round(min(1.0, score), 2)
    if score >= 0.75:
        status = "verified"
        note = ("Follow-up answers matched the verification rubric. The claim is now counted "
                "as evidence, with the caveat that rule-based checks cannot prove authorship.")
    elif score >= 0.4:
        status = "partial"
        note = ("Partially verified. This counts as a weak signal only — complete the follow-up "
                "questions in more detail to firm it up.")
    else:
        status = "pending"
        note = ("Not yet verified. A file upload alone is never treated as proof of skill — "
                "answer the follow-up questions in your own words.")

    return {"score": score, "status": status, "note": note, "checks": checked}
