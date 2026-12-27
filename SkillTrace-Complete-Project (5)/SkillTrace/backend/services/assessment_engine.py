"""Rule-based adaptive assessment engine.

IMPORTANT / HONEST DESIGN NOTE
------------------------------
This is a *rule-based adaptive* question selector. It is deliberately NOT a
statistically validated Computerized Adaptive Test (CAT) and it does not use
machine learning. Difficulty moves with simple, published rules, and short-answer
questions are scored with transparent keyword matching. The result screen states
these limitations to the learner.

Rules used (see docs/project-documentation/adaptive-assessment.md):

  R1  A session starts at Foundation (1) for "just exploring", Intermediate (2)
      for "comfortable", and Intermediate (2) for "confident" as well - the
      engine never opens at Advanced to keep the first impression fair.
  R2  Two correct answers in a row move the difficulty up one level (max 3).
  R3  A wrong answer moves the difficulty down one level (min 1) and resets the
      streak, so the learner is re-tested on prerequisites instead of being
      pushed further into material they have not met.
  R4  Within a difficulty, questions from the least-covered competency are
      chosen first so one session touches several competencies.
  R5  A question is never repeated inside the same session.
  R6  A session ends after ASSESSMENT_MAX_QUESTIONS (9), or early once at least
      ASSESSMENT_MIN_QUESTIONS (5) have been asked and the last three answers
      were all incorrect at Foundation level (stop before frustration).
  R7  Every dimension touched produces a skill signal whose strength is the
      difficulty-weighted average score and whose confidence grows with the
      number of questions answered.
"""
from __future__ import annotations

import random
from collections import Counter, defaultdict

from backend.extensions import db
from backend.models import (
    AssessmentResponse,
    AssessmentSession,
    Question,
    utcnow,
)
from backend.models.assessment import QTYPE_SHORT
from backend.services import profile_service
from backend.services.competency_map import DIFFICULTY_LABELS, dimension_label
from config import BaseConfig

CORRECT_THRESHOLD = 0.75      # awarded score needed to count as "correct"
ADVANCE_STREAK = 2            # consecutive correct answers before moving up
MAX_DIFFICULTY = 3
MIN_DIFFICULTY = 1

SELF_RATING_START = {
    "exploring": 1,
    "comfortable": 2,
    "confident": 2,
}


# ---------------------------------------------------------------------------
# Scoring a single answer
# ---------------------------------------------------------------------------
def score_response(question: Question, answer_index=None, answer_text: str | None = None):
    """Return (awarded 0..1, matched_keywords, feedback)."""
    if question.qtype == QTYPE_SHORT:
        text = (answer_text or "").strip()
        words = [w for w in text.split() if w]
        keywords = [k.lower() for k in (question.expected_keywords or [])]
        matched = [k for k in keywords if k in text.lower()]
        needed = max(1, question.min_keywords or 2)
        ratio = min(1.0, len(matched) / needed) if keywords else (1.0 if words else 0.0)

        # Very short answers cannot show reasoning, so they are discounted.
        if len(words) < 8:
            ratio *= 0.6

        awarded = round(min(1.0, ratio), 2)
        if awarded >= CORRECT_THRESHOLD:
            feedback = (
                f"Your explanation covered {len(matched)} of the {needed} expected ideas"
                + (f" ({', '.join(matched[:4])})." if matched else ".")
            )
        elif words:
            missing = [k for k in keywords if k not in matched][:3]
            feedback = (
                "Your answer was read by a keyword-based rubric, not by a human. "
                f"Add more of these ideas next time: {', '.join(missing) if missing else 'clearer reasoning'}."
            )
        else:
            feedback = "No written answer was recorded."

        if question.explanation:
            feedback += " " + question.explanation
        return awarded, matched, feedback

    # Multiple choice / logic / scenario questions are objectively scored.
    correct = question.correct_index
    if answer_index is None:
        return 0.0, [], "No option was selected."
    if int(answer_index) == int(correct):
        feedback = "Correct."
        if question.explanation:
            feedback += " " + question.explanation
        return 1.0, [], feedback

    msg = "Not quite."
    if question.explanation:
        msg += " " + question.explanation
    return 0.0, [], msg


