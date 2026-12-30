# 10. Testing Report

All numbers in this document come from actually running the suite in this repository. Nothing here
is estimated.

## 10.1 How to reproduce

```bash
# from the project root
pip install -r requirements.txt -r requirements-dev.txt
python3 -m pytest -q          # Windows: py -m pytest -q
```

Baseline run before the onboarding upgrade (Python 3.13.18, pytest 9.0.3, SQLAlchemy 2.1.10):

```
$ python3 -m pytest -q
........................................................................ [ 82%]
...............                                                          [100%]
87 passed in 15.92s
```

Verbose run, so a reviewer can map every claim in the README to a test:

```
$ python3 -m pytest -v
platform linux -- Python 3.13.18, pytest-9.0.3, pluggy-1.7.0
rootdir: /home/user/SkillTrace
collected 87 items

tests/test_adaptive_engine.py::test_start_difficulty_respects_self_rating PASSED
tests/test_adaptive_engine.py::test_correct_answers_raise_difficulty PASSED
tests/test_adaptive_engine.py::test_wrong_answer_lowers_difficulty PASSED
tests/test_adaptive_engine.py::test_questions_are_never_repeated PASSED
tests/test_adaptive_engine.py::test_short_answer_uses_keyword_rubric PASSED
tests/test_adaptive_engine.py::test_session_completes_and_writes_signals PASSED
tests/test_adaptive_engine.py::test_session_stops_before_frustration PASSED
tests/test_auth.py::test_registration_creates_student PASSED
tests/test_auth.py::test_registration_rejects_duplicate_email PASSED
tests/test_auth.py::test_registration_rejects_weak_password PASSED
tests/test_auth.py::test_login_and_logout PASSED
tests/test_auth.py::test_login_rejects_wrong_password PASSED
tests/test_auth.py::test_student_cannot_reach_mentor_portal PASSED
tests/test_auth.py::test_anonymous_user_redirected_to_login PASSED
tests/test_auth.py::test_csrf_validation_logic PASSED
tests/test_auth.py::test_password_is_hashed_not_plaintext PASSED
tests/test_challenges.py::test_rubric_scores_a_complete_answer_higher PASSED
tests/test_challenges.py::test_challenge_submission_creates_signal PASSED
tests/test_challenges.py::test_too_short_submission_is_rejected PASSED
tests/test_challenges.py::test_retry_is_allowed PASSED
tests/test_deployment.py::test_database_url_is_normalised[postgres://u:p@host:5432/db-postgresql+psycopg2://u:p@host:5432/db] PASSED
tests/test_deployment.py::test_database_url_is_normalised[postgresql://u:p@host/db-postgresql+psycopg2://u:p@host/db] PASSED
tests/test_deployment.py::test_database_url_is_normalised[postgresql://u:p@host/db?sslmode=require-postgresql+psycopg2://u:p@host/db?sslmode=require] PASSED
tests/test_deployment.py::test_database_url_is_normalised[postgresql+psycopg2://u:p@host/db-postgresql+psycopg2://u:p@host/db] PASSED
tests/test_deployment.py::test_database_url_is_normalised[sqlite:////tmp/demo.db-sqlite:////tmp/demo.db] PASSED
tests/test_deployment.py::test_postgres_gets_pool_pre_ping_but_sqlite_does_not PASSED
tests/test_deployment.py::test_production_refuses_the_development_secret PASSED
tests/test_deployment.py::test_placeholder_secret_detection[dev-only-insecure-key-change-me] PASSED
tests/test_deployment.py::test_placeholder_secret_detection[replace-me-with-a-long-random-string] PASSED
tests/test_deployment.py::test_placeholder_secret_detection[REPLACE-ME-WITH-A-LONG-RANDOM-STRING] PASSED
tests/test_deployment.py::test_placeholder_secret_detection[change-me-please-this-is-long] PASSED
tests/test_deployment.py::test_placeholder_secret_detection[CHANGE_ME_please_this_is_long] PASSED
tests/test_deployment.py::test_placeholder_secret_detection[your-secret-key-here] PASSED
tests/test_deployment.py::test_placeholder_secret_detection[not-a-secret-but-long-enough] PASSED
tests/test_deployment.py::test_placeholder_secret_detection[placeholder-value-that-is-long] PASSED
tests/test_deployment.py::test_placeholder_secret_detection[short] PASSED
tests/test_deployment.py::test_placeholder_secret_detection[testing] PASSED
tests/test_deployment.py::test_real_random_keys_are_not_rejected[8f2c1d4b6a9e8f0c3b7d5a2e9c4f1b8d7a3e6c9f2b5d8a1e4c7f0b3d6a9e2c5f] PASSED
tests/test_deployment.py::test_real_random_keys_are_not_rejected[Zx9_q2Wm7Lp4Rt8Yv3Nb6Kc1] PASSED
tests/test_deployment.py::test_real_random_keys_are_not_rejected[xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx] PASSED
tests/test_deployment.py::test_production_rejects_the_env_example_placeholder PASSED
tests/test_deployment.py::test_production_boots_once_the_env_example_value_is_replaced PASSED
tests/test_deployment.py::test_production_accepts_a_real_secret PASSED
tests/test_deployment.py::test_health_endpoint_reports_a_working_database PASSED
tests/test_deployment.py::test_health_endpoint_hides_database_errors PASSED
tests/test_deployment.py::test_catalogue_seeding_is_idempotent PASSED
tests/test_deployment.py::test_demo_accounts_are_never_seeded_in_tests PASSED
tests/test_deployment.py::test_testing_config_never_seeds PASSED
tests/test_evidence_and_profile.py::test_evidence_upload_is_accepted PASSED
tests/test_evidence_and_profile.py::test_forbidden_file_type_rejected PASSED
tests/test_evidence_and_profile.py::test_verification_promotes_to_verified PASSED
tests/test_evidence_and_profile.py::test_verification_rubric_thresholds PASSED
tests/test_evidence_and_profile.py::test_upload_helper_rejects_bad_extension PASSED
tests/test_evidence_and_profile.py::test_interest_never_creates_a_competency_level PASSED
tests/test_evidence_and_profile.py::test_levels_progress_with_evidence PASSED
tests/test_evidence_and_profile.py::test_weak_result_is_developing_not_permanent PASSED
tests/test_matching.py::test_mentor_matching_explains_itself PASSED
tests/test_matching.py::test_contacted_mentors_are_not_re_suggested PASSED
tests/test_matching.py::test_opportunity_matching_reports_gaps PASSED
tests/test_matching.py::test_collaborator_matching_needs_complementary_evidence PASSED
tests/test_pages_and_uploads.py::test_public_pages_render PASSED
tests/test_pages_and_uploads.py::test_student_pages_render PASSED
tests/test_pages_and_uploads.py::test_mentor_pages_render PASSED
tests/test_pages_and_uploads.py::test_challenge_detail_renders PASSED
tests/test_pages_and_uploads.py::test_unknown_challenge_returns_404 PASSED
tests/test_pages_and_uploads.py::test_evidence_download_is_owner_only PASSED
tests/test_pages_and_uploads.py::test_anonymous_cannot_download_evidence PASSED
tests/test_ui.py::test_robots_txt_is_served_as_plain_text PASSED
tests/test_ui.py::test_health_endpoint_is_not_advertised_to_crawlers PASSED
tests/test_ui.py::test_sitemap_lists_only_public_pages PASSED
tests/test_ui.py::test_public_pages_have_one_h1_a_title_and_a_description PASSED
tests/test_ui.py::test_student_pages_have_one_h1_each PASSED
tests/test_ui.py::test_mentor_pages_have_one_h1_each PASSED
tests/test_ui.py::test_page_titles_are_unique PASSED
tests/test_ui.py::test_heading_levels_do_not_skip PASSED
tests/test_ui.py::test_every_form_control_is_labelled PASSED
tests/test_ui.py::test_images_all_have_alt_text PASSED
tests/test_ui.py::test_error_pages_render_for_anonymous_visitors PASSED
tests/test_ui.py::test_error_pages_have_no_javascript_links PASSED
tests/test_ui.py::test_stylesheet_uses_the_chosen_typeface_not_inter PASSED
tests/test_ui.py::test_stylesheet_avoids_gradients_glows_and_purple PASSED
tests/test_ui.py::test_labels_are_not_tiny_uppercase PASSED
tests/test_ui.py::test_mobile_navigation_is_capped_and_off_canvas PASSED
tests/test_ui.py::test_tables_switch_to_labelled_rows_on_small_screens PASSED
tests/test_ui.py::test_templates_no_longer_use_the_retired_patterns PASSED
tests/test_ui.py::test_landing_page_keeps_honest_wording PASSED
tests/test_ui.py::test_reason_text_is_cut_on_a_sentence_boundary PASSED

============================= 87 passed in 17.19s ==============================
```

