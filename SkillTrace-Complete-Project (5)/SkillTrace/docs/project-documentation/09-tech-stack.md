# 9. Technology Stack

## 9.1 Choices

| Layer | Choice | Version used | Why |
|---|---|---|---|
| Language | Python | 3.13 (3.10+ works) | Every team member reads it; huge education ecosystem |
| Web framework | Flask | 3.x | Small enough to read end-to-end, big enough for blueprints, sessions and error handlers |
| ORM | Flask-SQLAlchemy (SQLAlchemy 2.x) | 3.x | Models as Python classes; same code on SQLite and PostgreSQL |
| Auth | Flask-Login + Werkzeug password hashing | – | Session management and PBKDF2 without writing crypto by hand |
| Templates | Jinja2 (server-rendered) | – | No build step, no npm, no hydration bugs; a first-year student can trace a page |
| Styling | Hand-written CSS design system | 1436 lines | No framework and no CDN. Self-hosted Public Sans variable font (26 KB WOFF2, latin subset) so type is identical offline and inside sandboxed previews |
| Interactivity | ~120 lines of vanilla JS | – | Password reveal, mobile drawer, character counters, confirm dialogs. Nothing needs a SPA |
| Charts | Server-generated inline SVG | – | The radar chart is Python geometry + SVG paths: printable, accessible, zero JS libraries |
| Icons | Inline SVG sprite in a Jinja macro | – | No icon font, no external request, works offline |
| Database (dev) | SQLite | 3 | One file, zero setup for reviewers |
| Database (prod) | PostgreSQL via `DATABASE_URL` | 15+ | Managed by the host or an external provider; the models need no changes |
| PostgreSQL driver | psycopg2 | 2.9 | Installed via `psycopg2-binary`; `config.py` rewrites `postgres://`/`postgresql://` URLs to `postgresql+psycopg2://` so the driver is explicit rather than version-dependent |
| WSGI server | gunicorn | 23.x | Standard for Flask on PaaS; one worker + four threads fits a free 512 MB instance |
| Tests | pytest | 9.x | 87 tests, no browser needed, ~16 seconds |
| Browser tests (assets) | Playwright | 1.x | Used to capture the 18 real screenshots, not part of the shipped app |
| Docs | Markdown + SVG diagrams | – | Diffs cleanly in git; diagrams render in GitHub |
| Presentation | python-pptx + PDF export | – | Editable PPTX required by the guidelines, PDF for submission |

`requirements.txt` (runtime): `Flask`, `Flask-SQLAlchemy`, `Flask-Login`, `python-dotenv`, `gunicorn`.
`requirements-dev.txt` adds `pytest`.

## 9.2 Explicitly rejected

| Rejected | Reason |
|---|---|
| A machine-learning model for difficulty or scoring | No labelled data to train or validate on; results would be unexplainable and untestable, and we would have to pretend it was validated |
| Any LLM API for grading free text | Needs a key (guidelines forbid exposing keys), costs money, non-deterministic, unverifiable in an offline demo. The rubric is inspectable and unit-tested instead |
| React/Vue SPA | Adds a build step and a second language for zero benefit on 37 server-rendered pages; also invites "template copied" resemblance |
| Bootstrap/Tailwind default theme | The brief explicitly rejects re-skinned standard apps; a small custom system also proves the UI work |
| MongoDB | The data is highly relational (users → sessions → responses → signals); a document store would make the profile derivation harder, not easier |
| Docker-only setup | Reviewers must be able to run it with `pip install -r requirements.txt && python run.py` |
| Chart.js | Pulling a chart library to draw six polygons is a network dependency; the SVG is 40 lines of Python |

## 9.3 Development environment

```
Python 3.13 · pip venv · Flask dev server on :5000 · SQLite file in instance/
Optional: Playwright (screenshots only) · pytest (tests)
```

No Node, no Docker, no external service is required to run or demo the prototype.

## 9.4 Deployment target

* **Demo / hackathon judging:** Render free web service — one worker, `gunicorn
  "backend:create_app()"`, health check on `/healthz`, SQLite in the container. A free instance has an
  ephemeral filesystem and no shell access, so the app re-creates and re-seeds itself on each boot.
* **Anything that must keep data:** a paid Render instance with a 1 GB disk, a Railway volume, or
  PythonAnywhere's free account (persistent filesystem, WSGI file documented in the guide), with
  `UPLOAD_FOLDER` pointing at that disk/volume.
* **Database:** SQLite is acceptable on a plan with a real disk; PostgreSQL (`DATABASE_URL`) is
  required when the filesystem is ephemeral.

Environment variables: `SECRET_KEY` (mandatory in production), `FLASK_ENV=production`,
`DATABASE_URL`, `UPLOAD_FOLDER`, `SEED_DEMO_DATA`, `SESSION_COOKIE_SECURE`, `PORT`.

## 9.5 Total size

| Item | Count |
|---|---|
| Python files | 44 |
| Templates | 37 |
| Services | 12 |
| Blueprints | 14 |
| Tables | 17 |
| Tests | 39 |
| Screenshots | 18 |
| Docs | 12 + 4 diagrams |