# ---------------------------------------------------------------------------
# Session lifecycle
# ---------------------------------------------------------------------------
def start_session(user, category: str, self_rating: str = "comfortable") -> AssessmentSession:
    """Create a session, pick the first question and persist it."""
    start = SELF_RATING_START.get(self_rating, 2)

    # Prior verified strength in the category's dimension allows a slightly
    # higher start, but never at Advanced. (Rule R1)
    from backend.services.competency_map import category_dimension

    dim = category_dimension(category)
    summary = profile_service.dimension_summaries(user)
    if summary.get(dim, {}).get("level") == "demonstrated":
        start = min(2, start + 1)

    session = AssessmentSession(
        user_id=user.id,
        category=category,
        difficulty=start,
        start_difficulty=start,
        served_ids=[],
    )
    db.session.add(session)
    db.session.flush()
    _advance_pointer(session)
    db.session.commit()
    return session


def _consecutive_correct(session: AssessmentSession) -> int:
    streak = 0
    for response in reversed(session.responses):
        if response.is_correct:
            streak += 1
        else:
            break
    return streak


def _select_question(session: AssessmentSession) -> Question | None:
    """Apply rules R2-R5 to choose the next question."""
    served = set(session.served_list)
    base = Question.query.filter_by(category=session.category).all()
    if not base:
        return None

    # R3: search at the current difficulty first, then one level down (retest
    # prerequisites), then one level up.
    preferred = [session.difficulty, session.difficulty - 1, session.difficulty + 1,
                 MIN_DIFFICULTY, 2, MAX_DIFFICULTY]
    pool: list[Question] = []
    for diff in preferred:
        if diff < MIN_DIFFICULTY or diff > MAX_DIFFICULTY:
            continue
        pool = [q for q in base if q.difficulty == diff and q.id not in served]
        if pool:
            break
    if not pool:
        return None

    # R4: balance coverage across competencies.
    counts = Counter(r.competency for r in session.responses)
    lowest = min(counts.get(q.competency, 0) for q in pool)
    candidates = [q for q in pool if counts.get(q.competency, 0) == lowest]
    candidates.sort(key=lambda q: q.id)

    # Deterministic per-session randomness keeps sessions varied but testable.
    rng = random.Random(f"{session.id}-{session.question_count}-{len(served)}")
    return rng.choice(candidates)


def _advance_pointer(session: AssessmentSession) -> None:
    nxt = _select_question(session)
    session.current_question_id = nxt.id if nxt else None


def submit_answer(session: AssessmentSession, question: Question,
                  answer_index=None, answer_text: str | None = None) -> AssessmentResponse:
    """Score the answer, record it and adapt the difficulty (rules R2-R3)."""
    awarded, matched, feedback = score_response(question, answer_index, answer_text)
    is_correct = awarded >= CORRECT_THRESHOLD

    response = AssessmentResponse(
        session_id=session.id,
        question_id=question.id,
        dimension=question.dimension,
        competency=question.competency,
        difficulty=question.difficulty,
        answer_index=answer_index if answer_index is not None else None,
        answer_text=(answer_text or "").strip() or None,
        awarded=awarded,
        is_correct=is_correct,
        matched_keywords=matched,
        feedback=feedback,
    )
    db.session.add(response)

    session.question_count = (session.question_count or 0) + 1
    if is_correct:
        session.correct_count = (session.correct_count or 0) + 1
    session.served_ids = session.served_list + [question.id]
    db.session.flush()

    # --- Adaptation ------------------------------------------------------
    previous = session.difficulty
    streak = _consecutive_correct(session)
    if is_correct:
        if streak >= ADVANCE_STREAK and session.difficulty < MAX_DIFFICULTY:
            session.difficulty += 1
    else:
        if session.difficulty > MIN_DIFFICULTY:
            session.difficulty -= 1

    if session.difficulty > previous:
        response.feedback += f" Difficulty raised to {DIFFICULTY_LABELS[session.difficulty]} — two correct answers in a row."
    elif session.difficulty < previous:
        response.feedback += f" Difficulty eased to {DIFFICULTY_LABELS[session.difficulty]} so a prerequisite can be checked."

    db.session.commit()
    return response


def should_finish(session: AssessmentSession) -> bool:
    """Rules R6: question cap plus an early-stop frustration guard."""
    if session.question_count >= BaseConfig.ASSESSMENT_MAX_QUESTIONS:
        return True
    if session.question_count >= BaseConfig.ASSESSMENT_MIN_QUESTIONS:
        recent = session.responses[-3:]
        if len(recent) == 3 and all(not r.is_correct for r in recent):
            return True
    if _select_question(session) is None:
        return True
    return False


def next_question(session: AssessmentSession) -> Question | None:
    _advance_pointer(session)
    db.session.commit()
    return db.session.get(Question, session.current_question_id) if session.current_question_id else None


# ---------------------------------------------------------------------------
# Results
# ---------------------------------------------------------------------------
def _band(avg: float) -> tuple[str, str]:
    if avg >= 0.8:
        return "strong", "Strong"
    if avg >= 0.5:
        return "developing", "Developing"
    return "needs_practice", "Needs practice"


