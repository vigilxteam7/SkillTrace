# SkillTrace

**Discover. Develop. Connect.**

SkillTrace is a student skill-discovery and development platform built for **KG HackForge – Problem Statement 9: The Skill Nobody Sees**.

Students develop abilities through hobbies, personal projects, competitions, self-learning and practical experience. These abilities are not always reflected in academic marks or traditional resumes.

SkillTrace helps students identify their skills, build an evidence-backed profile, explore practical challenges, track their growth and discover relevant mentors and opportunities.

Project Links

| Item | Link |
|---|---|
| **Live Demo** | https://skilltrace-aecq.onrender.com |
| **GitHub Repository** | https://github.com/vigilxteam7/SkillTrace |
| Team | VigilX |
| Problem Statement | PS 9 – The Skill Nobody Sees |
| Presentation | `presentation/SkillTrace-Pitch.pdf` |
| Editable Presentation | `presentation/SkillTrace-Pitch.pptx` |

## Key Features

- **Multiple starting paths:** Explore interests, take assessments, submit existing work or follow a guided journey.
- **Skill profile:** View progress across six skill dimensions.
- **Adaptive assessment:** Answer questions selected using rule-based difficulty adjustment.
- **Practical challenges:** Complete tasks with visible evaluation criteria.
- **Evidence submission:** Add projects and work samples to support your profile.
- **Growth roadmap:** Get suggested next steps based on your profile.
- **Mentor matching:** Explore mentors based on areas where guidance may help.
- **Opportunity discovery:** View demonstration opportunities and identify skill gaps.
- **Collaborator matching:** Find complementary skills through mutual matching.

## Technology Stack

- **Backend:** Python, Flask
- **Database:** SQLite, with PostgreSQL support
- **Frontend:** HTML, CSS, JavaScript, Jinja2
- **Authentication:** Flask-Login
- **Testing:** pytest
- **Deployment:** Render

## Important Note

SkillTrace is a working prototype. Its assessment and challenge evaluation use rule-based logic, not AI-powered evaluation or a statistically validated assessment model. Mentor and opportunity listings are demonstration data.

For setup instructions, architecture, testing details, screenshots and limitations, see the sections below.

---



---

## Contents

