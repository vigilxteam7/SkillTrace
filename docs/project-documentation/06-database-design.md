# 6. Database Design

![ER diagram](../diagrams/database-er-diagram.svg)

*(PNG: `docs/diagrams/database-er-diagram.png` · full DDL: `database/schema.sql`.)*

## 6.1 Overview

17 tables, SQLAlchemy models in `backend/models/`. SQLite in development, PostgreSQL in production
(the models use no SQLite-specific types). Every table that stores learner work carries `user_id`
with cascade delete, so deleting an account cannot leave orphaned evidence.

## 6.2 Table groups

### Identity
| Table | Purpose | Key columns |
|---|---|---|
| `users` | one row per account | `email` unique, `password_hash`, `role` (student/mentor), `is_demo` |
| `student_profiles` | 1:1 with a student | `education_stage`, `institution`, `interests` JSON, `goal_summary` |
| `mentor_profiles` | 1:1 with a mentor | `professional_role`, `expertise` JSON, `can_guide` JSON, `availability`, `max_mentees` |

### Assessment
| Table | Purpose | Key columns |
|---|---|---|
| `questions` | the 59-item bank | `category`, `dimension`, `competency`, `difficulty` 1–3, `qtype`, `options` JSON, `expected_keywords` JSON |
| `assessment_sessions` | live session state | `difficulty` (current), `served_ids` JSON (no repeats), `status`, `result` JSON |
| `assessment_responses` | one row per answer | `session_id`, `question_id`, `awarded` 0–1, `is_correct`, `matched_keywords` JSON |

### Practical work
| Table | Purpose | Key columns |
|---|---|---|
| `challenges` | challenge definitions | `slug` unique, `dimension`, `rubric` JSON (weighted criteria + keywords), `next_activity` |
| `challenge_submissions` | attempts (retries allowed) | `score` 0–100, `rubric_result` JSON, `feedback` |
| `evidence` | artefacts + verification | `dimension`, `competency`, `file`/`url`, `contribution`, `verification_status`, `verification_score` |

### The profile core
| Table | Purpose | Key columns |
|---|---|---|
| `skill_signals` | **every** claim in the profile | `dimension`, `competency`, `source`, `strength` 0–1, `confidence` 0–1, `is_evidence` |

`skill_signals` is the single write path into the profile. `profile_service.dimension_summaries`
aggregates them on read. `is_evidence = False` marks interest exploration: it is displayed under
"interests" and can never raise a level. This one boolean is the mechanism behind
*"interests are not competencies"*.

### Guidance
| Table | Purpose |
|---|---|
| `roadmap_items` | derived recommendations with a stored `reason` and student-set `status` |
| `mentor_requests` | request → accept/decline, with `focus_area`, `message`, `match_score`, `status` |
| `collaboration_requests` | complementary pairing with mutual acceptance |
| `opportunities` / `opportunity_saves` | demonstration catalogue + per-student saves |
| `discovery_responses` | exploration answers + suggested categories |
| `activities` | audit/feed rows for both dashboards |

## 6.3 Relationships

```
users 1─1 student_profiles
users 1─1 mentor_profiles
users 1─N assessment_sessions 1─N assessment_responses N─1 questions
users 1─N challenge_submissions N─1 challenges
users 1─N evidence
users 1─N skill_signals          ← written by sessions, submissions, evidence, discovery
users 1─N roadmap_items          (roadmap_items ─N:1 challenges, the action that closes the gap)
users 1─N mentor_requests (student_id, mentor_id → users)
users 1─N collaboration_requests (requester_id, recipient_id → users)
users 1─N opportunity_saves N─1 opportunities
users 1─N discovery_responses
users 1─N activities
```

## 6.4 Design decisions worth defending

1. **Signals, not scores.** We store granular signals with source, strength and confidence instead of
   a single `skill_score` per dimension. This is what makes "insufficient evidence" possible, allows
   re-weighting later without a migration of historic scores, and keeps every level auditable back to
   the artefact that caused it.
2. **Interests as a flag, not a table.** A boolean on `skill_signals` is enough to separate exploration
   from evidence, and it means the profile page renders one list per dimension with a clear split.
3. **Session state in the row.** `served_ids` and the current `difficulty` live on the session row, so
   the adaptive rules are stateless HTTP functions over persisted state — no server memory, survives
   restarts, and is trivially testable.
4. **Rubrics in JSON.** The challenge rubric is data, not code: criteria, weights, keywords and word
   floors. A teacher could add a challenge by editing one JSON file and re-seeding.
5. **Retries and best score.** `challenge_submissions` keeps every attempt; profile strength uses the
   best verified attempt. Practice is not penalised.
6. **demonstration flags.** `users.is_demo` and `opportunities.is_demonstration` make it impossible
   to mistake sample data for real partners in the UI, the export, or a demo.

## 6.5 Indexes and constraints

- Unique: `users.email`, `challenges.slug`.
- Foreign keys with `ondelete='CASCADE'` from every `user_id`-bearing table.
- Enumerated values are validated in Python (`level`, `status`, `role`, `source`) because the
  prototype must run on SQLite, which does not enforce `CHECK` constraints reliably across drivers.
- `MAX_CONTENT_LENGTH` (5 MB) protects the upload path before bytes reach the model layer.

## 6.6 Seeding and reset

On every start the app creates missing tables and seeds an empty database by itself, so a deployment
needs no shell command. The script below is the **local development** equivalent (it drops and rebuilds
your local file):

```bash
python -m backend.seed --reset     # drop, create, seed 10 demo users, 59 questions,
                                   # 16 challenges, 12 opportunities
```

Demo data lives in `database/sample-data/*.json` so the seed is reproducible and reviewable, and no
seeding script contains a real person's details.

## 6.7 Migration path

The prototype uses `db.create_all()` because a hackathon install must be one command. For a real
deployment we would add Flask-Migrate/Alembic; the signal-based schema was deliberately chosen so
that re-weighting rules later does **not** require rewriting stored learner scores — only the
aggregation changes.
