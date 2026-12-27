# Deployment Guide

Written for a team that has never deployed anything. Read §1 and §2 before you
choose a host — on this project, the **plan** you pick decides whether uploaded
evidence files and the SQLite database survive a restart.

Nothing in this guide requires a shell on the host: the application creates its
own tables and seeds its own catalogue on first start (§5).

---

## 1. What the app needs, and what each host actually gives you

SkillTrace is a standard WSGI app (`backend:create_app()`) that needs:

| Need | Why | Notes |
|---|---|---|
| Python 3.10+ | runtime | 3.12 recommended |
| A writable folder for uploads | evidence PDFs/images | default `instance/uploads` |
| A database | everything else | SQLite file **or** PostgreSQL URL |
| A long `SECRET_KEY` | session cookies + CSRF | app refuses to start in production without it |

**The important part:** on most free plans the filesystem is *ephemeral*. The
container is rebuilt or restarted, and everything the app wrote — the SQLite
file, uploaded evidence, session files — is gone. That is not a bug in SkillTrace;
it is how the host works.

### Host options, honestly compared

| Option | Cost | Persistence | Shell access | Verdict for this project |
|---|---|---|---|---|
| **Render — Free web service** | $0 | ❌ ephemeral. No persistent disk can be attached; files lost on every deploy, restart and spin-down (Render also spins a free service down after 15 minutes idle). Free Render Postgres **expires 30 days after creation** (14-day grace, then deleted). | ❌ none | Great for **showing the app for a week** — every visitor re-seeds automatically. Not a place to collect real student work. |
| **Render — paid instance (e.g. 0.5c-512mb, ~$7/mo) + 1 GB disk (~$0.25/GB/mo)** | ~$7.25/mo | ✅ disk keeps uploads and an SQLite file; paid Postgres has no expiry | ✅ | The cheapest way to run SkillTrace *as intended* on Render. A disk pins the service to one instance and disables zero-downtime deploys. |
| **Render — paid Postgres (from ~$6/mo) + free web service** | ~$6/mo | ⚠️ database survives, **uploads still vanish** | ❌ | Half a solution: evidence rows remain but the files behind them 404. Only sensible together with object storage. |
| **Railway** | trial credit, then usage-based | ✅ volume can be mounted | ✅ | Good paid alternative; mount a volume and set `UPLOAD_FOLDER` to it. |
| **PythonAnywhere — free "Beginner" account** | $0 | ✅ **persistent filesystem** (SQLite + uploads survive) | ✅ consoles | The only common *free* option where data actually persists. No gunicorn; uses its own WSGI file. Best free choice for a real class trial. |
| **Your own laptop / college server** | $0 | ✅ local disk | ✅ | Fine for a department pilot; needs a static IP or a tunnel to be reachable. |

**Rule of thumb:** free + persistent is only realistic on PythonAnywhere (or a
machine you control). If you want a persistent deployment on Render/Railway, it
is a small monthly cost — say so in your submission rather than pretending the
free plan keeps data.

---

## 2. Free deployment with temporary storage — what it means in practice

If you deploy on the Render free plan exactly as `render.yaml` ships:

1. **First visitor after a deploy** — the app builds an empty database, seeds the
   question bank, challenges and the demonstration accounts, and everything works.
2. **Fifteen minutes without traffic** — Render spins the service down; the next
   request wakes it in about a minute (the first page may take ~60 s).
3. **Every deploy, restart or spin-down** — the SQLite file and every uploaded
   evidence file are deleted. The next boot re-creates and re-seeds them.
4. **Anything a visitor registered** disappears with them.

That is acceptable for a hackathon demo where judges want to log in with
`aditi@skilltrace.demo` / `Demo@1234`, and it is **not** acceptable once real
students upload real work. Two honest options:

- **Demo-only free deployment** — keep it, and write "demo hosting: data resets on
  restart" in your README next to the URL.
- **Persistent deployment** — paid disk (Render), volume (Railway), or
  PythonAnywhere free, and mention which one you used.

If you keep the free plan and still want the *database* to survive, point
`DATABASE_URL` at an external PostgreSQL database (Neon and Supabase both have
free tiers that persist). Uploaded **files** will still be lost — the metadata
rows will point at files that no longer exist, and downloading them returns 404.
Tell your users, or disable evidence uploads for that deployment.

---

## 3. SQLite vs PostgreSQL

| | SQLite (default) | PostgreSQL |
|---|---|---|
| Setup | none — a file appears in `instance/` | create a database, copy its URL into `DATABASE_URL` |
| Best for | local development, single-user demos, PythonAnywhere (persistent disk) | any host with an ephemeral filesystem; anything with more than one worker |
| On a free ephemeral host | ❌ wiped on every restart | ✅ survives (external DB) |
| Concurrency | one writer at a time | many |
| Cost | free | free tiers exist, then ~$6/mo |
| Backup | copy the file | provider snapshots / `pg_dump` |
| Migration | none needed | none needed here: tables are created on first boot |

