# 4. System Architecture

![System architecture](../diagrams/system-architecture.svg)

*(PNG version: `docs/diagrams/system-architecture.png`.)*

## 4.1 Shape of the application

A single Flask application assembled by an application factory, with **strict layering**:

```
frontend/src/*.html        Jinja templates (server-rendered, no SPA framework)
frontend/public/           main.css design system, one small app.js, inline SVG icons
        ↓ render
backend/routes/            14 blueprints — thin view functions, one per feature area
backend/controllers/       15 modules — validation + orchestration, no SQL
backend/services/          12 modules — the rules: assessment, evaluation, profile, matching, roadmap
backend/models/            12 SQLAlchemy model modules → 17 tables
        ↓
instance/skilltrace.db     SQLite (dev) · PostgreSQL via DATABASE_URL (prod)
instance/uploads/          private evidence files, served only through an owner-checked route
```

A request never skips a layer downward: routes call controllers, controllers call services, services
call models. That is why the rules are unit-testable without HTTP (see `10-testing-report.md`) and
why a level can only ever be *computed*, never assigned by a form.

## 4.2 Numbers (verified by running the app)

| Metric | Value |
|---|---|
| Blueprints | 14 (`auth`, `dashboard`, `discover`, `assess`, `challenges`, `evidence`, `profile`, `roadmap`, `mentors`, `mentor_portal`, `opportunities`, `collaborators`, `settings`, `static`) |
| URL rules | 43 |
| Service modules | 12 |
| Model modules / tables | 12 / 17 |
| Templates | 37 |
| Python (`backend`, `tests`, `run.py`, `config.py`) | ~5,400 lines |
| CSS design system | 1436 lines, hand-written, no framework, self-hosted Public Sans |
| Dependencies | Flask, Flask-SQLAlchemy, Flask-Login, python-dotenv (+ pytest for tests, gunicorn in production) |

## 4.3 Layer responsibilities

### Presentation (`frontend/`)
Jinja templates extend one of two shells in `base.html`: an authenticated shell (fixed sidebar,
11 nav items, user card) and a public shell (landing / login / register / error pages). A macro
library (`components/ui.html`) provides the visual vocabulary: `radar_chart`, `level_badge`, `meter`,
`ring`, `evidence_badge`, `empty_state`. All icons are inline SVG (`components/icons.html`) — no icon
CDN, no external font, so the app works offline and inside a sandboxed preview.

### Routes (`backend/routes/`)
One blueprint per feature. A route does three things: check the role, call a controller, render a
template (or redirect with a flash message). No business logic lives here.

### Controllers (`backend/controllers/`)
Parse and validate form data, apply CSRF and role rules through `security.py`, call the relevant
services, and return either a template context dict or an `(ok, message)` tuple for POST handlers.
This is where "message must be at least 15 words", "file must be a PDF/PNG/JPG/ZIP under 5 MB" and
"this mentor is at capacity" are enforced.

### Services (`backend/services/`)
The six concepts that make SkillTrace more than CRUD:

| Service | Responsibility |
|---|---|
| `assessment_engine` | start difficulty, question selection, difficulty transitions, session termination, result assembly |
| `evaluation_service` | rubric scoring for challenge submissions; evidence verification rubric |
| `profile_service` | signal→dimension aggregation, levels, evidence strength, radar geometry, growth gaps |
| `roadmap_service` | derive roadmap items with a reason from live profile state |
| `matching_service` | mentor ranking + reasons, opportunity fit/gap, complementary collaborators |
| `discovery_service` | exploration questionnaire → interests and suggested categories |
| `upload_service` | extension allow-list, size cap, safe stored filename, private path |
| `competency_map` | the six dimensions, labels, colours, category→dimension mapping |
| `activity_service`, `seed_service`, `navigation` | activity feed, sample data, nav + badge counts |

### Models (`backend/models/`)
17 tables. Every table that stores learner work carries `user_id` with cascade delete. JSON columns
hold the lists the rule engines read (rubric criteria, served question ids, matched keywords,
suggested categories).

## 4.4 Request lifecycle (example: submitting a challenge)

1. `POST /challenges/<slug>/submit` → `routes/challenges.py::submit` checks `@student_required`.
2. `controllers/challenge_controller.py` validates CSRF, word count, and optional file via
   `upload_service.save_upload`.
3. `services/evaluation_service.evaluate_challenge` walks the rubric criteria: keyword coverage
   (deduplicated), word-count floor, structure check → per-criterion points → 0–100 score + feedback.
4. `services/profile_service.add_signal` stores a `skill_signal` with `strength` and `confidence`
   derived from the score and the challenge difficulty.
5. `roadmap_service` re-derives the roadmap; `activity_service` logs the event.
6. The route redirects to the submission result, which prints the rubric breakdown and the next
   activity.

## 4.5 Security architecture

| Control | Implementation |
|---|---|
| Password storage | `werkzeug.security` PBKDF2-SHA256, never plaintext, never logged |
| Sessions | Flask signed session cookie; `SESSION_COOKIE_HTTPONLY`, `SAMESITE=Lax`, `SECURE` in production |
| CSRF | Token issued per session, injected into every form via a template global, validated in a `before_request` hook for all unsafe methods; a missing or stale token re-displays the form with a clear message instead of silently dropping the request |
| Access control | `@login_required` + role decorators (`@student_required`, `@mentor_required`) and per-object ownership checks (evidence file download) |
| Uploads | Extension allow-list (pdf, png, jpg, jpeg, txt, md, zip), 5 MB cap (`MAX_CONTENT_LENGTH`), random stored filename, private folder outside `static/`, download served only to the owner |
| Input limits | Server-side length/word checks mirroring the client hints; Jinja autoescaping everywhere |
| Errors | Custom 400/403/404/413/500 pages; no stack traces to users; 413 explains the size limit |
| Secrets | `.env` (git-ignored) + `.env.example`; `SECRET_KEY` generated per install; nothing hard-coded |

## 4.6 Configuration and environments

`config.py` defines `DevelopmentConfig`, `ProductionConfig`, `TestingConfig`.

- **Dev:** SQLite at `instance/skilltrace.db`, uploads in `instance/uploads`, debug reloader.
- **Prod:** `DATABASE_URL` (PostgreSQL), `SECRET_KEY` from the environment, secure cookies,
  `UPLOAD_FOLDER` on a persistent disk, served by gunicorn.
- **Testing:** in-memory SQLite with `StaticPool` + `check_same_thread=False` so every request in a
  test shares one database (this was a real bug we fixed — see the testing report).

## 4.7 Why this architecture for a hackathon

- **Understandable by a first-year student:** no async, no message queue, no ORM magic beyond
  `db.session`.
- **Testable:** the rules sit in pure-ish functions that take a user and return a dict.
- **Deployable in one command:** `gunicorn "backend:create_app()"` with three environment variables.
- **Honest:** the layer that could over-claim (services) contains the disclosures and the thresholds,
  in one place, in reviewed code.
