# Final Submission Checklist

Work top to bottom. Each box is something a judge or an evaluator can actually check.

---

## A. Before you touch anything

- [ ] Every team member can run `python3 run.py` on their own machine and see the login page.
- [ ] `py -m pytest -q` (or `python3 -m pytest -q`) shows **110 passed** on the machine you will demo from.
- [ ] You have read `START-HERE.md` §9 (the three rules: no fake AI, no validated-CAT claim, no invented partners).

## B. Repository and code

- [ ] `git status` is clean; there are no uncommitted edits.
- [ ] `.gitignore` excludes `instance/`, `.env`, `__pycache__/`, `.venv/`, `.pytest_cache/`.
- [ ] `git grep -ni "api_key\|secret_key\s*=\s*['\"]"` shows only `os.environ` reads and `.env.example` placeholders.
- [ ] `instance/skilltrace.db` and any uploaded evidence files are **not** in the repository.
- [ ] `pip install -r requirements.txt` works on a clean virtual environment.
- [ ] Repository is **public** and opens in an incognito window.
- [ ] README top table has: team name, GitHub URL, live URL, presentation path.

## C. The five required submission items

- [ ] **GitHub repository URL** — pasted in `README.md`, `FINAL-SUBMISSION-CHECKLIST.md` and the submission form.
- [ ] **Live deployment URL** — opened in a browser, logged in, one full flow completed.
- [ ] **Presentation PDF** — `presentation/SkillTrace-Pitch.pdf`, **12 slides**, exported from the PPTX.
- [ ] **Working prototype** — the deployed app, seeded, with demo credentials on the login page.
- [ ] **README with setup + contributions** — setup in §17, contributions in §25 and `docs/team-contributions.md`.

## D. Features the problem statement requires

- [ ] Four entry experiences exist and all write to one profile: `/discover`, `/assess`, `/evidence/new`, `/start`.
- [ ] Adaptive assessment: 3 difficulty levels, no repeated questions, competency breakdown, disclosure that it is rule-based (visible on the result screen).
- [ ] Practical challenges: rubric readable **before** submitting, rule-based scoring, feedback, next activity.
- [ ] Profile: six dimensions with the four levels — not assessed / insufficient evidence / developing / demonstrated — plus evidence strength.
- [ ] Roadmap: every item has a visible **why** and a status the student can change.
- [ ] Mentors: student + mentor roles, request → accept/decline → consent → mentee view, both dashboards.
- [ ] Opportunities: labelled demonstration data, fit **and** gaps shown, no placement promise.
- [ ] Collaborators: complementary matching with mutual acceptance, no public "weak" labels.
- [ ] Dashboard nav has all 11 items: Dashboard, Discover, Assess, Challenges, Submit Evidence, Profile, Roadmap, Find Mentors, Opportunities, Collaborators, Settings.
- [ ] Landing page, login, registration with role selection.
- [ ] Responsive: check at 390 px wide — sidebar collapses to a drawer, no horizontal scroll.

## E. Honesty and integrity

- [ ] No screen claims AI evaluates work.
- [ ] No claim of a statistically validated CAT; the limitation is stated where results appear.
- [ ] Every demo mentor and opportunity is labelled as demonstration data in the UI.
- [ ] `docs/team-contributions.md` filled in: real names, roles, percentages summing to 100%.
- [ ] `docs/ai-usage-declaration.md` filled in: real tools only, deleted rows for tools you did not use, signed with a date.
- [ ] No fabricated screenshots: every image in `docs/screenshots/` is a capture of the running app.
- [ ] Test results quoted in the README are the ones you actually see when you run pytest.

## F. Documentation and presentation

- [ ] `README.md` sections 1–25 present and readable.
- [ ] `docs/project-documentation/` has 12 documents.
- [ ] `docs/diagrams/` has 4 diagrams in SVG **and** PNG.
- [ ] `docs/deployment-guide.md`, `docs/git-beginner-guide.md` present.
- [ ] PPTX opens and is editable; PDF is the exported version of the same slides.
- [ ] Slide count is within the official **8–12** range (this deck: **12**) and covers every required
      section: title + team · problem · existing system · limitations of existing system · proposed
      system · unique features · tech stack · architecture · demo screenshots · applications / future
      scope · conclusion · GitHub + deployment links · individual contributions · AI tools used.
