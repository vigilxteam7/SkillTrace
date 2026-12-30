# START HERE

You have just been handed a hackathon project. This page tells you, in order, exactly what to open
and what to run. Five minutes, no jargon.

Project: **SkillTrace** — *Discover. Develop. Connect.*
Problem Statement 9: **The Skill Nobody Sees — Discovering Hidden Student Potential** (KG HackForge).

---

## 1. What you are holding (30 seconds)

A **working** web application: Python + Flask + SQLite. Students take a short adaptive assessment,
attempt practical challenges, upload evidence of their own work, get a six-dimension skill profile
that is honest about what it does not know, a growth roadmap that explains *why*, mentors matched
with reasons, and an opportunity list that shows their gaps instead of hiding them.

It is not a design mockup. If you run it, it works. There are 110 automated tests and they pass.

## 2. Run it on Windows in VS Code (15 minutes, once)

> On macOS/Linux the same steps work — use `python3` instead of `py`, and
> `source .venv/bin/activate` instead of `.venv\Scripts\Activate.ps1`.

### 2.1 Install the two programs you need

1. **Python 3.12** — download from <https://www.python.org/downloads/windows/>.
   On the installer's first screen **tick “Add python.exe to PATH”**, then click *Install Now*.
2. **VS Code** — download from <https://code.visualstudio.com/>.
   After it opens, click the Extensions icon in the left bar (four squares) and install **Python**
   by Microsoft.

Check Python is installed: open the Start menu, type `cmd`, press Enter, then type:

```bat
py --version
```

You should see something like `Python 3.12.x`. If you see an error, reinstall Python and remember
to tick “Add python.exe to PATH”.

### 2.2 Open the project

1. Unzip `SkillTrace-Complete-Project.zip` somewhere simple, e.g. `C:\Users\<you>\Desktop\`.
   You should end up with a folder called `SkillTrace` that contains `run.py`.
2. In VS Code: **File → Open Folder…** → choose that `SkillTrace` folder.
   If VS Code asks “Do you trust the authors of the files in this folder?”, choose **Yes**.

### 2.3 Open a terminal inside VS Code

**Terminal → New Terminal** (or press `Ctrl` + `` ` ``). A panel opens at the bottom, already
pointing at the project folder. Every command below goes in that panel.

### 2.4 Create a virtual environment and install the libraries

```bat
py -m venv .venv
.venv\Scripts\Activate.ps1
```

If the second line is refused with a message about *execution policies*, either use the Command
Prompt (Terminal → **Command Prompt** in VS Code) and run `.venv\Scripts\activate.bat`, or allow
scripts once with:

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

You will know it worked when the prompt starts with `(.venv)`. Now install:

```bat
pip install -r requirements.txt
```

Expect ~20 seconds of downloading.

### 2.5 Create your local settings file

Still in the same terminal:

```bat
copy .env.example .env
py -c "import secrets; print(secrets.token_hex(32))"
```

That prints a long random string. Open the new `.env` file in VS Code (it appears in the file list
on the left), and paste the string after `SECRET_KEY=`. Save the file (`Ctrl` + `S`).

### 2.6 Start the app

```bat
py run.py
```

The terminal prints a local address. Hold `Ctrl` and click **http://127.0.0.1:5000**, or copy it into
your browser. The database and the demo data are created automatically the first time — there is
nothing else to run.

To stop the server: click in the terminal and press `Ctrl` + `C`.
To start it again later: open the folder in VS Code, run `.venv\Scripts\Activate.ps1`, then `py run.py`.

### 2.7 Check it is really working

```bat
py -m pytest -q
```

You should see a line ending in **110 passed**. If you do, everything is installed correctly.

**If something breaks**, jump to §8 — the common errors are all listed there with fixes.

## 3. Log in and click around (3 minutes)

Every demo account uses the password **`Demo@1234`**.

