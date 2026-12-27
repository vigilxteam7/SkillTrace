# 11. Limitations

We would rather list these ourselves than have a judge find them.

## 11.1 The assessment is not psychometrically valid

- 59 questions, written by the team, **not calibrated**. No item difficulty or discrimination
  parameters, no standard error of measurement, no reliability coefficient.
- Levels and streaks are **rules**, not a model. Two students with the same score can have different
  underlying ability; the profile does not claim otherwise.
- The bank is unbalanced across dimensions: **`execution` has no questions at all** (it is measured
  only by challenges and evidence), and `technical` has 20 items against 8 for `creative` and
  `research`, so the technical estimate is the most stable one.
- **No equating between sessions.** Two sessions on the same category are not guaranteed to be
  comparable, because the paths differ.
- Consequence stated in the UI: the assessment is a *starting signal*, not a certificate.

## 11.2 Rubric scoring is keyword-and-structure based

- `evaluation_service` matches keywords, checks word floors and structure. It can be gamed by a
  student who writes a long answer containing all the keywords without understanding them.
- It cannot judge argument quality, originality, code correctness, or whether an uploaded artefact
  belongs to the student.
- Mitigations: rubrics are visible before submission; evidence verification requires a personal
  contribution statement; a human mentor can review verified artefacts after accepting a request.
  None of these makes automated scoring *correct* — only *transparent*.

## 11.3 Evidence verification is self-declared plus a checklist

A verification rubric can confirm that a submission *describes* a real artefact with a specific
contribution. It cannot confirm that the artefact exists, that it works, or that the student made it.
Plagiarism detection and reviewer sign-off are not implemented.

## 11.4 Not a multi-tenant institution system

- No SSO / institutional identity, no email verification, no password reset by email (no mail
  transport is configured), no admin console, no cohort analytics for a department.
- One deployment assumes one institution's students and mentors.
- `db.create_all()` is used instead of migrations (Flask-Migrate/Alembic is the documented next step).

## 11.5 Data and privacy limits

- Evidence files are private-by-ownership in the app, but a self-hosted deployment must also protect
  the disk (the guide says so). There is no encryption at rest, no retention policy, no GDPR/DPDP
  workflow, no audit export.
- Deleting an account is not exposed as a self-service action; cascade rules exist but an admin tool
  does not.
- The app stores only what it needs (name, email, hash, profile text, artefacts) — no phone number,
  no date of birth, no uploaded ID documents.

## 11.6 Hosting and data persistence

- **The free deployment we ship is not durable.** `render.yaml` targets a Render free web service,
  which has an ephemeral filesystem, no persistent disk and no shell access. The SQLite database and
  every uploaded evidence file are deleted on each deploy, restart and spin-down (Render also spins a
  free service down after 15 minutes of idle traffic). The app re-seeds itself on the next boot, so a
  judge can always log in — but any account a visitor creates is temporary.
- **Free Render PostgreSQL expires** 30 days after creation (14-day grace, then deletion), so it is
  not a durable choice either. An external PostgreSQL provider removes that expiry but not the loss
  of uploaded files.
- **Persistent deployments cost money or need a different host**: a paid Render instance plus a disk,
  a Railway volume, or PythonAnywhere's free account (persistent filesystem). All three are documented
  in `docs/deployment-guide.md`.
- If metadata survives but the files do not (external database + ephemeral uploads), evidence rows
  remain while their downloads return 404. We chose to document that instead of hiding it.

## 11.7 Scale and performance

- SQLite in development; the profile is recomputed per page load from signals. That is fine at
  hundreds of signals per user and would need caching (or materialised dimension scores) at
  thousands.
- Matching is O(students × mentors) in Python. Fine for a department, wrong for a national platform.
- No background jobs, so verification and matching run inside the request.

## 11.8 Product gaps

- **No notifications.** A mentor does not receive an email when a request arrives; they see it on
  their dashboard. Both sides must log in.
- **Opportunities are demonstration data.** 12 records, no live provider feeds, no application
  submission, no deadline reminders, no guaranteed placement.
- **Mentors are demonstration accounts**, four of them, with hand-written expertise. Real mentor
  supply, verification of mentors' credentials, and safeguarding are unsolved.
- **Collaborator matching requires both users to be active**; a request to someone who never logs in
  simply expires with no nudge.
- **Accessibility**: semantic HTML, visible focus states, labelled inputs and 4.5:1 contrast on the
  core palette, but no formal WCAG 2.1 AA audit, and the radar chart has a text table fallback rather
  than full screen-reader data navigation.
- **No i18n.** English only.

## 11.9 Hackathon-specific constraints

- The whole prototype was built inside the hackathon window; code favours readability over
  abstraction.
- Screenshots and demo accounts are of a seeded local database; a fresh `python -m backend.seed
  --reset` reproduces them.
- Deployment URLs and the GitHub repository URL are placeholders until the team publishes the repo —
  see `README.md` section 25 and `FINAL-SUBMISSION-CHECKLIST.md`.
