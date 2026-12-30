# 3. Proposed System — SkillTrace

**Tagline:** *Discover. Develop. Connect.*

SkillTrace is a working Flask + SQLite web application that turns scattered practical work into a
single, evidence-backed, self-owned skill profile — and then uses that profile to route the student
to a mentor and to opportunities.

## 3.1 The one-sentence design idea

> Every claim in the profile must be **traceable to something the student actually did**, and every
> claim must be able to say *how sure we are* — or say that we are not sure yet.

Everything else (four entry points, adaptive assessment, rubrics, roadmap, matching) is machinery in
service of that sentence.

## 3.2 The four entry experiences, one profile

The problem statement's students arrive in different states. A student who has built projects does
not want a test first; a student who has done nothing yet does not want an empty portfolio page.

| Entry | Who it is for | What happens | Writes to the same profile |
|---|---|---|---|
| **Exploration-first** (`/discover`) | "I don't know what I'm good at" | Short discovery questionnaire about what they enjoy and have tried → suggested categories, stored as **interests** (never as competency levels) | interest signals (`is_evidence = false`) |
| **Assessment-first** (`/assess`) | "Test me" | Rule-based adaptive session, 3 difficulty levels, no repeats, competency breakdown, honest limitations note | assessment signals (difficulty-weighted) |
| **Evidence-first** (`/evidence/new`) | "I already built things" | Upload an artefact, describe your own contribution, then verification rubric | evidence signals (verified artefacts weigh most) |
| **Combined — recommended** (`/start`) | Everyone; the default | Guided order: quick discovery → short assessment → one challenge → upload one artefact → roadmap | all three sources |

Entry choice is **switchable at any time** from the dashboard, and the sidebar always exposes all
three single-entry routes. `profile_service` merges signals from all sources into the same six
dimensions, so nothing is a separate silo.

## 3.3 The six dimensions of the profile

`technical` · `problem_solving` · `communication` · `creative` · `research` · `execution`

Each dimension resolves to one of four levels, computed from its signals — never set by hand:

| Level | Meaning | When it is shown |
|---|---|---|
| `not_assessed` | Nothing recorded yet | No signals at all |
| `insufficient_evidence` | Something was recorded, but not enough to say anything | Total confidence < 0.7 |
| `developing` | Some evidence of partial competence | Enough confidence, score below the demonstrated bar |
| `demonstrated` | Repeated, strong, verified evidence | Score ≥ 0.65 **and** total confidence ≥ 1.2 |

Plus, per dimension: a 0–100 **score**, an **evidence strength** (0–1, averaged over the strongest
signals), the number of artefacts behind it, and the competency rows underneath. There is no
"weak" or "fail" label anywhere in the product.

## 3.4 The three engines

1. **Rule-based adaptive assessment** (`assessment_engine.py`) — start level from a self-rating,
   two correct in a row raises difficulty, one wrong answer lowers it, questions are never repeated,
   the next question targets the least-covered competency at the current level, and the session stops
   at 9 questions or early if the last three answers were all wrong. Pseudocode and the full rule
   table are in `07-adaptive-assessment-design.md`.
2. **Transparent rubric evaluation** (`evaluation_service.py`) — challenges define weighted criteria
   with keyword sets and word-count floors; the student sees the rubric before submitting and gets
   per-criterion feedback plus a next activity. Evidence verification uses the same idea with a
   higher bar.
3. **Explainable matching** (`matching_service.py`) — mentors are ranked by the growth areas they
   cover, with a reason list per mentor; opportunities show "you meet X of Y required skills, and
   here are the missing ones"; collaborators are matched on *complementary* strengths.

## 3.5 The loop that makes it a system, not a form

```
Discover / Assess / Submit evidence
        ↓  (signals)
Profile  →  growth gaps  →  roadmap item with a WHY
                               ↓                 ↘
                        radical next action    mentor matching  →  request → accept → mentee view
                               ↓                 ↗
                        challenge / evidence  →  stronger signal  →  profile updates
```

After accepting a request, the mentor gets a read-only view of exactly the dimensions, verified
evidence and roadmap the student has, and can track progress. The student's progress on a roadmap
item changes the next recommendation — the roadmap re-derives from live profile state, it is not a
static checklist.

## 3.6 What makes this not "just a CRUD app"

- The **adaptive session** has state: it is a small state machine over questions, difficulty and
  coverage, persisted server-side (`served_ids`, `difficulty`, response rows).
- The **profile is derived, not stored**: no controller writes a level. Levels are computed from
  signals every time, so a wrong label cannot become permanent.
- **Evidence strength and confidence** are separate quantities; a single brilliant artefact cannot
  buy a "demonstrated" level without repeated evidence, and an interest can never raise a level.
- The **mentor workflow** is a real two-party consent protocol with capacity limits and audit
  activity, not a mailto link.
- **Honesty is enforced in code**: the assessment result screen, the profile, the mentor cards and
  the opportunities page all print the limits of what they know.

## 3.7 Honest disclosure — what this prototype is not

| Claim | Our position |
|---|---|
| "Statistically validated adaptive test" | **Not claimed.** Rules only. Item bank is 59 team-authored questions; no calibration. |
| "AI evaluates your work" | **Not claimed.** Keyword rubric + length checks, deterministic and unit-tested. |
| "Real mentors" | **Not claimed.** Four demo mentor accounts, clearly labelled. |
| "Live internships" | **Not claimed.** 12 demonstration opportunities, labelled; no guaranteed placement. |
| "Production-ready multi-tenant SaaS" | **Not claimed.** Single-institution prototype; see `11-limitations.md`. |

These disclosures appear in the app itself (`/assess` result, `/mentors`, `/opportunities`), in the
README, and in the presentation deck.

## 3.8 Deliverable map

| Deliverable | Location |
|---|---|
| Working prototype | this repository, `python3 run.py` |
| Automated tests (110, all passing) | `tests/` |
| Documentation (12 documents) | `docs/project-documentation/` |
| Diagrams (SVG + PNG) | `docs/diagrams/` |
| Screenshots (18, real Playwright captures) | `docs/screenshots/` |
| Presentation (PPTX + PDF) | `presentation/SkillTrace-Pitch.pptx`, `.pdf` |
| Beginner handover | `START-HERE.md` |
| Submission checklist | `FINAL-SUBMISSION-CHECKLIST.md` |
