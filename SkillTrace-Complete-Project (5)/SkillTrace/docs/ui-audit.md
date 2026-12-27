# SkillTrace — interface audit, redesign and responsive work

This document records the audit behind the interface refresh: what was inspected, what was wrong,
what changed, and what was actually verified (with the commands used). It is written so a reviewer can
re-run the checks rather than take the claims on trust.

Scope: the deployed application at `https://skilltrace-dp79.onrender.com/`, its repository
(`https://github.com/ShanthanaP/SkillTracee`), and the matching source in this project.

---

## 1. What was inspected

**Live application.** The deployed stylesheet was fetched and compared with the workspace copy — both
were byte-identical (`37,756` bytes, same MD5), so the code audited here is the code that is deployed.
`/robots.txt` and `/sitemap.xml` returned **404** on the live site before this work.

**Every reachable page**, in three roles (anonymous, demo student `aditi@skilltrace.demo`, demo mentor
`meera@skilltrace.demo`), at five viewport widths (1440, 1024, 768, 390, 320 px) — 130 page/width
combinations per audit run:

| Area | Paths |
| --- | --- |
| Public | `/`, `/login`, `/register`, error pages (`/nonexistent-page`), `/robots.txt`, `/sitemap.xml` |
| Student | `/dashboard`, `/start`, `/discover`, `/discover` result, `/assess`, `/assess/session/<id>`, `/assess/result/<id>`, `/challenges`, `/challenges/<slug>`, `/evidence`, `/evidence/new`, `/evidence/<id>`, `/profile`, `/roadmap`, `/mentors`, `/mentors/<id>`, `/opportunities`, `/collaborators`, `/settings` |
| Mentor | `/mentor`, `/mentor/mentees`, `/mentor/mentees/<id>`, `/mentor/requests`, `/settings` |

**Codebase.** All 43 templates, the 891-line stylesheet, the vanilla JS, 15 route modules, 12 services,
the database models and both configs.

Two pages could not be exercised with live data: `/evidence/<id>` for a mentee awaiting verification
(the seeded queue was empty after the demo verification step) and `/mentors/<id>` for a mentor with no
declared competencies. Both templates were checked by rendering them directly; the flows themselves
are covered by the automated tests. This is the only inspection gap.

## 2. Issues found, by severity

**High — broken or inaccessible**

1. **Landing page rendered blank between sections.** Content used `.reveal { opacity: 0 }` and only
   became visible when `IntersectionObserver` fired. On a phone-sized viewport the hero stayed visible
   while everything below it was empty white space; with JavaScript disabled or blocked, the page had
   no content at all.
2. **Error pages rendered no content for signed-out visitors.** The templates filled
   `{% block content %}`, which only exists in the signed-in branch of `base.html`, so an anonymous
   404 showed a header, a footer and nothing between them — no `<h1>`, no message, no way back.
3. **Horizontal overflow on every authenticated page at ≤768 px** (+88 px). The off-canvas sidebar
   leaked into layout width, so the whole app could be dragged sideways on a phone.
4. **Overflow at 320 px** on `/settings` (+81 px), `/opportunities` (+25), `/collaborators` (+25),
   `/mentor` (+24) and `/challenges` (+5).
5. **Level badges were clipped** in the dashboard skill list at 1024 px — "Insufficient e…" was cut off
   by the card edge (+77 px of overflow).
6. **A form field with no label** on `/mentor/requests` (the optional note box relied on a
   placeholder).
7. **Nested `<main>` elements** on both auth pages (the page wrapped a `<main>` inside the layout's
   `<main>`).

**Medium — usability and design**

8. 125 rows had touch targets under 40 px; navigation links, icon buttons and table cells were the
   worst offenders.
9. The mobile drawer was 270 px wide on a 320 px screen — 84 % of the viewport, with no scrim.
10. Tables had no mobile layout: rubric and result tables were pushed off-screen.
11. Design vocabulary read as generated: gradient brand mark, gradient meters and navigation, radial
   glows behind the hero, `drop-shadow` on the radar chart, pill-shaped buttons and badges, decorative
   icon tiles on every feature and list row, and a pastel palette that included violet.
12. 25+ distinct tiny uppercase labels (`.eyebrow`, `.stat-label`, `.def-title`, `.opp-type`,
   `.source-pill`, `.match-score small`) at 11–12 px.