**The production recommendation in this repo** is PostgreSQL whenever the host
has an ephemeral filesystem, because otherwise the database is part of the data
you lose. `requirements.txt` already installs the driver (`psycopg2-binary`), and
`config.py` rewrites `postgres://` or `postgresql://` to
`postgresql+psycopg2://` so the correct driver is always used.

For a single-instance deployment with a real disk (Render paid, Railway volume,
PythonAnywhere, a VM), **SQLite is perfectly acceptable** for a pilot of this size
and needs zero extra services.

---

## 4. Environment variables

| Variable | Required | Example | Notes |
|---|---|---|---|
| `SECRET_KEY` | ✅ production | 64 random hex characters | **The app refuses to boot** in production while it is missing or still the placeholder. Changing it later logs everyone out. |
| `FLASK_ENV` | ✅ production | `production` | Enables the production config (secure cookies, no debug). |
| `SESSION_COOKIE_SECURE` | optional | `1` (production default) | Set `0` only if you test production mode over plain HTTP. |
| `DATABASE_URL` | optional | `postgresql://user:pass@host:5432/skilltrace?sslmode=require` | Unset → SQLite in `instance/`. `postgres://` and `postgresql://` both accepted. |
| `UPLOAD_FOLDER` | paid plan / persistent disk | `/var/data/uploads` | Must be inside the mounted disk to survive. |
| `SEED_DEMO_DATA` | optional | `1` | `1` = demo students/mentors on first boot (needed for judges). `0` = no demo accounts. Does **not** affect the question/challenge catalogue. |
| `PORT` | injected by host | `10000` | The start command binds `0.0.0.0:$PORT`. |

Generate a key:

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

---

## 5. Database initialisation and demo data — no manual step

There is **nothing to run on the host** after deploying:

- On every start the app calls `db.create_all()`, so a missing table is created.
- On an **empty** database it seeds the catalogue (59 questions, 16 challenges,
  12 opportunities) and, when `SEED_DEMO_DATA=1`, ten labelled demo accounts.
- On an **existing** database it changes nothing — seeding is idempotent, and two
  workers starting at once cannot duplicate rows (the second one is rolled back).
- If the database is not reachable yet (a managed instance still waking up), it
  retries three times with a short backoff before failing, so a cold start does
  not leave you with a crash loop.

The log line to expect on a first boot:

```
INFO Database ready · seed summary: {'questions': 59, 'challenges': 16, 'opportunities': 12, 'mentors': 4, 'students': 6}
```

`python -m backend.seed --reset` exists **for local development only** (drop and
rebuild your local database). It is not part of any deployment step, and on a free
plan you would not be able to run it anyway — free web services have no shell.

---

## 6. Render — free plan, step by step

1. Push the repository to GitHub (public for submission — see
   `git-beginner-guide.md`).
2. Render dashboard → **New** → **Blueprint** → connect the repository. Render reads
   `render.yaml` and creates a **free** web service: no disk, no database, health
   check on `/healthz`.
   *Manual alternative:* **New → Web Service** → runtime **Python 3** →
   Build command `pip install -r requirements.txt` →
   Start command `gunicorn "backend:create_app()" --bind 0.0.0.0:$PORT --workers 1 --threads 4 --timeout 60`.
3. Environment: `render.yaml` already sets `SECRET_KEY` (generated), `FLASK_ENV=production`,
   `SESSION_COOKIE_SECURE=1`, `SEED_DEMO_DATA=1`. If you created the service manually,
   add them yourself — use **Generate** for `SECRET_KEY` if the dashboard offers it,
   otherwise paste your own.
4. (Optional, keeps the *database* across restarts) add `DATABASE_URL` from an
   external PostgreSQL provider such as Neon or Supabase. Copy the **full** URL
   including `?sslmode=require` if the provider gives it.
5. **Create Web Service** and wait for the build. The first request may take ~60 s
   on the free plan.
6. Open the URL Render shows at the top of the service page. Log in as
   `aditi@skilltrace.demo` / `Demo@1234`, then walk one flow end to end.

### Upgrading the same service to persistent storage (paid)

1. Render → the service → **Settings** → change the instance type from **Free** to a
   paid one (e.g. 0.5c-512mb, ~$7/mo).
2. **Disks** → **Add disk** → mount path `/var/data`, size 1 GB.
3. Add `UPLOAD_FOLDER=/var/data/uploads`.
4. If you want SQLite to persist too, also set
   `DATABASE_URL=sqlite:////var/data/skilltrace.db` (four slashes = absolute path).
   Otherwise point `DATABASE_URL` at a paid Render Postgres instance.
5. Redeploy. Expect a short outage during the swap: a service with a disk cannot
   deploy with zero downtime, and a disk limits you to one instance.