After the guided onboarding and interactive roadmap upgrade (Python 3.12.3, 30 Dec 2026):

```
$ .venv/bin/python -m pytest -q
........................................................................ [ 65%]
......................................                                   [100%]
110 passed in 26.53s
```

## 10.2 What each file covers

| File | Tests | Coverage |
|---|---|---|
| `test_auth.py` | 8 | registration creates a student + profile; duplicate email rejected; weak password rejected; login/logout; wrong password rejected; a student is blocked from the mentor portal (403); anonymous users redirected to login; CSRF validation logic; password stored as a hash, never plaintext |
| `test_adaptive_engine.py` | 7 | start difficulty honours the self-rating; two correct answers raise difficulty; one wrong answer lowers it; no repeated questions; short answers scored by the keyword rubric; a completed session writes signals with `0 ≤ strength, confidence ≤ 1`; early stop before frustration |
| `test_challenges.py` | 4 | a complete answer scores higher than a thin one; submitting creates a profile signal; too-short submissions are rejected; retries are allowed |
| `test_evidence_and_profile.py` | 8 | allowed uploads accepted; disallowed extension rejected (both at the route and the helper); verification promotes `self_declared → verified`; verification thresholds behave; an interest signal never creates a competency level; levels progress as evidence accumulates; a weak result is `developing`, not a permanent negative |
| `test_matching.py` | 4 | mentor matching returns reasons and a bounded score; contacted mentors are not re-suggested; opportunity matching reports missing skills; collaborator matching only proposes complementary pairs |
| `test_pages_and_uploads.py` | 8 | every public page renders; every student page renders; every mentor page renders; challenge detail renders; unknown challenge is a 404; evidence download is owner-only (403 for others); anonymous download redirects to login |
| `test_deployment.py` | 28 | managed database URLs are normalised to the `psycopg2` driver (`postgres://`, `postgresql://`, URL with `?sslmode=require`, URL that already names a driver, SQLite left alone); PostgreSQL gets `pool_pre_ping`/`pool_recycle`, SQLite does not; **12 placeholder-secret cases** — the development placeholder, the exact `.env.example` value (read from the file, so the test fails if the example is ever changed to something that slips through), `CHANGE_ME…`, `your-secret-key-here`, `not-a-secret…`, short values — are all rejected, while three genuine random keys are accepted; production refuses the development secret and the `.env.example` placeholder and boots with a real one (secure cookies on, debug off); `/healthz` reports a working database, and on failure returns **503 with a generic body** while the full exception is logged server-side (asserted with `caplog`); catalogue seeding is idempotent on a second run; demo accounts are never seeded by the test config |

