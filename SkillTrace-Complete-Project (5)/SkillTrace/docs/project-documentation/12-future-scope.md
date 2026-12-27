# 12. Future Scope

Ordered by (impact ÷ effort), and deliberately kept to things this architecture can actually absorb.

## 12.1 Next 1–3 months (after the hackathon, still small team)

1. **Calibrate the item bank.** With even 200–300 real responses, Rasch/2PL parameters become
   estimable and rule-based adaptation can be replaced by a real CAT engine behind the same
   `assessment_engine` interface. The interface is already isolated for exactly this reason.
2. **Human review queue for evidence.** A faculty or senior-student reviewer confirms a verified
   submission; `evidence.verification_status` gains `reviewed` and the reviewer id is stored.
3. **Email notifications.** Request received / accepted / declined, deadline reminders. Requires a
   transactional mail provider and a token-based password reset — the two features most obviously
   missing today.
4. **Portfolio export.** One-click PDF of the profile, verified evidence and roadmap — the artefact a
   student actually takes to an interview.
5. **Migrations.** Flask-Migrate/Alembic before any schema change ships.

## 12.2 3–12 months (institution pilot)

6. **Cohort dashboard for faculty.** Which dimensions are thin across a class, which challenges are
   attempted/dead, which students have no evidence at all. This is the department's view of the same
   data, and it is the most likely reason a college would adopt the tool.
7. **Employer accounts with real postings.** Verified providers post internships/projects; the fit
   calculation becomes two-sided. Requires vetting, moderation and legal terms — not a weekend job.
8. **Assessment-quality telemetry.** Distractor analysis, per-item pass rates, flagging items that are
   too easy/hard or ambiguous; this is the groundwork for calibration.
9. **Challenge authoring UI.** Today challenges are JSON. A teacher-facing editor (rubric criteria,
   keywords, weights) turns the 16-item bank into a living library.
10. **Accessibility audit to WCAG 2.1 AA** with screen-reader testing, keyboard-only traversal and a
    printable profile.

## 12.3 Longer term (needs partners)

11. **Interoperability.** Open Badges 3.0 / Verifiable Credentials export so a verified competency
    travels with the student outside the app; LTI integration so a college LMS can launch challenges.
12. **Regional languages.** Hindi and Tamil first; the copy is already template-based, but assessment
    items need translation plus difficulty re-checking.
13. **Mobile app (or PWA).** Most Indian students are phone-first; uploads from a camera roll and
    offline challenge drafts matter more than any desktop feature.
14. **Skill-gap forecasting.** With enough anonymised signal data, map dimension trends against
    opportunity requirements — but only with an explicit consent and privacy design, and never as a
    claim without validation.

## 12.4 Deliberately *not* on the roadmap

- **A public leaderboard of students.** It would recreate the ranking culture the problem statement
  criticises, and it turns "developing" into a visible loss.
- **Selling student data to recruiters.** The student owns the profile and shares it by consent
  (mentor request, opportunity application). Anything else breaks the product's premise.
- **An AI chatbot that "assesses" free text** without calibration or review. If an LLM is added later
  it must be as a *suggestion* to a human reviewer, logged, with the rubric still the source of
  truth — and the app would say so on screen.

## 12.5 What would make us say the idea works

- A measurable share of students move at least one dimension from
  `insufficient_evidence`/`developing` to `demonstrated` within a semester.
- Mentors accept requests they consider *well-targeted* (student-reported relevance ≥ 4/5).
- At least one real opportunity (internship/project) is filled through the connector.
- A department can name the three thinnest competencies in a cohort without running a survey.

None of these are measured yet — this is a prototype, and saying so is part of the submission.