13. Inter was the first font in the stack with an OS-dependent serif fallback for headings, so the
   product looked different on every machine.

**Low — content and polish**

14. The dashboard had nine blocks, including "Recent activity" that showed "Signed in" four times, a
    profile-depth ring duplicating the numbers beside it, and a radar chart duplicating the bars.
15. Copy was long and repetitive: three CTAs for the same action on the landing page, four-paragraph
    ledes, and a self-attributed quotation ("SkillTrace design principle") on the sign-in page.
16. Truncated reasons ended mid-word ("…fresh evidence in that…") on the dashboard and opportunity
    cards.
17. A grammar bug in the dashboard summary ("1 of them are demonstrated").
18. `/discover` result screens displayed a hard-coded "18 %" confidence bar for interests — a number
    with no basis in the scoring model.
19. No `robots.txt`, no `sitemap.xml`, no canonical link, no Open Graph tags.
20. Redundant `role="img"`-less SVG decoration, no `aria-current` styling distinction, flash messages
    outside any live region, and no skip link.

## 3. Design system changes

* **Typeface.** Inter removed. Public Sans (variable, latin subset, 26 KB WOFF2) is self-hosted in
  `frontend/public/fonts/` and loaded with `@font-face` — one family for UI and headings, no
  OS-dependent serif, no network request.
* **Surfaces.** No gradients, no glow shadows, no `backdrop-filter`, no gradient text. Navy `#122838`
  for navigation and public headers, warm paper `#f7f6f2` for the page, white cards with 1 px borders
  and a 1–2 px shadow.
* **Accent.** One green (`#0f7f63`) for primary actions and evidence-positive states; amber and brick
  only for status. The violet accent and the pastel dimension palette are gone — the six dimensions
  now use muted, distinguishable tones.
* **Shape.** Radii cut to 4–8 px, so buttons, badges, tags and inputs no longer read as pills.
* **Type scale.** Body 16 px/1.55, `h1` up to 1.95 rem, `h2` 1.25 rem, `h3` 1.06 rem, secondary text
  15 px, metadata 13 px. Letter-spacing reserved for the brand wordmark.
* **Labels.** All uppercase micro-labels removed. Section labels are sentence case at 12–13 px with
  medium weight; the decorative rule before each label is gone.
* **Icons.** Decorative icon tiles (`feature-icon`, `list-icon`, empty-state icons) removed. The only
  icons left are in navigation, buttons that perform an action, and status callouts.
* **Motion.** The scroll-reveal system, the page-entry animation, the meter growth animation and the
  flash slide-in are gone. What remains is a 200 ms drawer transition, a 120 ms hover state and the
  meter width transition — all disabled under `prefers-reduced-motion`.
* **Cards.** Cards are information containers: a title, the data, one action. Feature cards use a
  2-line description instead of an icon and a paragraph.

## 4. Content changes

* Landing page rewritten: one paragraph explaining what the product does, a four-step "How it works",
  three "What you get" items and an explicit "What this prototype does not claim" section. Removed: the
  4-stat strip, six icon feature cards, the pull-quote, the demo-account grid and two of the three
  duplicate calls to action.
* Dashboard rebuilt around the next action: four figures in one strip, the recommended challenge, three
  next steps, the skill profile, then mentors and opportunities. Removed: the "Recent activity" card,
  the duplicate progress ring, the radar chart (it lives on the profile page) and the greeting
  headline, which was replaced by "Aditi's dashboard".
* The profile page keeps every dimension but moves competencies behind a "see more" disclosure, and
  merges the strength/growth lists into one "Where to put effort next" card.
* Long ledes trimmed on challenges, opportunities, collaborators, mentors, roadmap, discover and
  assessment pages.
* Removed the sign-in page's self-attributed quotation; the aside now states three facts about the
  product.
* Removed the invented "18 %" interest-confidence bar; the sentence now says an interest is not
  evidence.
* Reasons are cut on sentence boundaries by a `sentence` template filter.
* Fixed "1 of them are demonstrated" → "1 at demonstrated level".
* Copy is explicit that the assessment is rule-based, not machine learning; sample mentors, students
  and opportunities stay labelled as demonstration data.

## 5. Responsive changes