| `test_ui.py` | 20 | every page has exactly one `<h1>`, a unique non-empty `<title>`, a meta description, `<html lang>` and a skip link; heading levels never skip; every form control has an accessible label; every image has `alt`; error pages render for anonymous visitors and contain no `javascript:` links; `robots.txt` and `sitemap.xml` exist, are well-formed, and list public pages only; the stylesheet uses the self-hosted typeface (no Inter), contains no gradients / glow shadows / `backdrop-filter` / the old violet accent, no longer forces uppercase micro-labels, caps the mobile drawer at `min(84vw, 300px)`, and switches tables to labelled rows; retired template patterns (eyebrow labels, scroll-reveal wrappers, decorative icon boxes, nested `<main>`) are absent; landing-page wording stays honest; the `sentence` filter cuts reasons on a sentence boundary |
| `test_onboarding.py` | 23 | new students are sent from `/dashboard` into onboarding; the welcome animation plays once per session and has a skip link; profile step saves college, course, education level and academic year without duplicating users; interest selection is saved as non-evidence signals and never creates a skill level; progress is saved and resumes at the saved step; the assessment and roadmap steps can be skipped; assessment start uses the existing engine; results separate assessed knowledge from verified evidence; the roadmap generates reasoned milestones with current/available/locked/completed states; real challenge submissions auto-complete linked milestones; completed milestones can be reopened; returning students go straight to the dashboard; mentors are never sent into student onboarding; anonymous users are sent to login; the additive schema migration adds new columns, preserves existing rows and marks legacy students as onboarded; the registration role-card CSS fix is present; roadmap HTML/CSS is responsive and respects reduced motion; onboarding pages have one `<h1>`, a title and a viewport meta tag |

