# 7. Rule-Based Adaptive Assessment — Design

> **Honesty statement, repeated wherever the results are shown:** this is *rule-based adaptive
> question selection*. It is **not** a statistically validated Computerised Adaptive Test (CAT) and
> it uses **no machine learning**. Real CAT needs items calibrated with item response theory from
> large response datasets (Lord, 1980; Mislevy, Steinberg & Almond, 2003). Our item bank has 59
> team-authored questions. The app says this to the learner on the result screen.

![Adaptive assessment flowchart](../diagrams/adaptive-assessment-flowchart.svg)

*(PNG: `docs/diagrams/adaptive-assessment-flowchart.png`.)*

## 7.1 What "adaptive" means here

Three things change during a session, and all three are visible to the learner:

1. **Difficulty** moves up and down with performance (levels 1 Foundation, 2 Intermediate,
   3 Advanced).
2. **Coverage** is driven: the next question comes from the competency the session has covered least,
   so a session gives a spread of evidence rather than nine questions on one topic.
3. **Length** is not fixed: a session can stop early if the learner is struggling.

## 7.2 The rule set (R1–R7)

| Rule | Statement | Code |
|---|---|---|
| **R1** | Start difficulty: *exploring* → 1, *comfortable* → 2, *confident* → 2. Never start at Advanced, so the first question cannot feel like a punishment. | `SELF_RATING_START` |
| **R2** | Two correct answers **in a row** raise difficulty by one level (max 3). | `ADVANCE_STREAK = 2` |
| **R3** | One wrong answer lowers difficulty by one level (min 1) and resets the streak, so prerequisites are re-tested. | `MAX_DIFFICULTY`, `MIN_DIFFICULTY` |
| **R4** | Within the active difficulty, pick a question from the least-covered competency first. | `select_next_question` |
| **R5** | A question is never repeated within a session (`served_ids`). | session row |
| **R6** | Session ends at 9 questions, or early once ≥ 5 questions have been asked and the last three were all wrong. | `ASSESSMENT_MAX_QUESTIONS`, `ASSESSMENT_MIN_QUESTIONS` |
| **R7** | Every dimension touched produces a signal: strength = difficulty-weighted average award, confidence grows with the number and difficulty of questions. | `_write_signals` |

"Correct" is defined as `awarded ≥ 0.75` (`CORRECT_THRESHOLD`), where a short written answer's award
is `min(1, matched_keywords / required_keywords)`, discounted by 40% if it is under 8 words.

## 7.3 Pseudocode

```text
function START_SESSION(student, category, self_rating):
    difficulty <- SELF_RATING_START[self_rating]        # R1: 1 or 2
    session <- new AssessmentSession(student, category,
                                     difficulty = difficulty,
                                     served_ids = [], streak = 0)
    save(session)
    return NEXT_QUESTION(session)

function NEXT_QUESTION(session):
    if session.answered_count >= MAX_QUESTIONS (9):            # R6
        return FINISH(session)
    if session.answered_count >= MIN_QUESTIONS (5)
       and last_three_answers_were_all_wrong(session):         # R6 (stop before frustration)
        return FINISH(session)

    served   <- session.served_ids                            # R5
    pool     <- questions where category = session.category
                            and difficulty = session.difficulty
                            and id not in served
    if pool is empty:                    # walk down/up one level rather than dead-end
        pool <- questions where category = session.category
                            and difficulty between 1..3
                            and id not in served
    if pool is empty:
        return FINISH(session)

    covered  <- count of responses per competency in this session       # R4
    pool     <- sort pool by (covered[competency] ascending, id)
    question <- pool.first()
    session.served_ids.append(question.id)
    save(session)
    return question

function SUBMIT_ANSWER(session, question, answer):
    awarded, matched, feedback <- SCORE(question, answer)
    is_correct <- awarded >= 0.75

    if is_correct:
        session.streak <- session.streak + 1
        if session.streak >= 2 and session.difficulty < 3:     # R2
            session.difficulty <- session.difficulty + 1
            session.streak <- 0
    else:
        session.streak <- 0                                   # R3
        if session.difficulty > 1:
            session.difficulty <- session.difficulty - 1

    save(response(session, question, awarded, is_correct, matched))
    save(session)
    return NEXT_QUESTION(session)

function FINISH(session):
    per_dimension  <- group responses by question.dimension
    for each dimension:
        weights    <- response.question.difficulty for each response
        strength   <- sum(awarded * weight) / sum(weight)     # R7
        confidence <- sum(weight) / (2 * count)               # more, harder items => more confidence
        profile_service.add_signal(student, dimension, competency,
                                   source = "assessment",
                                   strength = strength, confidence = confidence,
                                   is_evidence = True)
    session.result <- per-competency breakdown + score + difficulty path
    session.status <- "completed"
    return RESULT(session)
```

The real code (`backend/services/assessment_engine.py`, ~250 lines) follows this structure with one
public function per step (`start_session`, `next_question`, `submit_answer`, `finish_session`), which
is why the tests can drive a whole session programmatically.

## 7.4 Question bank

| Category | Questions | | Dimension | Questions | | Difficulty | Questions |
|---|---|---|---|---|---|---|---|
| programming | 12 | | technical | 20 | | 1 Foundation | 21 |
| problem-solving | 9 | | communication | 14 | | 2 Intermediate | 22 |
| communication | 8 | | problem_solving | 9 | | 3 Advanced | 16 |
| creative-design | 8 | | creative | 8 | | | |
| research-analysis | 8 | | research | 8 | | | |
| electronics | 8 | | **execution** | **0** | | | |
| writing | 6 | | | | | | |
| **Total** | **59** | | | **59** | | | **59** |

Question types: 19 multiple choice, 16 scenario, 20 short answer, 4 logical reasoning.

**Why zero questions for `execution`:** "turns a plan into something that actually works" cannot be
measured by a multiple-choice item. Practical execution is evidenced through challenges and verified
artefacts only. This is deliberate, and it is also a limitation we state in
`11-limitations.md` — a learner who never attempts a challenge will always see *insufficient evidence*
for practical execution.

## 7.5 Why these particular rules

- **Streak-of-two promotion, single-answer demotion** is asymmetric on purpose: it is easy to lose
  confidence and hard to earn it, which keeps the ceiling honest without a long grind.
- **Never start at Advanced** — a student who rates themselves "confident" and then misses the first
  two questions would otherwise see three Advanced items before any recovery.
- **Early stop** after three consecutive wrong answers protects the learner and the data: below
  Foundation there is nothing to measure.
- **Coverage-driven selection** is what produces a usable *competency breakdown* rather than a single
  score — nine random questions from one category could all test the same competency.
- **No timer** anywhere. Speed is not a dimension in the profile, so measuring it would be data
  collection without a purpose.

## 7.6 How the result is presented

The result page shows: total score, the difficulty track (1→2→3 and where the session spent its
time), per-competency rows with counts and awards, the dimensions touched, and a boxed disclosure of
the method's limits. It never shows a percentage as a "skill level" — levels live on the profile,
where the evidence-strength rules apply.

## 7.7 Tests that pin this behaviour

`tests/test_adaptive_engine.py` (7 tests): start difficulty honours the self-rating; two correct
answers raise difficulty; a wrong answer lowers it; questions never repeat; short answers use the
keyword rubric; a completed session writes signals bounded to `0 ≤ strength, confidence ≤ 1`; the
session stops before frustration.