def complete_session(session: AssessmentSession) -> dict:
    """Build the competency breakdown, store it and create skill signals."""
    per_competency: dict[str, dict] = {}
    per_dimension: dict[str, list[AssessmentResponse]] = defaultdict(list)

    for response in session.responses:
        per_dimension[response.dimension].append(response)
        entry = per_competency.setdefault(
            response.competency,
            {
                "competency": response.competency,
                "dimension": response.dimension,
                "asked": 0,
                "correct": 0,
                "awarded_total": 0.0,
                "max_difficulty": 1,
            },
        )
        entry["asked"] += 1
        entry["correct"] += int(response.is_correct)
        entry["awarded_total"] += response.awarded
        entry["max_difficulty"] = max(entry["max_difficulty"], response.difficulty)

    competencies = []
    for entry in per_competency.values():
        avg = entry["awarded_total"] / max(1, entry["asked"])
        band_code, band_label = _band(avg)
        competencies.append(
            {
                "competency": entry["competency"],
                "dimension": entry["dimension"],
                "dimension_label": dimension_label(entry["dimension"]),
                "asked": entry["asked"],
                "correct": entry["correct"],
                "score": round(avg * 100),
                "band": band_code,
                "band_label": band_label,
                "max_difficulty": entry["max_difficulty"],
                "max_difficulty_label": DIFFICULTY_LABELS[entry["max_difficulty"]],
            }
        )
    competencies.sort(key=lambda c: c["score"], reverse=True)

    dimensions = []
    for dim, responses in per_dimension.items():
        weighted = sum(r.awarded * (0.7 + 0.15 * r.difficulty) for r in responses)
        weight = sum(0.7 + 0.15 * r.difficulty for r in responses)
        score = weighted / weight if weight else 0.0
        dimensions.append(
            {
                "dimension": dim,
                "label": dimension_label(dim),
                "score": round(score * 100),
                "questions": len(responses),
                "highest_difficulty": max(r.difficulty for r in responses),
            }
        )
    dimensions.sort(key=lambda d: d["score"], reverse=True)

    strengths = [c["competency"] for c in competencies if c["score"] >= 75]
    practice = [c["competency"] for c in competencies if c["score"] < 60]

    bank_size = Question.query.filter_by(category=session.category).count()
    limitations = [
        f"This session sampled {session.question_count} questions from a {bank_size}-question bank, "
        "so it is an indicative snapshot, not a full measurement of your ability.",
        "The engine is rule-based adaptive selection, not a psychometrically validated CAT and not machine learning.",
        "Written answers are scored by a transparent keyword rubric; they do not judge structure or originality.",
        "Only the competencies listed above were tested — other abilities may exist outside this assessment.",
        "Results are revisable: any new challenge or verified evidence updates your profile.",
    ]

    result = {
        "category": session.category,
        "question_count": session.question_count,
        "correct_count": session.correct_count,
        "accuracy": round(session.correct_count / max(1, session.question_count) * 100),
        "start_difficulty": session.start_difficulty,
        "final_difficulty": session.difficulty,
        "final_difficulty_label": DIFFICULTY_LABELS.get(session.difficulty, "Intermediate"),
        "competencies": competencies,
        "dimensions": dimensions,
        "strengths": strengths,
        "practice": practice,
        "limitations": limitations,
        "completed_at": utcnow().isoformat(),
        "method": (
            "Rule-based adaptive selection: two correct answers raise difficulty, "
            "a wrong answer lowers it, and questions rotate across competencies."
        ),
    }

    session.result = result
    session.status = "completed"
    session.completed_at = utcnow()
    session.current_question_id = None
    db.session.commit()

    # --- Turn the run into evidence-backed skill signals ----------------
    for dim, responses in per_dimension.items():
        by_competency: dict[str, list[AssessmentResponse]] = defaultdict(list)
        for r in responses:
            by_competency[r.competency].append(r)
        for competency, items in by_competency.items():
            strength = sum(i.awarded for i in items) / len(items)
            confidence = min(0.9, 0.35 + 0.2 * len(items))
            profile_service.add_signal(
                user_id=session.user_id,
                dimension=dim,
                competency=competency,
                source="assessment",
                source_id=session.id,
                strength=round(strength, 2),
                confidence=round(confidence, 2),
                note=f"Adaptive assessment · {len(items)} question(s) · highest {DIFFICULTY_LABELS[max(i.difficulty for i in items)]}",
            )
    db.session.commit()
    return result
