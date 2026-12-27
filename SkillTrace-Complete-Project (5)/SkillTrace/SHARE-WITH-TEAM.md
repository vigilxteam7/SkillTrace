# SkillTrace — 5-minute tour for teammates

SkillTrace is a Flask prototype that turns hidden practical skills (things a student can actually do)
into verified evidence, and matches that evidence to internships and mentors.

**There is no public website yet.** Nothing has been deployed to a live URL, so please do not forward
a link — use one of the two options below.

---

## Option A — See it running right now (2 minutes, no install)

The prototype is currently running inside the shared Arena workspace. Open the **live preview** panel
in that workspace (port 5000). It stays up only while the workspace session is running, so it is fine
for a walkthrough today, not for a submission link.

## Option B — Run it on your own laptop (Windows, ~5 minutes) ✅ recommended

1. Get `SkillTrace-Complete-Project.zip` from the team lead and unzip it (do not unzip inside OneDrive).
2. Install Python 3.11 or newer from python.org — tick **"Add python.exe to PATH"** during setup.
3. Open the `SkillTrace` folder in VS Code.
4. `Terminal → New Terminal`, then:

```bat
py -m venv .venv
.venv\Scripts\activate
py -m pip install -r requirements.txt
py run.py
```

5. Open <http://127.0.0.1:5000> in the browser. The database and the demo accounts are created
   automatically on first start — there is nothing to import and no seeding command to run.
6. To check everything is healthy: <http://127.0.0.1:5000/healthz> →
   `{"status": "ok", "database": "ok"}`.
7. To stop the app: `Ctrl+C` in the terminal.

Fuller instructions, including troubleshooting, are in `START-HERE.md`.

---

## Demo logins

Every demo account uses the password **`Demo@1234`**.

| Role | Email | What it shows |
| --- | --- | --- |
| Student | `aditi@skilltrace.demo` | Rich profile, assessment history, roadmap, verified evidence |
| Student | `karthik@skilltrace.demo` | Mid-journey student, fewer verified competencies |
| Student | `neha@skilltrace.demo` | Partially demonstrated competencies |
| Student | `arjun@skilltrace.demo` | Challenge-heavy activity |
| Student | `divya@skilltrace.demo` | Early-stage profile |
| Student | `sanjay@skilltrace.demo` | Early-stage profile |
| Mentor | `meera@skilltrace.demo` | Mentorship requests, mentee list, evidence verification queue |
| Mentor | `rahul@skilltrace.demo` | Mentor view |
| Mentor | `fatima@skilltrace.demo` | Mentor view |
| Mentor | `vikram@skilltrace.demo` | Mentor view |

---

## The 8-click demo path (say this out loud while clicking)

1. `/` — landing page: the problem (skills invisible) and the three ways in.
2. Log in as **aditi** → `/dashboard`: competency map with confidence levels, not just "courses completed".
3. `/assess` → start an assessment: the question engine adapts — a correct answer at 75 %+ raises
   difficulty, and it stops after 3 wrong answers. Show that the number of questions is not fixed
   (5 to 9), because it ends when confidence is reached.
4. `/roadmap`: gaps become ordered next steps, driven by the assessment result.
5. `/challenges`: pick a challenge → submit a solution → the score and rubric breakdown appear.
6. `/evidence` → **Add evidence**: upload a file. It lands in the mentor verification queue, not
   straight into the profile — that is the "verified, not self-declared" part.
7. Log out, log in as **meera** → `/mentor/requests` and `/mentor/mentees`: verify the evidence the
   student just uploaded, and see the student's competency page as a mentor sees it.
8. `/discover` (as a student): opportunity matching — the score is explained, and saved opportunities
   persist.

If asked "why is this not CRUD?": the adaptive engine (`CORRECT_THRESHOLD=0.75`, `ADVANCE_STREAK=2`,
stop after 3 wrong), the rubric-based scoring, the verification gate and the match-scoring formula are
all real logic with tests, not hard-coded rows.

---

## Honest status for teammates

- **Tests:** 67 automated tests pass (`py -m pytest -q`). They cover auth, adaptive rules, rubrics,
  verification, matching, uploads, access control, the production secret guard and the health check.
- **No live deployment exists yet.** Render's free plan is enough for a judge demo but has an
  ephemeral disk (data resets on restart) and sleeps after 15 minutes idle — see
  `docs/deployment-guide.md` if we decide to deploy.
- **PostgreSQL:** the app runs on both SQLite (local) and PostgreSQL (production); the driver and URL
  handling are tested, but we have not run against a real PostgreSQL server.
- **Not yet on Windows:** everything here was verified on Linux. The Windows steps above are the
  documented path, not a tested one.
- **Placeholders to fill before submission:** team member names, GitHub URL, deployment URL
  (search for `[Member` and `REPO_PLACEHOLDER` / `LIVE_PLACEHOLDER`).