- [ ] Both URLs (repository and live demo) are shown correctly on the closing slide.

## G. Deployment reality (read before you claim anything about hosting)

- [ ] You know **which plan** the live URL runs on, and you have written it next to the URL
      ("Render free — data resets on restart" is an honest label).
- [ ] `render.yaml` still contains **no `disk:` block and no `databases:` block** — free Render web
      services support neither (and free Render PostgreSQL expires 30 days after creation).
- [ ] If the plan is free/ephemeral, you have **not** claimed persistent storage anywhere in the README,
      the deck, or the submission form.
- [ ] If you need data to survive, you chose one of: paid Render instance + disk, Railway volume, or
      PythonAnywhere (persistent filesystem) — and `UPLOAD_FOLDER` points inside that disk/volume.
- [ ] `DATABASE_URL` (if set) is a `postgresql://` URL with `?sslmode=require` when the provider needs SSL;
      the app pins the `psycopg2` driver itself.
- [ ] `/healthz` on the deployed URL returns `{"status": "ok", "database": "ok"}`.
- [ ] The deploy logs show `Database ready · seed summary: …` on the first boot, and **no manual
      seeding command was needed** (free plans have no shell).
- [ ] You did not paste a `SECRET_KEY` into the README, the deck, or the repository.

## H. Live-site smoke test (do this last, on the deployed URL)

- [ ] Landing page loads with styling (no unstyled HTML).
- [ ] Register a brand-new account → lands on `/start`.
- [ ] Run an assessment of 9 questions → result page shows the rule-based disclosure.
- [ ] Submit a challenge → score, per-criterion feedback and next activity appear.
- [ ] Upload a small PDF as evidence → verification status changes and explains why.
- [ ] Profile shows the new evidence strength; roadmap shows at least one item with a why.
- [ ] Send a mentor request → log in as `meera@skilltrace.demo` → accept it → open the mentee.
- [ ] Save an opportunity; reload — it is still saved.
- [ ] Upload a 6 MB file → the 413 page appears (not a crash).
- [ ] Open `/does-not-exist` → branded 404.
- [ ] Log out → `/dashboard` redirects to login.

## I. Ten minutes before you present

- [ ] Deployed app is warm (open it once to beat the free-tier cold start).
- [ ] Demo accounts appear **without any manual step** (the app seeds on first boot); if they do not,
      check the host's log line `Database ready · seed summary: …` and that `SEED_DEMO_DATA=1`.
- [ ] Browser zoom at 100%, one tab, no extensions overlaying the page.
- [ ] Backup: the local app running on `127.0.0.1:5000` in case the network fails.
- [ ] Backup 2: `docs/screenshots/` open in a file browser, in the order of §3 of `START-HERE.md`.
- [ ] You can say, in one line, what the hosting plan loses on a restart — and why the demo still works.
- [ ] One team member owns the demo, one owns the slides, one watches the clock.
- [ ] You can state, in one sentence each: what it does, what it does **not** claim, and what you would do next.

---

## Submission details

| Item | Value |
|---|---|
| GitHub repository URL | https://github.com/vigilxteam7/SkillTrace |
| Live deployment URL | https://skilltrace-aecq.onrender.com |
| Presentation PDF path | `presentation/SkillTrace-Pitch.pdf` |
| Team and contribution split | `docs/team-contributions.md` |

---

## Interface and accessibility (this revision)

- [ ] `python3 -m pytest -q` → **110 passed** (includes 20 interface / accessibility / SEO tests and 23 onboarding / roadmap / migration tests)
- [ ] `docs/ui-audit.md` read: issues found, what changed, what was verified, what was not
- [ ] 18 screenshots in `docs/screenshots/` reflect the current interface (recaptured)
- [ ] `/robots.txt` and `/sitemap.xml` answer on the deployed URL after the next deploy
- [ ] Checked on a phone for real (the audit simulated widths only)