| Width | Behaviour |
| --- | --- |
| 1440 / 1024 | Two-column layouts (content + side rail), four-up stat strip, sidebar visible |
| 920 | Three- and four-column grids collapse to two; auth aside hides |
| 840 | Sidebar becomes an off-canvas drawer capped at `min(84vw, 300px)` with a scrim; public header collapses into a menu; tables become labelled rows; definition lists stack |
| 720 | Skill rows move the meter onto its own line; footer stacks |
| 560 | Page padding tightens; primary buttons go full width; form actions stack |
| 480 | Top bar drops the demo badge and context line, title truncates |
| 380 | Cards and badges tighten; the hero stats stack |

Verified: **0 horizontal-overflow rows across 130 page/width combinations**, no clipped labels, and no
element extending past the viewport (measured in-browser, not by eye).

## 6. Accessibility work

* Skip link as the first tab stop on every page.
* One `<h1>` per page; heading levels never skip (asserted by test).
* The 404/403/400/500 pages now render real content, a heading and routes back, for both anonymous and
  signed-in visitors.
* Every form control has a visible label; the note field on `/mentor/requests` gained one. The single
  icon-only control (sign out) has an `aria-label`.
* `aria-current="page"` on the active navigation item; `aria-expanded`/`aria-label` toggled on both
  mobile menu buttons; the drawer closes on Escape, on scrim click and on navigation, and returns focus
  to the toggle.
* Flash messages are in an `aria-live="polite"` region and are dismissible by keyboard.
* Focus-visible rings: 3 px `#1b5e8f` with 2 px offset, applied to links, buttons, inputs, chips,
  radio cards and disclosures.
* Status is never conveyed by colour alone — every level badge, band and evidence state has a word.
* Contrast was computed for the final palette: body text 15.2:1, secondary 7.3:1, metadata 5.0:1,
  links 7.1:1, button text 4.96:1, all badges 5.0–6.3:1, sidebar links 10.4:1, hero body 8.7:1, focus
  ring 6.9:1. Every pair meets WCAG AA.

## 7. Functionality fixes

* Anonymous error pages (issue 2) — real content now.
* `robots.txt` and `sitemap.xml` added as a small blueprint (`backend/routes/seo.py`); the sitemap lists
  public pages only, and robots disallows the signed-in areas and `/healthz`.
* Sentence-safe truncation (`sentence` filter).
* Removed the fabricated confidence figure on the discover result.
* Fixed the duplicated `<main>` landmark on the auth pages.
* Mobile drawer rebuilt (scrim element, focus handling, width cap).
* Tables: `data-label` attributes added to the rubric and assessment-result tables so the stacked mobile
  layout is readable.
* No scoring, authentication, matching or storage logic was changed.

## 8. Verification actually performed

```bash
# test suite (87 tests)
python3 -m pytest -q                        # 87 passed in 15.92s

# objective UI audit: 130 page/width combinations
python3 audit/audit.py http://127.0.0.1:5050 audit/final --label final

# end-to-end functional walkthrough in a real browser
python3 audit/flow_check.py                 # 14/14 checks passed
```

* **Audit result:** 0 horizontal-overflow rows, 0 pages without exactly one `<h1>`, 0 unlabelled form
  fields, 0 images without `alt`, 0 remaining uppercase micro-labels. 52 rows still contain a target
  under 40 px — all of them inline text links inside sentences (e.g. "the sign-in page"), which
  WCAG 2.5.8 exempts; every button, nav item, input and select is at least 40 px.
* **Functional walkthrough (14/14):** registration, inline validation on a wrong password, profile
  edit, adaptive assessment through to the result screen, challenge submission and scoring, evidence
  upload, mentor request, opportunity shortlist toggle, collaborators page, logout, redirect of an
  anonymous visitor from a protected page, mobile drawer (opens, capped width, Escape closes), and the
  skip link as first tab stop.
* **Screenshots:** all 18 in `docs/screenshots/` were recaptured against the redesigned interface, so
  the presentation and the documentation show the current UI.

### Not verified (stated plainly)

* No physical phone or tablet was used — widths were simulated in Chromium at 320/390/768/1024/1440 px.
* No screen-reader session (NVDA/JAWS/VoiceOver) was run; accessibility was checked structurally
  (markup, labels, focus order, contrast maths) and by keyboard, not by ear.
* Browser coverage is Chromium only; Firefox and Safari were not tested.
* The audit ran against the local instance; the live deployment will show the new interface only after
  these changes are pushed and Render redeploys.