| Log in as | Email | Why |
|---|---|---|
| Student with a real profile | `aditi@skilltrace.demo` | See a filled-in radar, roadmap, matched mentors |
| Student with almost nothing | `arjun@skilltrace.demo` | See the honest empty states — this is where most students start |
| Mentor | `meera@skilltrace.demo` | See the mentor dashboard, request queue and mentees |

Suggested click path for a demo or a judge:

1. `/` landing page → read the "what this is not" line.
2. Log in as Aditi → **My SkillTrace profile** → the radar and the evidence-strength bars.
3. **Growth roadmap** → read one item's *why*.
4. **Find mentors** → note the reason list on a mentor card.
5. **Assess skills** → start a session, answer three questions, watch the difficulty move.
6. **Practical challenges** → open one and read the rubric *before* submitting.
7. Log out, log in as Meera → **Requests** → accept one → open the mentee.
8. Log in as Arjun → **Profile** → the "not assessed yet" states.

## 4. Check that you have everything (1 minute)

| Deliverable | Where | Done? |
|---|---|---|
| Working prototype | this folder, `python3 run.py` | ✅ |
| Automated tests (110) | `tests/` — run `py -m pytest -q` | ✅ 110 passed |
| README (25 sections) | `README.md` | ✅ |
| Documentation (12 documents) | `docs/project-documentation/` | ✅ |
| Diagrams (4, SVG + PNG) | `docs/diagrams/` | ✅ |
| Screenshots (18, real) | `docs/screenshots/` | ✅ |
| Presentation PPTX + PDF | `presentation/` | ✅ |
| Database schema | `database/schema.sql` | ✅ |
| Sample data | `database/sample-data/*.json` | ✅ |
| Git beginner guide | `docs/git-beginner-guide.md` | ✅ |
| Deployment guide | `docs/deployment-guide.md` | ✅ |
| Team contributions | `docs/team-contributions.md` | ✅ editable record |
| AI usage declaration | `docs/ai-usage-declaration.md` | ✅ editable declaration |
| GitHub repository URL | https://github.com/vigilxteam7/SkillTrace | ✅ published |
| Live deployment URL | https://skilltrace-aecq.onrender.com | ✅ published |

The two editable documents (team contributions and AI usage) are the only records the team keeps
up to date; all coding and publishing steps are done.

## 5. Put it on GitHub (10 minutes, exact commands)

Follow `docs/git-beginner-guide.md` — it assumes you have never used git. In short:

```bash
cd SkillTrace
git init
git add .
git commit -m "SkillTrace: working prototype, docs, tests"

# now create an EMPTY repository on github.com/new (no README, no .gitignore),
# then copy the URL GitHub shows you and run:
git remote add origin <the URL GitHub showed you>/skilltrace.git
git branch -M main
git push -u origin main
```

Then make the repository **public**: Settings → Danger Zone → Change visibility → Public.
Paste the repository URL into `README.md` (top table) and into `FINAL-SUBMISSION-CHECKLIST.md`.

## 6. Put it online (15 minutes) — and understand what a free plan loses

Open `docs/deployment-guide.md` and follow the **Render free plan** section. Short version: Render
dashboard → New → Blueprint → pick your repository. `render.yaml` already contains the build command,
the start command, the health check and the environment variables, so you only need to click deploy.

**Two things you must understand before you demo a URL:**

1. A free Render web service has **no persistent disk and no shell access**. The SQLite database and
   every uploaded file are deleted on each deploy, restart and spin-down; the app simply re-creates
   and re-seeds itself on the next visit. That is fine for a judge logging in with
   `aditi@skilltrace.demo` / `Demo@1234`, and it is **not** fine for real student data.
2. Nothing needs to be run after deploying — tables are created and the catalogue is seeded
   automatically on the first request. There is no shell anyway.

