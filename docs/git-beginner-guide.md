# Git & GitHub — Beginner Guide (exact commands)

Written for a team member who has never used git. Every command below is copy-pasteable. Anything in
`<angle brackets>` must be replaced by your own value. **We do not give you a repository URL —
GitHub creates it for you in step 3 and shows it on screen.** Never invent a URL.

## 0. One-time setup

```bash
git --version                 # should print something like git version 2.4x
git config --global user.name "<Your Name>"
git config --global user.email "<your-email@example.com>"
git config --global init.defaultBranch main
```

If `git --version` fails, install git first (git-scm.com/downloads).

## 1. Go to the project folder

```bash
cd SkillTrace          # the folder containing run.py and README.md
ls                     # you should see backend/ frontend/ database/ docs/ tests/ run.py
```

## 2. Start tracking the project (first time only)

```bash
git init
git add .
git status             # review the file list before committing
git commit -m "Initial commit: SkillTrace prototype, docs, tests"
```

`.gitignore` already excludes `instance/` (the database and uploads), `.env`, `__pycache__/` and
`.pytest_cache/`. If `git status` shows `instance/skilltrace.db` or `.env`, stop and tell the team —
a secret may have been staged.

## 3. Create the GitHub repository

1. Sign in at github.com → **New repository** (green button, or https://github.com/new).
2. Repository name: `skilltrace`. Description: `Discover. Develop. Connect. — hidden student potential`.
3. **Private** while you work, **Public** before submission (the guidelines require a public repo).
4. Do **not** tick "Add a README", ".gitignore" or a licence — you already have those files.
5. Click **Create repository**. GitHub then shows a page with commands and the repository URL —
   for this project it is `https://github.com/vigilxteam7/SkillTrace.git`. Copy the URL shown for
   your own repository.

## 4. Connect the local repo to GitHub and push

```bash
git remote add origin https://github.com/vigilxteam7/SkillTrace.git
git branch -M main
git push -u origin main
```

If it asks for a password, GitHub needs a **Personal Access Token**, not your account password:
GitHub → Settings → Developer settings → Personal access tokens → Tokens (classic) → Generate new
token → tick `repo` → copy the token and paste it as the password. Keep the token out of the repo.

## 5. Everyday workflow

```bash
git status                       # what changed?
git diff                         # what exactly changed?
git add backend/services/assessment_engine.py
git commit -m "assess: stop session after three wrong answers"
git push
```

Commit message style we used: `<area>: <what changed>` where area is one of `backend`, `frontend`,
`ui`, `assess`, `profile`, `match`, `roadmap`, `test`, `docs`, `data`.

## 6. Working with a teammate (avoid conflicts)

```bash
git pull                 # always start by pulling
# ... make changes ...
git add . && git commit -m "ui: tighten radar labels"
git pull                 # again, just before pushing
git push
```

If `git pull` reports a **conflict**, open the listed file and look for `<<<<<<<`, `=======`,
`>>>>>>>`. Keep the correct lines, delete the marker lines, then:

```bash
git add <that-file>
git commit -m "merge: resolve conflict in <that-file>"
git push
```

**Rule that saves hours:** one person edits a given file at a time. Announce in the group chat which
files you are touching.

## 7. Branches (recommended after the first day)

```bash
git checkout -b feature/mentor-matching     # create + switch
# work, commit...
git push -u origin feature/mentor-matching  # push the branch
```

Then open a Pull Request on GitHub: **Compare & pull request** → describe → **Create**. A teammate
reviews and clicks **Merge**. Afterwards:

```bash
git checkout main
git pull
```

## 8. Before you submit — the checklist commands

```bash
git status                                   # must be clean ("nothing to commit")
git log --oneline -n 20                      # history should show real, specific messages
git grep -n "SECRET_KEY\s*=\s*['\"]"         # must find nothing except config reading os.environ
git grep -ni "password" | head               # only hashing code / form labels / demo passwords in seed
```

If anything sensitive appears, remove it from the file, `git add` it, commit, and **rotate the
secret** (generate a new one) — git history keeps old commits, so a leaked key is a leaked key.

## 9. Making the repository public for submission

GitHub → repository → **Settings** → scroll to **Danger Zone** → **Change visibility** → Public →
type the repository name to confirm. Then open the repo URL in a private/incognito window to make
sure it loads without being signed in. Put that URL in `README.md` and `FINAL-SUBMISSION-CHECKLIST.md`.

## 10. Common errors, plainly explained

| Message | What it means | What to do |
|---|---|---|
| `fatal: not a git repository` | You are in the wrong folder | `cd` into the project root (where `run.py` is) |
| `error: remote origin already exists` | You already added a remote | `git remote -v` to see it; `git remote set-url origin <url>` to change it |
| `Updates were rejected because the remote contains work you do not have` | GitHub has commits you don't | `git pull --rebase` then `git push` |
| `Permission denied (publickey)` | SSH key not set up | Use the HTTPS URL instead, or add an SSH key in GitHub settings |
| `Authentication failed` | Using a password instead of a token | Create a Personal Access Token (step 4) |
| `detached HEAD` | You checked out a commit, not a branch | `git checkout main` |
| Large file warning | `instance/` was committed | `git rm -r --cached instance` then commit; check `.gitignore` |
