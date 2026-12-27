# 2. Existing System Analysis

We looked at what students and institutions actually use today, what each tool does well, and where
the gap in the problem statement survives all of them.

## 2.1 The tools in the current landscape

| Category | Examples (real, widely used) | What it records | What it cannot do |
|---|---|---|---|
| Academic records | University LMS / result portals (Moodle, college ERP) | Marks, attendance, syllabus completion | Cannot represent anything that did not appear in an exam |
| Competitive programming | LeetCode, Codeforces, HackerRank | Solved-problem counts, contest rating, per-topic tags | Focused on algorithmic coding; public ratings are relative and can dominate the picture for a beginner; no signal about communication, design or research |
| Portfolio hosting | GitHub, GitLab, personal sites | Code and commit history | Not assessed by default: a repository has no rubric and no reviewer, and a commit history says little about capability on its own |
| Course platforms | Coursera, NPTEL, edX, freeCodeCamp | Completion and certificates | A certificate records completion, which is a proxy for persistence rather than a measure of demonstrated competence |
| Professional networks | LinkedIn | Self-declared skills and endorsements | Self-report by default: skills are not verified unless a specific assessment or credential is attached |
| Job portals | Naukri, Internshala, LinkedIn Jobs | Applications, resumes | Listings commonly screen on CGPA, branch and college; the resume remains the main filter, which is the original problem |
| Assessment platforms | HackerRank for Work, Codility, SHL | Timed tests purchased by employers | The result belongs to the hiring organisation and typically does not follow the student into a longitudinal profile |
| Mentoring | Informal faculty office hours, ad-hoc alumni chats | Little that is recorded | Usually no matching step, no consent record, and no view of what the mentee has actually built |
| Institutional | AICTE internship portal, placement cells | Applications and offers | Operates at placement stage rather than development stage, so a first-year student gets little from it |

## 2.2 Research and policy context

**1. Skills gaps are the number-one barrier for employers, and hiring is shifting toward demonstrated
skill.** The World Economic Forum's *Future of Jobs Report 2025* (survey of over 1,000 employers
across 22 industry clusters and 55 economies) reports that **63% of employers identify skills gaps
as the major barrier to business transformation over 2025–2030**, that 85% plan to prioritise
upskilling, and that **48% of employers expect to use skills assessments in hiring** — second only
to work experience at 81%, and ahead of degree requirements at 43%. The report explicitly notes that
"adopting a skills-first approach can broaden talent pools and strengthen talent pipelines".
[weforum.org — Future of Jobs Report 2025, Workforce Strategies](https://www.weforum.org/publications/the-future-of-jobs-report-2025/4-workforce-strategies)

That is the demand side of our problem: employers say they want demonstrated skill, and they are
buying assessments to get it. The supply side — a student holding a portable, honest record of
demonstrated skill — has no consumer-grade home.

**2. Indian policy already mandates multidimensional, evidence-based assessment.** The National
Education Policy 2020 (para 4.35) calls for a *Holistic Progress Card*: "a holistic, 360-degree,
multidimensional report that reflects in great detail the progress as well as the uniqueness of each
learner in the cognitive, affective, and psychomotor domains … [including] progress of the child in
project-based and inquiry-based learning, quizzes, role plays, group work, portfolios". The same
paragraph anticipates software support for tracking this growth.
[education.gov.in — National Education Policy 2020 (PDF)](https://www.education.gov.in/sites/upload_files/mhrd/files/NEP_Final_English_0.pdf)
· [CBSE Academic — progress on NEP 2020 competency-based assessment and HPC](https://cbseacademic.nic.in/web_material/Manuals/Progress_of_NEP.pdf)

SkillTrace is a student-side, higher-education analogue of the same idea for *skills*, not school
subjects. The policy direction tells us the multidimensional framing is not a novelty — it is what
the system is supposed to be moving toward.

**3. Adaptive testing is a solved problem *when you have the data.*** Computerised adaptive testing
rests on item response theory — item difficulty and discrimination parameters estimated from large
response datasets (Lord, *Applications of Item Response Theory to Practical Testing Problems*, 1980;
Mislevy, Steinberg & Almond, "On the structure of educational assessments", 2003). Multi-stage and
item-level adaptation both require **calibrated** items. A student project with 59 hand-written
questions cannot calibrate anything.

This is a design constraint, not a detail: we implement the *scheduling behaviour* of adaptive
testing (start level, streak-based promotion, one-level demotion, no repeats, coverage-driven
selection) with explicit rules that anyone can audit, and we say clearly in the UI that this is
**rule-based adaptive question selection, not statistically validated CAT**.

## 2.3 Gap analysis, mapped to the problem statement

| Requirement in PS 9 | Academic marks | LeetCode-style | Portfolio (GitHub) | Course certs | LinkedIn | **SkillTrace** |
|---|---|---|---|---|---|---|
| Captures practical work | ✗ | partial (code only) | ✓ | partial | ✗ | ✓ rubrics + verified artefacts |
| Multidimensional (6 dimensions) | ✗ | ✗ | ✗ | ✗ | partial, self-declared | ✓ |
| Evidence strength / confidence | ✗ | ✗ | ✗ | ✗ | ✗ | ✓ |
| Honest "insufficient evidence" state | ✗ | ✗ | ✗ | ✗ | ✗ | ✓ |
| Explains *why* you are being recommended something | ✗ | ✗ | ✗ | ✗ | ✗ | ✓ |
| Routes to mentors with consent | ✗ | ✗ | ✗ | ✗ | partial, open DMs | ✓ |
| Routes to opportunities | ✗ | ✗ | ✗ | ✗ | ✓ (gatekept by resume) | ✓ demo catalogue + fit/gap view |
| Student owns the record | ✗ | partial | ✓ | partial | ✗ | ✓ |
| Never a permanent negative label | ✗ | ✗ (rating is public and permanent) | ✗ | ✗ | ✗ | ✓ |

## 2.4 What we borrowed, and what we changed

We deliberately reused familiar interaction patterns so a first-time user is not lost:

- **Borrowed:** the assessment session loop (question → answer → next) from adaptive-testing
  products; the "profile with dimensions" card grid from portfolio tools; the request/accept pattern
  from mentoring platforms.
- **Changed:** every dimension carries an *evidence strength* and an *insufficient evidence* state;
  difficulty changes follow published rules rather than a hidden model; written answers are scored
  against a rubric the student can read first; and the output of the whole system is not a score but
  a **next action** (roadmap item, mentor, opportunity).

## 2.5 Where an existing tool would have failed our own acceptance criteria

1. *"Profile must never show a permanent negative label."* A competitive-programming rating is a
   public, cumulative number by design — a poor fit for an honest developmental profile.
2. *"Interests must never be presented as competencies."* Self-declared skill lists (LinkedIn, most
   e-portfolio tools) record interest and claimed ability in the same field; a verification layer
   would have to be added on top.
3. *"Mentor sees evidence only after accepting."* A portfolio site is public by design; adding
   consent-gated access means building the workflow, not configuring an existing feature.
4. *"Explainable matching."* The tools surveyed above do not, by default, explain why a particular
   mentor, project or role was suggested — they rank or list.
5. *"Runs offline, no paid API."* An LLM-based evaluator would need an API key, would produce
   non-deterministic results, and could not be unit-tested the way a rubric can. For a prototype that
   must be demonstrable without a network bill, a published rubric is also the more defensible choice.
