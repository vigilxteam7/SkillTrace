# 8. Mentor Matching, Collaboration and Opportunity Fit

All three matchers are ordinary Python functions over the profile. Every one of them returns
**reasons**, because a ranking a student cannot understand is a ranking they cannot trust.

![Mentor matching flowchart](../diagrams/mentor-matching-flowchart.svg)

*(PNG: `docs/diagrams/mentor-matching-flowchart.png`.)*

## 8.1 Growth areas: the input to mentor matching

`profile_service.profile_gaps(profile)` returns the dimensions where a student needs *help*, not the
dimensions where they are merely imperfect:

- `not_assessed` / `insufficient_evidence` → a gap, weight 1.0 (needs a starting point).
- `developing` with a score **below 70** → a gap, weight 0.8.
- `developing` with a score **≥ 70** → **not** a gap. The fix here is *more evidence*, not a mentor.
  Recommending a mentor for a 74/100 dimension fills a student's inbox with people who cannot help.
- `demonstrated` → not a gap.

Gap weight therefore encodes urgency, and it is the coefficient in the mentor score.

## 8.2 Mentor scoring

```text
possible = Σ (100 × gap.weight)  over every growth area
earned   = 0

for each growth area:
    if mentor covers that dimension (expertise or can_guide):
        earned += 100 × gap.weight
        if mentor names the specific competency inside that dimension:
            earned += 45 × gap.weight          # specific coaching is worth more
    if mentor shares a declared interest with the student:
        earned += 12 × min(2, shared_interest_count)

score = min(97, round(earned / possible × 100))     # capped: a match is never "100% certain"
```

Then: mentors with a **pending or accepted** request are excluded entirely (we never re-suggest
someone the student has already contacted), results are sorted by *growth areas covered → score →
years of experience*, and the list is capped at 6 so the page stays a shortlist rather than a
directory.

## 8.3 What the student sees, and why

Each mentor card states:

- **Match score** (0–97) with the cap explained in the page note.
- **"Covers 3 of your 4 growth areas"** — the denominator comes from the student's profile, so the
  claim is checkable on their own profile page.
- **A reason list**, one per covered gap, e.g. *"Research methods is one of your growth areas and
  Meera coaches research methods"* or *"Your communication evidence is still thin (43/100) and this
  mentor has coached 12 students on technical writing."*
- **Focus areas** and **availability** so the request can be specific.
- A neutral tone: the student is never told they are bad at something; they are told where evidence
  is thin.

If the student has no evidence at all, `basis = "no_evidence"` and the card says so explicitly
instead of inventing precision.

## 8.4 The consent protocol

| Step | Actor | Server-side rule |
|---|---|---|
| 1 | Student sends request | focus area required, message ≥ 15 words, one open request per mentor, cannot request yourself |
| 2 | Mentor sees it in the request queue | queue shows focus area, message, match score, and the student's *shared* summary only |
| 3 | Mentor accepts | refuses if accepted mentees ≥ `max_mentees`; sets `status = accepted`, records `responded_at` |
| 4 | Mentor declines | `status = declined`; the student sees *"Not accepted this time"*, no reason is demanded |
| 5 | After accept | student appears in the mentor's mentee list with a read-only profile, verified evidence and roadmap; both sides get activity rows |
| 6 | Student may withdraw a pending request | allowed only while `status = pending` |

**No request → no access.** The mentor cannot see any of the student's evidence before accepting,
and the student's profile is not attached to the request automatically. This is enforced in the
route (object-level check), not just in the template.

## 8.5 Opportunity fit

Each opportunity lists required skills. Fit is computed as:

```text
matched     = required skills where the student is "developing" (score ≥ 55) or "demonstrated"
developing  = required skills where the student has some evidence but below the bar
score       = round(100 × (matched + 0.5 × developing) / required_count)
missing     = required − matched − developing
```

The card prints *"You meet 3 of 5 required skills"* and lists the missing ones **with a link to the
roadmap item that closes each gap**, so the opportunity page feeds the roadmap instead of producing
frustration. All 12 opportunities are labelled demonstration data; there is no placement guarantee
anywhere in the UI.

## 8.6 Complementary collaborator matching

The problem statement is about hidden *potential*, so collaborator matching must never label anyone
"weak". Two students are complementary when:

```text
for each dimension:
    if a is demonstrated/developing(≥60) and b is thin  → a brings this
    if b is demonstrated/developing(≥60) and a is thin  → b brings this

complement = number of dimensions where the two cover for each other
score      = min(95, 40 + 12 × complement + 8 × shared_interests)   # only shown if complement ≥ 1
```

So the explanation reads *"You bring technical and research; they bring communication and creative
thinking — you would cover each other's thin areas"*. Both students must accept before any contact
happens, and nothing about either profile is public.

## 8.7 Matching tests

`tests/test_matching.py` (4 tests): mentor matching returns a non-empty reason list and a bounded
score; a contacted mentor is never re-suggested; opportunity matching reports the missing skills;
collaborator matching only proposes genuinely complementary pairs (and refuses a duplicate of
yourself).