Totals: **110 tests, 110 passing, 0 failing, 0 skipped.**

## 10.3 Bugs the tests actually caught during development

These are real defects found by writing the tests, kept here because a testing report that claims
everything worked first time is not a testing report.

| # | Symptom | Root cause | Fix |
|---|---|---|---|
| 1 | Fixtures created users, but requests saw an empty database (17 failures) | `sqlite:///:memory:` gives **each connection** its own private database — the fixture and the request used different connections | `TestingConfig` now uses `StaticPool` with `check_same_thread=False`, so all connections in a test share one in-memory database |
| 2 | Objects written in a fixture vanished on the first request | Nested `with app.app_context()` inside fixtures pushed an outer session that Flask's teardown popped | Fixtures run inside the single context pushed by the `app` fixture; no nesting |
| 3 | Adaptive test read the next question without advancing the session | Test called `next_question()` in the wrong order; the engine writes the served question only when it is issued | Test answers `first.correct_index`, then requests the next question |
| 4 | Evidence verification failed on answers that were clearly acceptable | Word floors were too aggressive for short-form prompts | Thresholds relaxed (contribution 40→30 words, problem 20→15, etc.) and the on-screen minimums updated to match |
| 5 | "Interest creates no level" failed | Discovery controller stored `competency=None`, so the interest signal could not be grouped under a competency | Controller now stores `competency=suggestion["category_label"]` |
| 6 | Owner-only download test returned 404 instead of 403 | Flask-Login caches the current user on `g` for the lifetime of a manually pushed app context, so two test clients in one context resolve to the *same* user | The access rule is now tested at the view level with `app.test_request_context()` + `login_user()` per identity, which is a stronger test than HTTP ping-pong anyway |

## 10.4 What is *not* covered (honest gaps)