If you need data to survive (a real class trial, or judges uploading files), you have three honest
options: a **paid Render instance + 1 GB disk** (~$7/month + $0.25/GB), a **Railway volume**, or
**PythonAnywhere's free account**, which keeps its filesystem. All three are written out in
`docs/deployment-guide.md` §6–§8. Say which one you used in your submission; do not claim free
hosting keeps the data.

Then open the URL, log in, and walk §3 again. Paste the live URL into `README.md` and
`FINAL-SUBMISSION-CHECKLIST.md`.

## 7. What to say when you present (the 60-second version)

> Every student has work that never reaches a marksheet: the project they debugged for a week, the
> workshop they ran, the thing they taught themselves. SkillTrace gives that work a home. A student
> can start by exploring, by being tested, or by uploading something they already built — all four
> routes feed one profile of six dimensions, where every claim carries evidence strength, and the
> profile is allowed to say *"not enough evidence yet"* instead of guessing. From the profile we
> derive a roadmap that explains *why* each step exists, mentors who cover those exact gaps with
> consent on both sides, and an opportunity list that shows the student their missing skills instead
> of rejecting them silently. It is Flask, SQLite and 110 passing tests — and the assessment is
> rule-based, not a black box: the rules are published in the docs.

Then show §3 in the order given. Do not demo the admin of anything — there is none.

## 8. Common problems

| What you see | What it means | Fix |
|---|---|---|
| `ModuleNotFoundError: No module named 'flask'` | Dependencies not installed, or venv not active | `pip install -r requirements.txt`, check that `(.venv)` is in the prompt |
| `ModuleNotFoundError: No module named 'dotenv'` | Same as above | `pip install python-dotenv` |
| `jinja2.exceptions.TemplateNotFound: base.html` | Started from the wrong folder | `cd` into the folder that contains `run.py`, then run again |
| `OSError: [Errno 98] Address already in use` | Port 5000 is busy | `PORT=5050 python3 run.py` |
| "Your session expired" / CSRF error | The browser tab was open while the secret changed | Hard-reload the page and log in again |
| Login says "invalid email or password" | Demo password is case-sensitive | Use exactly `Demo@1234` |
| Empty profile for every student | You are on a database that has no catalogue yet | first start seeds it automatically; locally run `python -m backend.seed --reset` and refresh |
| PowerShell says “running scripts is disabled” | Windows script policy | `.venv\Scripts\activate.bat` in a Command Prompt, or see §2.4 |
| `py` is not recognised | Python was installed without “Add to PATH” | reinstall Python and tick that box, or use `python` instead of `py` |
| Deployed app forgot every account after a restart | free plan: ephemeral filesystem | expected — see §6 and `docs/deployment-guide.md` |
| Deploy fails with “SECRET_KEY is missing or still the development placeholder” | no environment variable on the host | add `SECRET_KEY` in the host dashboard and redeploy |

## 9. Three rules the team must not break

1. **Do not claim AI evaluation.** Scoring is a keyword rubric. It is stated in the app, in the docs
   and in the deck; keep it that way.
2. **Do not claim a validated adaptive test.** It is rule-based question selection with 59
   team-authored questions. The result screen says so.
3. **Do not invent real partners.** The mentors and opportunities shipped here are demonstration data
   and labelled as such in the database and on screen. If you add real ones, you need their consent.

## 10. Where to read more

| You want… | Open |
|---|---|
| The full project overview | `README.md` |
| Why the problem matters, with citations | `docs/project-documentation/01` and `02` |
| How every screen behaves | `docs/project-documentation/05-user-workflows.md` |
| The assessment rules and pseudocode | `docs/project-documentation/07-adaptive-assessment-design.md` |
| Matching maths | `docs/project-documentation/08-mentor-matching-design.md` |
| Test evidence | `docs/project-documentation/10-testing-report.md` |
| What is deliberately missing | `docs/project-documentation/11-limitations.md` |
| Before you submit | `FINAL-SUBMISSION-CHECKLIST.md` |
