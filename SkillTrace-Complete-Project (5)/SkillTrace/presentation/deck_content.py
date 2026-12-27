"""Single source of truth for the 12-slide SkillTrace deck.

Used by build_deck.py (PPTX) and build_pdf.py (PDF), so the two exports can never
drift apart. Edit the text here, then re-run both scripts.
"""

TEAM_PLACEHOLDER = "[Member 1] · [Member 2] · [Member 3] · [Member 4] · [Member 5]"
REPO_PLACEHOLDER = "[github.com/<your-username>/skilltrace — fill in]"
LIVE_PLACEHOLDER = "[<your-app>.onrender.com — fill in]"

SLIDES = [
    {
        "kind": "title",
        "eyebrow": "KG HACKFORGE · PROBLEM STATEMENT 9",
        "title": "SkillTrace",
        "tagline": "Discover. Develop. Connect.",
        "body": [
            "An evidence-backed skill profile for the abilities that never reach a marksheet —",
            "and a route from that profile to a mentor and an opportunity.",
        ],
        "meta": ["Team: " + TEAM_PLACEHOLDER, "Working prototype · Flask + 67 passing tests"],
        "note": "The Skill Nobody Sees: Discovering Hidden Student Potential",
    },
    {
        "kind": "content",
        "eyebrow": "THE PROBLEM",
        "title": "Students have skills the system cannot see",
        "quote": "\u201cMany students possess practical skills through personal projects, competitions, "
                 "self-learning and problem-solving activities, but these abilities are not always "
                 "reflected in their academic marks or resumes.\u201d  — Problem Statement 9",
        "bullets": [
            ("Marks aggregate everything into one number", "the information needed to spot a hidden strength is destroyed by the averaging"),
            ("Practical work has nowhere to live", "a working repository, a competition, a workshop — no record, no rubric, no reader"),
            ("Self-report fails in both directions", "confident students over-claim, quiet students under-claim"),
            ("Interests are confused with competence", "\u201cI am interested in design\u201d is not \u201cI have designed something that works\u201d"),
        ],
        "kpis": [
            ("63%", "of employers call skills gaps their biggest barrier (WEF, Future of Jobs 2025)"),
            ("48%", "of employers now use skills assessments in hiring — ahead of degree requirements"),
            ("NEP 2020", "already mandates a 360\u00b0, multidimensional progress card (para 4.35)"),
        ],
        "note": "Sources: WEF Future of Jobs Report 2025 · National Education Policy 2020, para 4.35",
    },
    {
        "kind": "compare",
        "eyebrow": "EXISTING SYSTEMS",
        "title": "Today\u2019s tools each record one slice of a student \u2014 in a silo",
        "columns": [
            ("Result portals & LMS", "Marks and attendance", "Records only what the exam asked; project work has no field"),
            ("LeetCode / HackerRank", "Solved counts, contest rating", "Coding only; public ratings are relative and cumulative"),
            ("GitHub portfolios", "Code and commit history", "Not assessed by default: no rubric, no reviewer"),
            ("Coursera / NPTEL", "Completion certificates", "Records completion; competence is not verified"),
            ("LinkedIn", "Self-declared skills, endorsements", "Self-report by default; verification needs a separate assessment"),
            ("Job portals", "Applications, resumes", "Often screens on CGPA and branch; the resume stays the filter"),
        ],
        "conclusion": "Gap: no tool combines practical evidence, an explained profile and a concrete next "
                      "action that the student owns.",
        "note": "None of these ships, by default, an \u201cinsufficient evidence yet\u201d state or a reason list for a recommendation.",
    },
    {
        "kind": "four",
        "eyebrow": "PROPOSED SYSTEM",
        "title": "One profile, four ways in",
        "lead": "Every claim in the profile must be traceable to something the student actually did — and every "
                "claim must be able to say how sure we are, or say that we are not sure yet.",
        "cards": [
            ("Exploration-first", "/discover", "Short questionnaire about what they enjoy and have tried. Stores interests only — never a skill level."),
            ("Assessment-first", "/assess", "Rule-based adaptive session across three difficulty levels, ending in a competency breakdown."),
            ("Evidence-first", "/evidence/new", "Upload the thing they already built, describe their own contribution, get it verified against a rubric."),
            ("Combined — recommended", "/start", "Guided order: discover \u2192 assess \u2192 attempt a challenge \u2192 upload an artefact \u2192 roadmap \u2192 mentor."),
        ],
        "note": "Switchable at any time. All four write into the same six-dimension profile.",
    },
    {
        "kind": "image-right",
        "eyebrow": "THE PROFILE",
        "title": "Six dimensions, four honest levels",
        "bullets": [
            ("Dimensions", "technical · problem solving · communication · creative · research · practical execution"),
            ("\u201cInsufficient evidence\u201d is a real state", "shown when total confidence < 0.7 — not a guess, not a zero"),
            ("Demonstrated needs repetition", "score \u2265 0.65 and confidence \u2265 1.2; one lucky artefact cannot buy a level"),
            ("Evidence strength per dimension", "0\u20131, plus artefact count and competency rows"),
            ("Interests stay separate", "stored with is_evidence = false, so they can never raise a level"),
        ],
        "image": "../docs/screenshots/04-skill-profile.png",
        "caption": "Student profile, seeded demo data",
        "note": "No \u201cweak\u201d, \u201cfail\u201d or permanent negative label exists anywhere in the product.",
    },
    {
        "kind": "image-right",
        "eyebrow": "ADAPTIVE ASSESSMENT",
        "title": "Adaptive, rule-based, and published",
        "bullets": [
            ("R1 start level", "from a self-rating: exploring \u2192 Foundation, comfortable/confident \u2192 Intermediate, never Advanced"),
            ("R2 / R3 difficulty", "two correct in a row raise it; one wrong answer lowers it and resets the streak"),
            ("R4 / R5 selection", "target the least-covered competency, never repeat a question"),
            ("R6 length", "9 questions, or stop early after 5+ if the last three were wrong"),
            ("R7 result", "difficulty-weighted signals + a per-competency breakdown"),
        ],
        "image": "../docs/diagrams/adaptive-assessment-flowchart.png",
        "caption": "backend/services/assessment_engine.py · pseudocode in docs/07",
        "banner": "Disclosed on the result screen: rule-based adaptive question selection — NOT a statistically "
                  "validated CAT. 59 team-authored items, no calibration.",
        "note": "",
    },
    {
        "kind": "image-right",
        "eyebrow": "PRACTICAL WORK",
        "title": "The rubric is visible before the student starts",
        "bullets": [
            ("16 challenges", "across the six dimensions, three difficulty levels"),
            ("Transparent scoring", "weighted criteria, keyword expectations and word floors — deterministic and unit-tested"),
            ("Feedback, not a verdict", "per-criterion award, matched keywords, and a concrete next activity"),
            ("Retries allowed", "the best verified attempt counts — practice is not punished"),
            ("Evidence verification", "a contribution rubric moves an artefact from self_declared to verified, with the reason shown"),
        ],
        "image": "../docs/screenshots/09-challenge-rubric.png",
        "caption": "Challenge detail with rubric",
        "banner": "No AI grades the work. The scoring rule is readable, testable and copyable — and the docs say it can be gamed.",
        "note": "",
    },
    {
        "kind": "image-right",
        "eyebrow": "CONNECT",
        "title": "From gaps to a mentor, and to an opportunity",
        "bullets": [
            ("Roadmap with a WHY", "each item cites the live profile state that produced it and links to the action that closes it"),
            ("Mentor matching", "gap weight \u00d7 coverage, +45 for a specific competency, capped at 97%; already-contacted mentors are excluded"),
            ("Consent protocol", "request \u2192 accept/decline (capacity enforced) \u2192 mentee view; no request means no access"),
            ("Opportunity fit", "\u201cyou meet 3 of 5 required skills\u201d — and the missing ones link to the roadmap item that closes them"),
            ("Complementary collaborators", "matched to cover each other's thin areas; mutual acceptance, no public weakness labels"),
        ],
        "image": "../docs/screenshots/11-mentor-matching.png",
        "caption": "Mentor matching with reasons and \u201cCovers 2 of your 3 growth areas\u201d",
        "note": "Mentors and opportunities shipped with the prototype are labelled demonstration data — no placement is promised.",
    },
    {
        "kind": "image-full",
        "eyebrow": "ARCHITECTURE",
        "title": "A boring, readable stack on purpose",
        "image": "../docs/diagrams/system-architecture.png",
        "bullets": [
            ("Flask 3 · application factory · 14 blueprints", "routes \u2192 controllers \u2192 services \u2192 models, no shortcuts between layers"),
            ("SQLAlchemy · 17 tables", "SQLite locally, PostgreSQL in production via DATABASE_URL"),
            ("Jinja + 891 lines of hand-written CSS", "no framework theme, no CDN, no build step; radar chart is server-rendered SVG"),
            ("67 pytest tests", "auth, adaptive rules, rubrics, verification, matching, uploads, access control, secret guard, health check"),
        ],
        "note": "gunicorn \"backend:create_app()\" · render.yaml targets a Render FREE instance (no disk, no shell) · paid disk, Railway volume or PythonAnywhere for persistence.",
    },
    {
        "kind": "gallery",
        "eyebrow": "DEMO",
        "title": "It runs — here is the walkthrough",
        "images": [
            ("../docs/screenshots/01-landing-page.png", "Landing"),
            ("../docs/screenshots/03-student-dashboard.png", "Student dashboard"),
            ("../docs/screenshots/07-assessment-result.png", "Assessment result"),
            ("../docs/screenshots/14-growth-roadmap.png", "Growth roadmap"),
            ("../docs/screenshots/15-mentor-dashboard.png", "Mentor dashboard"),
            ("../docs/screenshots/17-mobile-dashboard.png", "Mobile (390 px)"),
        ],
        "creds": "Demo accounts (password Demo@1234): aditi@skilltrace.demo (student) · meera@skilltrace.demo (mentor)",
        "note": "18 real screenshots in docs/screenshots/ · every flow in docs/05 verified on the running app.",
    },
    {
        "kind": "two-col",
        "eyebrow": "IMPACT & NEXT",
        "title": "Who it helps, what is honest, what comes next",
        "left_title": "Impact",
        "left": [
            ("Students", "a portable, explained record of demonstrated ability — owned by them"),
            ("Mentors", "requests land already targeted, with the evidence they need and consent they gave"),
            ("Colleges", "cohort visibility of which competencies are thin, before placement season"),
            ("Employers", "signal about demonstrated skill instead of a CGPA filter"),
        ],
        "right_title": "Limitations we state ourselves",
        "right": [
            ("Not psychometrically valid", "59 uncalibrated items, rule-based adaptation, no reliability statistics"),
            ("Not AI", "keyword rubric scoring; gameable by design of the method"),
            ("Demo data", "4 mentors and 12 opportunities are labelled demonstration records"),
            ("Not production-hardened", "no email, SSO, migrations or audit · a free host has no persistent disk, so data resets"),
        ],
        "footer_strip": "Next: item calibration with real response data · human review queue for evidence · portfolio PDF export · "
                        "faculty cohort dashboard · vetted employer accounts · Open Badges export",
        "note": "",
    },
    {
        "kind": "closing",
        "eyebrow": "THANK YOU",
        "title": "SkillTrace",
        "tagline": "Discover. Develop. Connect.",
        "links": [
            ("Repository", REPO_PLACEHOLDER),
            ("Live demo", LIVE_PLACEHOLDER),
            ("Presentation", "presentation/SkillTrace-Pitch.pdf"),
        ],
        "team_title": "Team & contributions",
        "team": TEAM_PLACEHOLDER + " — split in docs/team-contributions.md",
        "ai_title": "AI tools used",
        "ai": "Declared in docs/ai-usage-declaration.md. No AI service runs inside the application: the "
              "assessment is rule-based and scoring is a keyword rubric.",
        "note": "docs/ (12 documents) · docs/diagrams/ (4 diagrams) · tests/ (67 passing) · START-HERE.md",
    },
]