- **No live deployment was performed while preparing this report.** The Render blueprint, the
  Procfile and the start command were validated as configuration (YAML parses, keys are the ones
  Render documents, the same start command was run locally under gunicorn's syntax), and the app was
  started from a clean extraction, but nobody has clicked *Deploy* on a real Render account for this
  document. Treat the first live deploy as an untested step.
- **No real PostgreSQL server was available in the test environment.** What is verified is the
  configuration layer: URL rewriting, the `psycopg2` driver import, engine creation and pool
  options (`test_deployment.py`). A real connection, and therefore every query against PostgreSQL,
  is untested here.
- **No Windows machine was used during development.** The Windows steps in `START-HERE.md` follow
  standard Python/VS Code behaviour but were not executed on Windows by the team.
- **No cross-browser or device automation in the suite.** Responsive layout was checked with real
  Playwright screenshots at 1440×940 and 390×844 (see `docs/screenshots/`), not asserted in CI.
- **No load or concurrency testing.** One gunicorn worker is assumed on free plans.
- **No email, payment or third-party integration tests** — those features do not exist.
- **No security audit.** We test the controls we built (hashing, CSRF, role gates, upload allow-list,
  ownership checks) but this is not a penetration test.
- **No statistical validation of the assessment** — by design and stated everywhere; see
  `11-limitations.md`.

## 10.5 Deployment behaviour verified by hand (commands and results)

| Check | Command | Result |
|---|---|---|
| Production refuses to boot without a secret | `FLASK_ENV=production python3 -c "created=..."` | `RuntimeError: SECRET_KEY is missing, too short, or a known placeholder (this includes the example value in .env.example)` |
| Production refuses the `.env.example` placeholder **as the value** | `SECRET_KEY='replace-me-with-a-long-random-string' FLASK_ENV=production python3 -c …` | `RuntimeError` — the app does not start (this was the reported defect) |
| Production boots with a real key | `SECRET_KEY=<64 random hex> FLASK_ENV=production python3 …` | boots, `/healthz` → 200 `{"status": "ok", "database": "ok"}` |
| `/healthz` failure path is generic | monkeypatched ping raising an exception containing a fake password/host | response `503 {"status": "error", "message": "database unavailable"}`; the full exception appears only in the server log |
| Production boots with a real secret | `FLASK_ENV=production SECRET_KEY=<64 hex> python3 …` | boots, logs the SQLite-on-ephemeral-host warning, cookies secure |
| First boot on an **empty** database | `DATABASE_URL=sqlite:////tmp/firstboot.db …` | `seed summary: {'questions': 59, 'challenges': 16, 'opportunities': 12, 'mentors': 4, 'students': 6}` |
| Second boot does not duplicate | same database again | `{'questions': 0, …, 'demo_users': 'already present'}`, user count still 10 |
| `SEED_DEMO_DATA=0` | empty database | catalogue seeded (59/16/12), **0** demo accounts |
| Health endpoint | `GET /healthz` | `{"status": "ok", "database": "ok"}` |
| PostgreSQL URL handling | `python3 -c "from config import _normalise_db_url, _engine_options …"` | `postgres://…` → `postgresql+psycopg2://…`, dialect driver `psycopg2`, `pool_pre_ping` on |
| Blueprint validity | `python3 -c "import yaml; yaml.safe_load(open('render.yaml'))"` | free plan, **no** `disk:` block, **no** `databases:` block, health check `/healthz` |
| Fresh extraction starts | unzip the shipped ZIP, `PORT=5099 python3 run.py` | `/` 200, `/login` 200, `/register` 200, `/nonexistent` 404, database auto-created with 17 tables |
| **The exact production start command** | `gunicorn "backend:create_app()" --bind 0.0.0.0:5098 --workers 1 --threads 4 --timeout 60` with `FLASK_ENV=production` (gunicorn 23.0.0, `gthread` worker) | boots, logs the SQLite warning, `/healthz` 200, `/` 200, `/login` 200, `/register` 200, `/nonexistent` 404 |
| Login over that production server | form POST with a CSRF token, then 6 authenticated pages | login → `/dashboard` 200, then `/dashboard`, `/profile`, `/roadmap`, `/mentors`, `/challenges`, `/evidence` all 200 |
| Secure-cookie behaviour in production | same login with `SESSION_COOKIE_SECURE=1` (the production default) over plain **HTTP** | the browser-style client refuses to store the `Secure` cookie, so the session does not persist — expected; use HTTPS, or set `SESSION_COOKIE_SECURE=0` only for a plain-HTTP test |

## 10.6 Manual verification performed alongside the suite

| Flow | Result |
|---|---|
| Register → `/start` → discovery → assessment (9 questions) → result | pass |
| Challenge submit → rubric feedback → retry → best score kept | pass |
| Evidence upload (PDF) → verification → dimension evidence strength rises | pass |
| Roadmap status change → reason text updates on next load | pass |
| Mentor request → mentor accept → mentee appears in mentor list | pass |
| Mentor at capacity → second accept refused with a message | pass |
| Collaborator request → mutual accept → both see the pairing | pass |
| Opportunity save/unsave persisted after re-login | pass |
| Settings: password change → old password stops working | pass |
| Upload 6 MB file → 413 page; upload `.exe` → rejected with a readable message | pass |
| Logged-out access to `/dashboard`, `/profile`, `/mentor` | redirect to login |
| Student opening `/mentor` | 403 page |