The commented blocks at the bottom of `render.yaml` are exactly this upgrade, so
you can also uncomment them and re-apply the blueprint instead of clicking.

---

## 7. Railway (paid usage / trial credit)

1. **New Project** → **Deploy from GitHub repo** → pick the repository.
2. Railway detects Python from `requirements.txt`. If the start command is empty, set
   `gunicorn "backend:create_app()" --bind 0.0.0.0:$PORT --workers 1 --threads 4 --timeout 60`.
3. **Variables** → add `SECRET_KEY`, `FLASK_ENV=production`, `SESSION_COOKIE_SECURE=1`.
   Add a **PostgreSQL** plugin and copy its URL into `DATABASE_URL` if Railway does
   not link it automatically.
4. **Volumes** → add a volume mounted at `/data`, then set `UPLOAD_FOLDER=/data/uploads`.
5. **Settings → Networking → Generate Domain**, open it, log in with a demo account.

---

## 8. PythonAnywhere — free, with real persistence

This is the only free option here where the database **and** uploads survive.

1. Upload the project (or `git clone` it) to `/home/<user>/skilltrace`.
2. In a Bash console:
   `mkvirtualenv --python=/usr/bin/python3.10 skilltrace && pip install -r requirements.txt`
3. **Web** tab → **Add a new web app** → **Manual configuration** → Python 3.10.
4. Set the virtualenv path to the one above and the source directory to `/home/<user>/skilltrace`.
5. Edit the WSGI configuration file:

   ```python
   import os, sys
   path = "/home/<user>/skilltrace"
   if path not in sys.path:
       sys.path.insert(0, path)
   os.environ["SECRET_KEY"] = "<paste a generated secret>"
   os.environ["FLASK_ENV"] = "production"
   os.environ["UPLOAD_FOLDER"] = os.path.join(path, "instance", "uploads")
   from backend import create_app
   application = create_app()
   ```

6. **Reload**, open `https://<user>.pythonanywhere.com`, and log in. The database is
   created and seeded on the first request; no console command is required.

---

## 9. Production checklist

- [ ] `SECRET_KEY` set, long and random, and not committed anywhere
- [ ] `FLASK_ENV=production` (debug off, secure cookies on)
- [ ] Health check answers: open `/healthz` → `{"status": "ok", "database": "ok"}`
      (a **503** with `{"status": "error", "message": "database unavailable"}` means the database is
      unreachable — the exception itself is written to the host's log, never to the response)
- [ ] Log in with a demo student **and** a demo mentor
- [ ] Complete one assessment session, one challenge, one evidence upload
- [ ] Upload a 6 MB file → expect the 413 page, not a crash
- [ ] Open `/nonexistent` → branded 404
- [ ] You know, and have written down, **where the data lives** on this plan
      (ephemeral / disk / external PostgreSQL) and what is lost on a restart
- [ ] If data must persist: `DATABASE_URL` set **and** `UPLOAD_FOLDER` on a disk
- [ ] Paste the deployed URL into `README.md` and `FINAL-SUBMISSION-CHECKLIST.md`

---

## 10. Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| Build succeeds, first request is very slow | free plan cold start after 15 min idle | wait ~60 s; normal on free |
| Every deploy starts from an empty app | ephemeral filesystem (free plan) | expected; use a disk or external PostgreSQL |
| Registered users vanish after a restart | same as above | same as above |
| `RuntimeError: SECRET_KEY is missing, too short, or a known placeholder` | no `SECRET_KEY`, a value shorter than 16 characters, or a value copied from `.env.example`/documentation | generate one with `python -c "import secrets; print(secrets.token_hex(32))"`, set it, redeploy |
| Logged out after every deploy | `SECRET_KEY` changes per build | set it once as a fixed variable (Render's *Generate* keeps it stable) |
| Evidence download 404 while the row exists | uploads were on an ephemeral disk | paid disk / PythonAnywhere; the file must be re-uploaded |
| `ModuleNotFoundError: psycopg2` | `pip install -r requirements.txt` not used | the build command must install from `requirements.txt` |
| `could not connect to server` / SSL required | external PostgreSQL needs SSL | append `?sslmode=require` to `DATABASE_URL` |
| `no such table` after switching `DATABASE_URL` | pointing at an empty database | first request creates and seeds it automatically; check the logs |
| 502 / app will not start | wrong start command | must be `gunicorn "backend:create_app()"` with the quotes |
| Login “does nothing” / you bounce back to the login page | production mode sets `Secure` cookies; you are browsing over plain **HTTP** | use the host's HTTPS URL, or set `SESSION_COOKIE_SECURE=0` temporarily while testing over HTTP |
| Demo students missing but the site works | `SEED_DEMO_DATA=0` | set it to `1` and redeploy (existing catalogue rows are left alone) |
| CSS missing | wrong URL opened | open the service root URL, not a preview path |
