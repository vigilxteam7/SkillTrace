# AI Usage Declaration

The hackathon rules allow AI tools **provided the output is reviewed, tested and declared**. This
file is that declaration. Two things are kept strictly separate:

- **AI-assisted development** — tools used by the team *while writing the project*. Declared below,
  with the verification the team still has to confirm.
- **AI inside the application** — runtime AI features shipped to users. **There are none.**

## 1. Tools used while developing the project

Fill in this table with what your team actually used. Delete rows for tools you did not use; add rows
for tools that are missing. Do not invent tools or versions.

| Tool | Model / version | What it was used for | Reviewed by |
|---|---|---|---|
| [tool name] | [version / plan] | [e.g. drafting boilerplate Flask routes, CSS layout suggestions, writing the first draft of the pytest suite, generating SVG diagrams] | [Member name] |
| [tool name] | [version] | [purpose] | [Member name] |
| [tool name] | [version] | [purpose] | [Member name] |

**Total AI involvement (describe honestly in one or two sentences):**
[e.g. "Roughly half of the initial code skeleton was drafted with an AI assistant and then edited by
hand. The assessment rules, the rubric thresholds and the final copy were written by the team."]

## 2. AI *inside* the application: none

| Claim | Reality |
|---|---|
| An AI model evaluates student work | ❌ Not implemented. Written answers are scored by a keyword rubric with word-count floors (`backend/services/evaluation_service.py`), deterministic and unit-tested. |
| An AI model adapts the assessment difficulty | ❌ Not implemented. Difficulty follows seven published rules (R1–R7) in `backend/services/assessment_engine.py`, documented in `docs/project-documentation/07-adaptive-assessment-design.md`. |
| The app calls an external AI service | ❌ No. There is no API key, no SDK and no outbound HTTP call anywhere in `backend/`. `grep -rn "requests\.\|openai\|anthropic" backend/` returns nothing. |
| An AI mentor or chatbot talks to students | ❌ Not implemented. Mentors are seeded demonstration accounts. |

Any claim of "AI-powered" assessment or evaluation would be false, and neither the app nor the
documentation makes one.

## 3. How AI-assisted output was verified (answer each honestly)

This is a checklist for the team, not a claim. **Only tick a box after the team has actually done
it.** If some of it has not happened yet, say so here before submitting — an honest gap costs less
than an untrue claim.

- [ ] Every member has read the code in the area they are responsible for, and can explain what it does.
- [ ] The parts nobody has read have been rewritten or are listed below as unreviewed.
- [ ] The full test suite was run after the final edits and passed: `py -m pytest -q` → **87 passed**
      (see `docs/project-documentation/10-testing-report.md`).
- [ ] Every route was opened in a browser at least once; the flows in `05-user-workflows.md` were walked.
- [ ] Security-sensitive code (password hashing, CSRF, role decorators, upload validation, evidence
      ownership) was reviewed by hand and is covered by tests.
- [ ] The assessment rules and rubric thresholds were checked by a human against the documentation.

**Known unreviewed or lightly reviewed areas (fill in honestly, or write "none"):**
[e.g. "the CSS design system was reviewed for layout only, not for accessibility", "…"]

## 4. Evidence a reviewer can check without trusting us

| Claim | How to verify it |
|---|---|
| No secrets in the repository | there is no `.env` in the archive; `SECRET_KEY` is read from the environment only (`config.py`), and `.env.example` carries the placeholder `replace-me-with-a-long-random-string` |
| No runtime AI call | `grep -rn "requests\.\|openai\|anthropic" backend/` → nothing |
| Tests really pass | `python3 -m pytest -q` → 87 passed |
| Demo data is labelled | every seeded account has `users.is_demo = True`, every seeded opportunity `is_demonstration = True`, and the UI shows a demonstration banner |
| Screenshots are real | each file in `docs/screenshots/` is a capture of the running app (routes listed in `05-user-workflows.md`) |
| No invented partners or placements | `database/sample-data/demo-users.json` and `opportunities.json` contain team-written demonstration records only |

## 5. Data used

- All demo students, mentors, challenges, questions and opportunities are **written by the team** and
  labelled as demonstration data.
- No real person's name, employer, faculty record or internship was invented to look authentic.
- No scraped or personal data is included in the repository.

## 6. Declaration

We declare that the AI tools listed in §1 are the ones we used, that the application contains **no AI
functionality at runtime**, that the verification steps listed in §3 are answered honestly (including
anything left unticked), and that all data shipped in this repository is either team-authored or
clearly labelled demonstration data.

Signed: [Member 1], [Member 2], [Member 3], [Member 4], [Member 5] — [date]
