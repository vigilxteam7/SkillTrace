# 5. User Workflows

Every flow below was executed against the running app while building this documentation. Screenshots
in `docs/screenshots/` are real Playwright captures of these pages.

## 5.1 Roles

| Role | Can do |
|---|---|
| **Student** | Discover, assess, attempt challenges, submit evidence, view profile/roadmap, request mentors, browse/save opportunities, request collaborators, edit settings |
| **Mentor** | View dashboard, accept/decline requests (capacity-limited), see accepted mentees, read a mentee's profile + verified evidence + roadmap, update progress notes |

Role is chosen at registration and enforced server-side by decorators, not by hiding links.

## 5.2 Landing → registration → entry choice

1. `/` — landing page: what the problem is, the four entry paths, an honest "what this is not" line,
   and demo credentials.
2. `/register` — name, email, password (8+ chars, strength hint), role. Passwords hashed with PBKDF2.
3. After registering, a student lands on `/start`, which offers the **combined (recommended)** path
   plus the three single-entry paths. Each is one click. Nothing is locked.

## 5.3 Entry experience A — exploration-first (`/discover`)

1. Six short questions: subjects enjoyed, activities attempted, tools used, problems noticed,
   preferred working style, what they would like to build.
2. `discovery_service` maps the selected categories to the six dimensions and stores
   **interest signals** (`is_evidence = False`, confidence 0.15).
3. Result: suggested categories, a suggested first challenge, and a note that interests do not
   raise competency levels until there is evidence of work.
4. CTA into `/assess` or `/challenges`.

*Verified behaviour:* a discovery-only account shows dimensions as `insufficient_evidence` with
interests listed underneath — never as a level. This is asserted by
`tests/test_evidence_and_profile.py::test_interest_never_creates_a_competency_level`.

## 5.4 Entry experience B — assessment-first (`/assess`)

1. `/assess` lists six categories with the number of questions available and the rules in force.
2. Student picks a category and a self-rating: *exploring* / *comfortable* / *confident*.
3. Start difficulty: exploring → 1 (Foundation); comfortable or confident → 2 (Intermediate). The
   session never opens at Advanced.
4. Per question: type tags, difficulty badge, progress, and a disclosure strip explaining the
   selection rules. Timer-free by design.
5. Answer → immediate feedback (correct/incorrect + explanation) → next question.
6. Session ends at 9 questions, or early after 5+ questions if the last three were wrong.
7. Result: score, difficulty track, per-competency breakdown, and a boxed limitation statement:
   *"This is rule-based adaptive question selection, not a statistically validated CAT. The question
   bank has 59 team-authored items and no calibration."*
8. Signals are written to the profile with difficulty weighting; the roadmap updates.

**Failure/edge paths:** invalid session id → 404; answering someone else's session → 403; session
already completed → redirect to the result; CSRF failure → 400 page.

## 5.5 Entry experience C — evidence-first (`/evidence/new`)

1. Choose dimension, competency, artefact type; upload a file (pdf/png/jpg/txt/md/zip, ≤ 5 MB) and/or
   paste a link.
2. Write a description **and** "what I personally did" (word floors enforced server-side, 15+ words).
3. Submit → `evaluation_service.verify_evidence` applies the verification rubric: specificity of
   contribution, problem context, outcome/result, and artefact presence → status
   `self_declared` → `verified` when the bar is met, with the reason shown.
4. Only verified artefacts count strongly toward a dimension's evidence strength.
5. Uploaded files are stored outside `static/` and downloaded through `/evidence/<id>/file`, which
   checks ownership and returns 403 for anyone else (tested).

## 5.6 Entry experience D — combined, recommended (`/start`)

The guided order, with checkmarks that read live state: discovery → 6-question assessment → one
challenge → one verified artefact → roadmap → mentor request. Progress is derived from the database,
so a returning student resumes where they are.

## 5.7 Challenges (`/challenges`, `/challenges/<slug>`)

1. Filter by dimension and difficulty; each card shows the dimension, difficulty, format and
   estimated effort.
2. Detail page shows the **full rubric before you start**: criteria, weights, and what a strong
   answer contains.
3. Submit written work (+ optional file). Validation: minimum word count, CSRF, no empty rubric hits.
4. Feedback: total score /100, per-criterion award, matched keywords, and a concrete
   **next activity**. Retries are allowed and the best score is shown — practice is expected.

## 5.8 Profile (`/profile`)

- Radar across the six dimensions (SVG, geometry computed in `profile_service`).
- Six dimension cards: level badge, score, evidence strength bar, artefact count, competency rows,
  and the latest signal source.
- Interests shown *separately* from competencies.
- An explicit empty state for dimensions with no evidence: *"Not assessed yet — take the assessment,
  attempt a challenge or upload an artefact."*

## 5.9 Growth roadmap (`/roadmap`)

Each item has a **kind** (close a gap / deepen a strength / gather evidence), a **reason** generated
from live profile state (e.g. *"Your communication evidence is thin: one artefact, below the
demonstrated bar"*), a link to the action that closes it, and a status the student can move
(`todo → in_progress → done`) — the status change re-derives the roadmap.

## 5.10 Mentors (`/mentors` → request → accept → mentee view)

1. `/mentors` shows ranked mentors. Each card states *why it appeared* ("Covers 3 of your 4 growth
   areas, including research methods"), the match score, focus areas and availability.
2. Mentors already contacted (pending or accepted) are excluded from suggestions.
3. Request requires a focus area + message (15+ words); the profile is **not** shared automatically.
4. Mentor dashboard: request queue with accept/decline, capacity enforced (accepting beyond
   `max_mentees` is refused server-side).
5. On accept, both sides see the link; the mentor gets a read-only mentee page with dimensions,
   verified evidence and roadmap, and can record progress notes.
6. Student can withdraw a pending request. Declines are shown neutrally: *"Not accepted this time."*

## 5.11 Opportunities (`/opportunities`)

Cards for internships, projects, competitions, workshops and certifications, all labelled
**demonstration data**. Each shows type, provider, mode, deadline text, and for the student: required
skills, *how many they meet*, and which are missing — with a link to the roadmap item that would
close the gap. Save/unsave is persisted.

## 5.12 Collaborators (`/collaborators`)

Matching looks for **complementary** strengths: a student strong in `technical` with thin
`communication` is paired with someone strong in `communication` and thin `technical`, with a shared
interest as a tie-breaker. The explanation never calls anyone weak; it frames the pair as covering
each other's gaps. Requests need mutual acceptance before contact details are exchanged.

## 5.13 Settings (`/settings`)

Profile details (name, headline, location, education stage, institution, interests, goal), password
change (current password required, 8+ chars, confirmation match), and account information. Email is
immutable in the prototype and this is stated on the page.

## 5.14 Error and edge behaviour

| Situation | Response |
|---|---|
| Unknown URL | branded 404 with links back |
| Wrong role accessing mentor portal | 403 page |
| CSRF token missing/expired | the form is shown again with “Your session expired. Please try that action again.” (a 400 page covers malformed requests) |
| Upload too large | 413 page naming the 5 MB limit |
| Unhandled exception | 500 page; the traceback is logged, never displayed |
| Empty states | every list and dimension has a written empty state, never a blank box |