1. [What it does](#1-what-it-does)
2. [Screenshots](#2-screenshots)
3. [The four entry experiences](#3-the-four-entry-experiences)
4. [The multidimensional profile](#4-the-multidimensional-profile)
5. [Rule-based adaptive assessment](#5-rule-based-adaptive-assessment)
6. [Practical challenge engine](#6-practical-challenge-engine)
7. [Evidence and verification](#7-evidence-and-verification)
8. [Growth roadmap](#8-growth-roadmap)
9. [Mentor system](#9-mentor-system)
10. [Opportunity connector](#10-opportunity-connector)
11. [Collaborator matching](#11-collaborator-matching)
12. [Technology stack](#12-technology-stack)
13. [Architecture](#13-architecture)
14. [Folder structure](#14-folder-structure)
15. [Database design](#15-database-design)
16. [Security](#16-security)
17. [Quick start](#17-quick-start)
18. [Demo accounts](#18-demo-accounts)
19. [Sample data and seeding](#19-sample-data-and-seeding)
20. [Running the tests](#20-running-the-tests)
21. [Deployment](#21-deployment)
22. [Limitations and honest disclosures](#22-limitations-and-honest-disclosures)
23. [Future scope](#23-future-scope)
24. [Documentation index](#24-documentation-index)
25. [Team, contributions and AI usage](#25-team-contributions-and-ai-usage)
26. [Interface, accessibility and responsive behaviour](#26-interface-accessibility-and-responsive-behaviour)

---

## 1. What it does

The problem statement has four demands, and SkillTrace answers each one in code:

| Demand | How SkillTrace answers it |
|---|---|
| Identify actual capability | An assessment, practical challenges and verified artefacts — not a self-declared skill checklist |
| Use practical tasks | 16 challenges with published rubrics, plus evidence upload with verification |
| Represent capability honestly | Six dimensions, four levels including **"insufficient evidence"**, an evidence-strength bar, and no permanent negative labels |
| Connect to opportunity | Growth roadmap with a *why* per item, explainable mentor matching with a consent workflow, and an opportunity connector that shows your fit **and your gaps** |

Nothing in the app claims to be statistically validated or AI-powered, and the app says so on the
screens where it matters.

## 2. Screenshots

All screenshots in `docs/screenshots/` are real captures of the running app (Playwright, freshly
seeded database).

| Landing | Student dashboard |
|---|---|
| ![Landing](docs/screenshots/01-landing-page.png) | ![Dashboard](docs/screenshots/03-student-dashboard.png) |

| Profile (radar + evidence) | Adaptive assessment |
|---|---|
| ![Profile](docs/screenshots/04-skill-profile.png) | ![Assessment](docs/screenshots/06-assessment-question.png) |

| Challenge rubric | Mentor matching with reasons |
|---|---|
| ![Challenge](docs/screenshots/09-challenge-rubric.png) | ![Mentors](docs/screenshots/11-mentor-matching.png) |

| Growth roadmap | Mentor dashboard |
|---|---|
| ![Roadmap](docs/screenshots/14-growth-roadmap.png) | ![Mentor](docs/screenshots/15-mentor-dashboard.png) |

| Mobile dashboard | Mobile navigation |
|---|---|
| ![Mobile](docs/screenshots/17-mobile-dashboard.png) | ![Mobile nav](docs/screenshots/18-mobile-nav.png) |

Full set (18): landing, registration, dashboard, profile, assessment categories, assessment question,
assessment result, challenges, challenge rubric, evidence, mentor matching, opportunities,
collaborators, roadmap, mentor dashboard, mentor mentees, mobile.

## 3. The four entry experiences

A student can start wherever they are. All four write into **one** profile, and the entry choice can
be changed at any time from `/start` or the sidebar.

| Path | Route | For a student who… | What it creates |
|---|---|---|---|
| Exploration-first | `/discover` | doesn't know what they're good at | interest signals (never skill levels) |
| Assessment-first | `/assess` | wants to be tested | assessment signals, difficulty-weighted |
| Evidence-first | `/evidence/new` | already built things | artefact signals, verified against a rubric |
| **Combined (recommended)** | `/start` | wants guidance | the full guided path in one place |

## 4. The multidimensional profile

Six dimensions: **Technical understanding · Problem solving · Communication · Creative thinking &
design · Research & analysis · Practical execution**.

Per dimension: level, 0–100 score, evidence strength (0–1), artefact count, competency rows, latest
source, and interests listed separately.

| Level | Rule (implemented in `backend/services/profile_service.py`) |
|---|---|
| `not_assessed` | no signals |
| `insufficient_evidence` | total confidence < 0.7 — *"we cannot say yet"* |
| `developing` | enough confidence, score below the demonstrated bar |
| `demonstrated` | score ≥ 0.65 **and** total confidence ≥ 1.2 |

Interests are stored with `is_evidence = False` and can never raise a level. There is no "weak",
"fail" or "bad at" anywhere in the product.

## 5. Rule-based adaptive assessment

59 questions, three difficulty levels, seven published rules (R1–R7): start level from a
self-rating, two correct in a row raises difficulty, one wrong answer lowers it, questions are never
repeated, the next question targets the least-covered competency, the session stops at 9 questions or
early if the last three were wrong. Written answers are scored by a keyword rubric.

**Honest disclosure shown to the learner:** *"Rule-based adaptive question selection, not a
statistically validated CAT. The bank has 59 team-authored items and no calibration."*

Pseudocode and the full rule table: `docs/project-documentation/07-adaptive-assessment-design.md`.
Flowchart: `docs/diagrams/adaptive-assessment-flowchart.svg`.

## 6. Practical challenge engine

16 challenges across the six dimensions. Each has a **rubric you can read before you start**:
weighted criteria, keyword expectations and minimum lengths. On submit, `evaluation_service` returns
a 0–100 score, a per-criterion breakdown, the keywords it matched, and a concrete **next activity**.
Retries are allowed and the best score counts — practice is not punished.

Scoring is deterministic keyword/word-count matching. It is **not** AI, and it can be gamed by a long
answer stuffed with keywords (documented in the limitations).

## 7. Evidence and verification

Upload a PDF/PNG/JPG/TXT/MD/ZIP (≤ 5 MB) and/or a link, describe the work, and describe **what you
personally did**. `verify_evidence` applies a rubric (contribution specificity, problem context,
outcome, artefact present) and promotes the record from `self_declared` to `verified` when the bar is
met — showing the reason. Files live outside `static/` and are served only to their owner through
`/evidence/<id>/file` (403 for anyone else, tested).

## 8. Guided onboarding and growth roadmap

**Guided onboarding** (`/onboarding`) is the first-time student experience: a short welcome intro
(under 2 seconds, skippable, respects reduced motion), a profile step (name, college, course,
education level, academic year, goal), an interest step (broad domain cards such as Web development,
Cybersecurity, AI, Data science, Design, Business, Communication) and then three **optional** steps:
a short adaptive assessment, a skill-discovery results screen and a personalised roadmap. Progress
is saved after every step, so leaving midway resumes where the student stopped. Returning students
and mentors never enter student onboarding. Interests chosen here are stored as non-evidence
signals and never create a skill level.

**Growth roadmap** (`/roadmap`) is an interactive learning path of connected milestones. Roadmap
items are **derived from live profile state**, not a static checklist. Each milestone carries a
kind, a plain-language **reason**, estimated effort, the skill dimension, and a state: *completed*,
*up next*, *available* (optional activities open at any time) or *locked* (prerequisites first).
A step only completes from real activity on the account — a submitted challenge, a completed
assessment in that dimension, or verified evidence — and completed milestones can always be
revisited. A dimension scoring ≥ 70 and `developing` is *not* treated as a gap — the fix there is
more evidence, not a mentor.

## 9. Mentor system

Students see up to 6 ranked mentors, each with a match score, **a reason list**, and *"Covers X of
your Y growth areas"*. Mentors already contacted are never re-suggested.

Workflow: **request** (focus area + 15+ word message) → **mentor accepts or declines** (capacity
enforced) → **consent** → the mentor sees a read-only mentee profile with dimensions, verified
evidence and roadmap, and can record progress. No request means no access; the student's profile is
never attached automatically. Both dashboards exist, and four demo mentors are seeded and labelled.

## 10. Opportunity connector

12 demonstration opportunities across internships, projects, competitions, workshops and
certifications — each labelled **demonstration data**. For every card the student sees required
skills, how many they meet, and **which are missing**, with a link to the roadmap item that would
close each gap.

**No fake providers, no invented internships, no placement guarantee.** `opportunities.is_demonstration`
is `True` for every seeded row and the UI prints it.

## 11. Collaborator matching

Complementary, not competitive: the matcher looks for a student whose strengths cover your thin
areas and vice versa, and explains it as *"you bring X, they bring Y"*. Never a public "weak" label,
never a ranked leaderboard, and **mutual acceptance** before any contact.

## 12. Technology stack

| Layer | Choice |
|---|---|
| Backend | Python 3.10+ / Flask 3, blueprints, application factory |
| ORM & DB | Flask-SQLAlchemy 3 · SQLite (dev and disk-backed hosts) · PostgreSQL via `psycopg2` when `DATABASE_URL` is set |
| Auth | Flask-Login, Werkzeug PBKDF2 hashing, CSRF tokens |
| Frontend | Jinja2 server-rendered templates, 1436-line hand-written CSS design system, 145 lines of vanilla JS |
| Charts | Server-generated inline SVG radar (no chart library) |
| Tests | pytest — 110 tests (includes deployment, secret-guard, health-check, UI/accessibility, onboarding, roadmap and migration tests) |
| Production | gunicorn, Render / Railway / PythonAnywhere |

No Node, no Docker, no CDN, no external API, no paid service.

## 13. Architecture

![Architecture](docs/diagrams/system-architecture.svg)

```
Browser → routes/ (14 blueprints, thin views)
        → controllers/ (15 modules: validation + orchestration)
        → services/ (12 modules: assessment, evaluation, profile, matching, roadmap, discovery)
        → models/ (17 tables)
        → SQLite / PostgreSQL
```

Detailed write-up: `docs/project-documentation/04-system-architecture.md`.

## 14. Folder structure

```
SkillTrace/
├── run.py                     # development entry point (python run.py)
├── config.py                  # Dev / Prod / Testing configuration
├── requirements.txt           # runtime deps (+ gunicorn)
├── requirements-dev.txt       # + pytest
├── Procfile, render.yaml      # deployment
├── .env.example               # environment variables (copy to .env)
├── .gitignore
├── backend/
│   ├── __init__.py            # create_app(), filters, CSRF, error handlers, seeding
│   ├── extensions.py          # db, login_manager, csrf
│   ├── security.py            # role decorators, CSRF validation, login throttling
│   ├── navigation.py          # sidebar definitions + badge counts
│   ├── seed.py                # python -m backend.seed --reset
│   ├── models/                # 12 modules → 17 tables
│   ├── services/              # 12 modules: the rules live here
│   ├── controllers/           # 15 modules
│   └── routes/                # 14 blueprints
├── frontend/
│   ├── public/css/main.css    # design system
│   ├── public/fonts/          # Public Sans (self-hosted)
│   ├── public/js/app.js       # small progressive enhancements
│   ├── public/img/            # logo, favicon, og image (SVG)
│   └── src/                   # base.html + components/ + pages/
├── database/
│   ├── schema.sql             # readable DDL generated from the models
│   └── sample-data/*.json     # 59 questions, 16 challenges, 12 opportunities, demo users
├── tests/                     # 110 pytest tests
├── docs/
│   ├── project-documentation/ # 12 documents
│   ├── diagrams/              # 4 diagrams (SVG + PNG)
│   ├── screenshots/           # 18 real captures
│   ├── team-contributions.md
│   ├── ai-usage-declaration.md
│   ├── deployment-guide.md
│   └── git-beginner-guide.md
├── presentation/              # PPTX + PDF
├── instance/                  # git-ignored: SQLite DB + uploads
├── START-HERE.md
└── FINAL-SUBMISSION-CHECKLIST.md
```

## 15. Database design

17 tables. `skill_signals` is the single write path into the profile (dimension, competency, source,
strength, confidence, `is_evidence`); `assessment_sessions` holds live adaptive state (`served_ids`,
`difficulty`); rubrics live as JSON on `challenges`.

![ER diagram](docs/diagrams/database-er-diagram.svg)

Full DDL: `database/schema.sql` · discussion: `docs/project-documentation/06-database-design.md`.

## 16. Security

- Passwords hashed with PBKDF2-SHA256 (Werkzeug); never logged, never stored in plaintext.
- Signed session cookies: `HttpOnly`, `SameSite=Lax`, `Secure` in production.
- **CSRF token on every POST**, validated in a `before_request` hook; a missing or stale token re-displays the form with a clear message (and a 400 page covers malformed requests).
- Role-based access (`@student_required`, `@mentor_required`) plus per-object ownership checks
  (evidence download → 403 for non-owners).
- Uploads: extension allow-list, 5 MB cap, randomised stored filename, private folder outside
  `static/`.
- Validation server-side on every form, Jinja autoescaping, custom 400/403/404/413/500 pages with no
  stack traces.
- No secrets in source: `.env` (git-ignored) + `.env.example`; `SECRET_KEY` generated per install.
- Login throttling in `security.py` (repeated failed attempts are delayed).

## 17. Quick start

```bash
# 1. Get the code
cd SkillTrace

# 2. Virtual environment (recommended)
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

# 3. Dependencies
pip install -r requirements.txt

# 4. Environment file (SECRET_KEY is required)
cp .env.example .env
python3 -c "import secrets; print(secrets.token_hex(32))"   # paste into SECRET_KEY in .env

# 5. Run (creates instance/skilltrace.db and seeds demo data on first run)
python3 run.py

# 6. Open http://127.0.0.1:5000
```

Requirements: Python 3.10+ (developed on 3.13), pip. No database server, no Node, no build step.

Troubleshooting: `ModuleNotFoundError: dotenv` → `pip install python-dotenv`;
`TemplateNotFound: base.html` → run from the project root; port busy → `PORT=5050 python3 run.py`;
"invalid CSRF" after a long break → reload the page (the session expired).

## 18. Demo accounts

Ten seeded accounts, all with the password **`Demo@1234`**, all flagged `is_demo`.

| Role | Email | Notes |
|---|---|---|
| Student | `aditi@skilltrace.demo` | Strong technical + weak communication — the "already good at something" case |
| Student | `karthik@skilltrace.demo` | Broad but thin evidence across dimensions |
| Student | `neha@skilltrace.demo` | Creative-heavy, little technical evidence |
| Student | `arjun@skilltrace.demo` | Mostly unassessed — good for demoing the empty states |
| Student | `divya@skilltrace.demo` | Research-leaning profile |
| Student | `sanjay@skilltrace.demo` | Partially assessed, mid-flight |
| Mentor | `meera@skilltrace.demo` | Technical writing, research methods |
| Mentor | `rahul@skilltrace.demo` | Backend engineering, debugging, system design |
| Mentor | `fatima@skilltrace.demo` | Design, product thinking, communication |
| Mentor | `vikram@skilltrace.demo` | Data analysis, research, electronics |

The login page lists four student and two mentor accounts so a judge can click straight in.
`POST /login` is CSRF-protected; use the form.

## 19. Sample data and seeding

The app seeds itself: `create_app()` creates missing tables and fills an empty database, so
a fresh clone works with no setup step, and no host ever needs a shell command. For local work
you can also drive it manually:

```bash
python -m backend.seed --reset      # drop, recreate and seed your LOCAL database
python -m backend.seed             # seed only what is missing
```

`SEED_DEMO_DATA=0` skips the ten demo accounts; the question, challenge and opportunity
catalogue is app content and is always seeded.

Data lives in `database/sample-data/`: `questions.json` (59), `challenges.json` (16),
`opportunities.json` (12, demonstration), `demo-users.json` (10 accounts). Everything is JSON so it
can be reviewed and edited without touching Python.

## 20. Running the tests

```bash
pip install -r requirements-dev.txt
python3 -m pytest -q                  # → 110 passed
PYTHONPATH=. python3 -m pytest -v     # per-test names
```

Current result in this workspace: **110 passed, 0 failed.** Coverage map and the six real bugs
the suite caught are in `docs/project-documentation/10-testing-report.md`.

## 21. Deployment

Full step-by-step instructions, including the plan comparison below, are in
`docs/deployment-guide.md`. `Procfile` and `render.yaml` are in the repository root and
are written for a **Render free instance** (no persistent disk, no shell access).

```bash
SECRET_KEY=<64 random hex chars>     # required — the app refuses to start without it
FLASK_ENV=production
DATABASE_URL=postgresql://...        # optional; SQLite file otherwise
UPLOAD_FOLDER=/var/data/uploads      # only meaningful on a plan with a real disk
gunicorn "backend:create_app()" --bind 0.0.0.0:$PORT --workers 1 --threads 4 --timeout 60
```

**Where the data lives decides what survives a restart:**

| Plan | Database | Uploads | Suitable for |
|---|---|---|---|
| Render free web service | SQLite is wiped on every deploy/restart/spin-down; an external PostgreSQL URL survives | wiped (no disk can be attached, no shell access) | a demo link for judges — every boot re-seeds itself |
| Render paid instance + 1 GB disk (~$7 + $0.25/GB per month) | SQLite file on the disk, or paid PostgreSQL | survive on the disk | a real pilot |
| Railway (usage-based) with a volume | on the volume or its PostgreSQL | survive on the volume | a real pilot |
| **PythonAnywhere free** | SQLite file persists | persist | the best **free** option when data must survive |

**Database initialisation needs no manual step.** On every start the app creates missing
tables and seeds the catalogue (59 questions, 16 challenges, 12 opportunities) — plus the
ten labelled demo accounts when `SEED_DEMO_DATA=1`. On an existing database nothing is
duplicated. Free web services have no shell, so there is no post-deploy command to run;
`python -m backend.seed --reset` is a **local development** convenience only.

`GET /healthz` returns `{"status": "ok", "database": "ok"}` and is wired into `render.yaml` as the
health check; when the database is unreachable it answers **503** with the generic body
`{"status": "error", "message": "database unavailable"}` (the full exception goes to the server
log, never to the browser). PostgreSQL is supported out of the box:
`requirements.txt` installs `psycopg2-binary`, and `config.py` rewrites
`postgres://` / `postgresql://` URLs to `postgresql+psycopg2://` so the driver is explicit.

## 22. Limitations and honest disclosures

- **The assessment is not psychometrically validated.** 59 team-authored questions, no item
  calibration, no reliability statistics. It is *rule-based adaptive question selection*, not a
  validated CAT, and the app states this where results are shown.
- **No AI evaluates your work.** Rubric scoring is keyword + length based and deterministic; it can be
  gamed and it cannot judge quality.
- **Evidence verification is self-declared plus a checklist** — it cannot prove an artefact is yours.
- **Mentors and opportunities are demonstration data**, clearly labelled. No placements are promised.
- **Practical execution has no assessment questions** — it is only evidenced by challenges and
  artefacts, so a student who never submits anything will see *insufficient evidence* there.
- **No email notifications**, no password-reset email, no SSO, no admin console, no cohort analytics.
- **Not audited for accessibility or security** as a production system; it implements the standard
  controls and tests them.
- **SQLite + `db.create_all()`** for a one-command install; additive schema upgrades are applied
  in place on start-up (`backend/services/schema_service.py`, SQL in `database/migrations/`), while
  full Alembic migrations remain future work.
- **Free hosting does not keep data.** On any Render/Railway free plan the filesystem is
  ephemeral: the SQLite database and every uploaded evidence file are deleted on redeploy,
  restart or spin-down, and free web services have no shell or persistent disk. A persistent
  deployment needs a paid disk/volume, an external PostgreSQL database, or a host with a real
  disk such as PythonAnywhere. Uploaded *files* are the hard part — an external database keeps
  the rows, but the files behind them still need persistent storage.

Full list: `docs/project-documentation/11-limitations.md`.

## 23. Future scope

Item calibration with real response data; a human review queue for evidence; email notifications and
password reset; portfolio PDF export; Flask-Migrate; a faculty cohort dashboard; real employer
accounts with vetted postings; Open Badges / verifiable-credential export; regional languages; a PWA.

Deliberately **not** planned: public student leaderboards, selling student data, or an unvalidated
LLM "assessor". See `docs/project-documentation/12-future-scope.md`.

## 24. Documentation index

| Document | Contents |
|---|---|
| `docs/project-documentation/01-problem-understanding.md` | Problem restated, users, root causes, success criteria, non-goals |
| `…/02-existing-system-analysis.md` | Landscape table, WEF 2025 and NEP 2020 citations, gap analysis vs PS 9 |
| `…/03-proposed-system.md` | The idea, four entry points, levels, engines, what it is not |
| `…/04-system-architecture.md` | Layers, request lifecycle, security architecture, environments |
| `…/05-user-workflows.md` | Every flow, step by step, with edge behaviour |
| `…/06-database-design.md` | 17 tables, relationships, design decisions, seeding |
| `docs/ui-audit.md` | interface audit: issues found, design decisions, responsive and accessibility work, verification |
| `…/07-adaptive-assessment-design.md` | Rules R1–R7, pseudocode, question-bank breakdown, tests |
| `…/08-mentor-matching-design.md` | Gap weighting, scoring formula, consent protocol, collaborator/opportunity fit |
| `…/09-tech-stack.md` | Choices, rejected options with reasons, counts |
| `…/10-testing-report.md` | Real pytest output, coverage map, six bugs found and fixed, gaps |
| `…/11-limitations.md` | Everything this prototype is not |
| `…/12-future-scope.md` | Prioritised roadmap and what we refuse to build |
| `docs/diagrams/` | Architecture, adaptive-assessment flowchart, mentor-matching flowchart, ER diagram (SVG + PNG) |
| `docs/screenshots/` | 18 real captures |
| `docs/deployment-guide.md` | Render / Railway / PythonAnywhere, env vars, production checklist |
| `docs/git-beginner-guide.md` | Exact git commands from `git init` to a public repo |
| `docs/team-contributions.md` | **Editable** five-member contribution template |
| `docs/ai-usage-declaration.md` | **Editable** AI usage declaration |
| `START-HERE.md` | Absolute-beginner handover: what to open, what to run, what to submit |
| `FINAL-SUBMISSION-CHECKLIST.md` | Tick-box list before you submit |

## 25. Team, contributions and AI usage

**Team:** the five-member contribution split is recorded in `docs/team-contributions.md`.

**AI tools:** declared in `docs/ai-usage-declaration.md`, including which tools were used for what and
how the output was reviewed. No AI service runs inside the application.

**Repository:** https://github.com/vigilxteam7/SkillTrace

**Live application:** https://skilltrace-aecq.onrender.com

---

Built for **KG HackForge · Problem Statement 9 · The Skill Nobody Sees**.

If you are a judge: start with `START-HERE.md` (2 minutes) and then run
`PYTHONPATH=. python3 -m pytest -q`.

---

## 26. Interface, accessibility and responsive behaviour

The interface is one hand-written design system (`frontend/public/css/main.css`) plus about
145 lines of vanilla JavaScript. There is no CSS framework, no icon font and no CDN request of any
kind, so the app renders identically offline, on a phone and inside a sandboxed preview.

**Visual system.** One typeface (Public Sans, self-hosted variable WOFF2). Flat surfaces — no
gradients, no glow shadows, no gradient text and no `backdrop-filter`. Navy surfaces for navigation
and public headers, warm paper for content, one green accent for primary actions, and amber / brick
reserved for status. Small radii (4–8 px) so buttons and badges read as controls rather than pills.
Labels are sentence case at 12–13 px instead of tiny uppercase text. Six muted dimension colours
replace the pastel palette, and every colour-coded state is also spelled out in words.

**Accessibility.** Skip link as the first tab stop; one `<h1>` per page; heading levels never skip;
every form control has a visible label (the one icon-only control is the sign-out button, which has
an `aria-label`); decorative SVGs are `aria-hidden`; `aria-current="page"` on the active nav item;
`aria-expanded` on both mobile menu buttons; the drawer closes on Escape, on scrim click and after
following a link, and returns focus to its toggle; focus-visible rings use a 3:1+ contrast blue;
flash messages live in an `aria-live` region; error pages explain the problem and offer a real route
back. All body/UI colour pairs were checked and pass WCAG AA (see `docs/ui-audit.md`).

**Responsive.** Breakpoints at 1080, 920, 840, 720, 560 and 380 px. The sidebar becomes an
off-canvas drawer capped at `min(84vw, 300px)` with a scrim, so the page stays visible behind it.
Multi-column grids collapse to one column, skill rows move the meter onto its own line so status
text is never clipped, definition lists and forms stack, tables become labelled value rows
(`data-label`), and the top bar drops its badge and context line below 480 px. Verified at 320,
390, 430, 768, 1024 and 1440 px with no horizontal overflow.

**Content.** Every page answers one question. The landing page states what the product does and what
it does not claim; the dashboard shows four figures, the recommended next action, three next steps and
the skill profile; long explanations sit behind “see more” disclosures instead of filling the screen.
Sample data is labelled as sample data.

**SEO.** Per-page `<title>` and meta description, canonical link for public pages, Open Graph tags,
`theme-color`, an SVG favicon, `/robots.txt` (public pages allowed, signed-in areas disallowed) and
`/sitemap.xml` (public pages only).
