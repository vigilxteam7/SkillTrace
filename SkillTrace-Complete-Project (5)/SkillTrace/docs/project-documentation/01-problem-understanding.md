# 1. Problem Understanding

## 1.1 The problem statement we were given

**Problem Statement 9 — "The Skill Nobody Sees: Discovering Hidden Student Potential"**

> Many students possess practical skills through personal projects, competitions, self-learning and
> problem-solving activities, but these abilities are not always reflected in their academic marks
> or resumes.
>
> **Challenge:** How can technology identify students' actual capabilities through practical tasks
> and connect their demonstrated skills with suitable internships, projects and industry
> opportunities?

The guidelines add one warning that shaped every design decision we made:

> "Students should not simply build a normal CRUD application or an existing application with a
> different user interface."

## 1.2 What the statement actually asks for

Reading the statement carefully, it contains **four** distinct demands, not one:

| # | Demand | What it implies for the build |
|---|--------|------------------------------|
| 1 | *Identify* actual capability | Assessment must measure performance, not self-declaration. A "pick your skills" checklist is exactly the thing the statement complains about. |
| 2 | Do it *through practical tasks* | The centre of gravity has to be tasks: challenges with rubrics, artefacts students submit, verification of those artefacts. |
| 3 | Represent capability *honestly* | Marks are a narrow, high-stakes measure; a replacement must not become another narrow, high-stakes measure. It needs "I don't have enough evidence yet" as a first-class answer. |
| 4 | *Connect* to real opportunity | A score that nobody acts on is a dashboard, not a solution. The output must route students to mentors and opportunities. |

## 1.3 Who is affected, and how

**Primary user — the "invisible" student.** A second-year engineering student who has built three
working side projects, won a local hackathon and taught themselves a frontend framework. Their
marksheet shows 68%. Their resume shows a subject list. Nothing in the system they are inside of
records that they debug well, explain clearly, or finish things. They are not lacking skill; they
are lacking **evidence infrastructure**.

**Secondary user — the mentor / faculty member.** Wants to help, has limited hours, and has no way
to tell in advance which student actually needs which kind of help. Mentor–mentee pairing today
happens through memory, timetables and who asked first.

**Tertiary user — the recruiter or opportunity provider.** Receives hundreds of near-identical
resumes. Wants signal about demonstrated ability, and currently substitutes college tier and CGPA
for it, because nothing better is available.

**Institutional user — the department / placement cell.** Needs to know which competencies are thin
across a cohort, and currently finds out only at placement season.

## 1.4 Why the problem persists (root causes)

1. **Assessment is one-dimensional and terminal.** Marks aggregate everything into one number at the
   end of a semester. The information needed to identify a hidden strength is destroyed by the
   aggregation.
2. **Evidence has nowhere to live.** A student may have a working repository, a competition
   certificate and a write-up, but there is no place in the academic system where those artefacts
   are collected, described and assessed.
3. **Self-report is unreliable in both directions.** Confident students over-claim; quiet students
   under-claim. Any system built only on self-declaration reproduces the same bias it is meant to fix.
4. **Interests are treated as skills.** "I am interested in design" and "I have demonstrated design
   competence" are different facts, but most profiles merge them.
5. **There is no feedback loop.** A student is told they are weak, after the point at which they can
   do anything about it, with no specific next action.

## 1.5 What "success" would look like

For this hackathon build, we defined success in a way we could actually test:

- A student can arrive through **any** of four entry points (explore, assess, show evidence, or the
  combined path) and end up in **one** profile that gets stronger with each activity.
- After completing real tasks, the profile distinguishes *"we have no evidence"* from *"here is
  evidence of a developing skill"* from *"demonstrated"* — and never says "you are bad at this".
- Every recommendation in the roadmap states **why** it exists and links to the action that would
  close it.
- A mentor can be matched with an explanation the student can read, and gets access to the student's
  evidence **only after accepting a request**.
- Everything above is a working Flask application with tests, not a slide.

## 1.6 What we deliberately did **not** build

- **No machine-learning model.** We do not have the labelled data that would be needed to train or
  validate one, and claiming otherwise would be dishonest. Difficulty adaptation is a transparent
  rule set (documented in `07-adaptive-assessment-design.md`).
- **No psychometric claims.** Real computerised adaptive testing (CAT) needs an item bank calibrated
  with item response theory, i.e. thousands of responses per item. Our bank has 59 questions written
  by the team. The UI says so.
- **No fake AI evaluation.** Written answers are scored by a published keyword rubric and a length
  check. The student can read the rubric before submitting.
- **No invented partners.** Every mentor and opportunity in the app is labelled as demonstration data.

## 1.7 Scope boundary for the prototype

In scope: student and mentor roles, four entry experiences, adaptive assessment, practical
challenges with rubrics, evidence upload plus verification, multidimensional profile, growth roadmap
with reasons, mentor matching plus consent workflow, opportunity connector, complementary
collaborator matching, settings, dashboards, error pages, automated tests.

Out of scope for the prototype (documented in `11-limitations.md`): real institutional identity
(SSO), email delivery, payment, employer accounts posting live opportunities, mobile apps, and any
claim of statistical validity.
