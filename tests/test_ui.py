"""Interface, accessibility and SEO regression tests.

These run against the Flask test client (no browser needed), so they are safe in
CI. They cover the problems found in the UI audit:

* every page has exactly one <h1> and a unique, non-empty <title>
* every page carries a meta description, <html lang> and a skip link
* anonymous visitors get real error pages (the 404 used to render an empty body)
* every form control has an accessible label
* every image has an alt attribute
* robots.txt and sitemap.xml exist and describe the app honestly
* the stylesheet stays on the restrained design system (no Inter, no gradients,
  no purple, no glow shadows) and ships a self-hosted typeface
* the template set no longer contains the patterns being retired
"""
from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TEMPLATES = PROJECT_ROOT / "frontend" / "src"
CSS = PROJECT_ROOT / "frontend" / "public" / "css" / "main.css"
FONT = PROJECT_ROOT / "frontend" / "public" / "fonts" / "public-sans-latin.woff2"


class PageScan(HTMLParser):
    """Collect the accessibility facts we care about from a rendered page."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.h1 = 0
        self.headings: list[int] = []
        self.titles: list[str] = []
        self.descriptions: list[str] = []
        self.lang = None
        self.skip_links = 0
        self.images_without_alt = 0
        self.unlabelled_fields = 0
        self._label_ids: set[str] = set()
        self._label_depth = 0
        self._in_label = 0
        self._current: str | None = None
        self._buffer: list[str] = []
        self._field_stack: list[dict] = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang")
        if tag == "title":
            self._current = "title"
        if tag == "meta" and a.get("name") == "description":
            self.descriptions.append(a.get("content", ""))
        if tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            level = int(tag[1])
            self.headings.append(level)
            if level == 1:
                self.h1 += 1
        if tag == "a" and "skip-link" in (a.get("class") or ""):
            self.skip_links += 1
        if tag == "img" and "alt" not in a:
            self.images_without_alt += 1
        if tag == "label":
            self._in_label += 1
            if a.get("for"):
                self._label_ids.add(a["for"])
        if tag in {"input", "select", "textarea"}:
            field_type = (a.get("type") or "").lower()
            if tag == "input" and field_type in {"hidden", "submit", "button", "reset", "image"}:
                return
            self._field_stack.append(
                {
                    "id": a.get("id"),
                    "aria": a.get("aria-label") or a.get("aria-labelledby"),
                    "in_label": self._in_label > 0,
                }
            )

    def handle_data(self, data):
        if self._current == "title":
            self._buffer.append(data)

    def handle_endtag(self, tag):
        if tag == "title":
            self.titles.append("".join(self._buffer).strip())
            self._buffer.clear()
            self._current = None
        if tag == "label":
            self._in_label = max(0, self._in_label - 1)
        if tag in {"input", "select", "textarea"} and self._field_stack:
            field = self._field_stack.pop()
            if field["aria"] or field["in_label"]:
                return
            if field["id"] and field["id"] in self._label_ids:
                return
            self.unlabelled_fields += 1


def scan(html: str) -> PageScan:
    parser = PageScan()
    parser.feed(html)
    return parser


# --------------------------------------------------------------- pages to scan

PUBLIC_PAGES = ["/", "/login", "/register", "/robots.txt", "/sitemap.xml"]
STUDENT_PAGES = [
    "/dashboard", "/start", "/discover", "/assess", "/challenges", "/evidence",
    "/evidence/new", "/profile", "/roadmap", "/mentors", "/opportunities",
    "/collaborators", "/settings",
]
MENTOR_PAGES = ["/mentor", "/mentor/mentees", "/mentor/requests", "/settings"]


@pytest.fixture()
def student_client(client):
    """A signed-in student created through the real registration flow.

    The test configuration deliberately does not seed demo data, so the tests
    create their own account and then check the pages with an empty profile —
    which is exactly the state a new user sees.
    """
    client.post(
        "/register",
        data={
            "name": "UI Test Student",
            "email": "ui.student@example.com",
            "password": "UiTestPassword1",
            "confirm_password": "UiTestPassword1",
            "role": "student",
            "education_stage": "Undergraduate, year 3",
            "interests": ["robotics", "coding"],
        },
        follow_redirects=True,
    )
    return client


@pytest.fixture()
def mentor_client(client):
    client.post(
        "/register",
        data={
            "name": "UI Test Mentor",
            "email": "ui.mentor@example.com",
            "password": "UiTestPassword1",
            "confirm_password": "UiTestPassword1",
            "role": "mentor",
            "professional_role": "Lecturer",
            "organisation": "Test College",
            "expertise": ["technical"],
        },
        follow_redirects=True,
    )
    return client


# ------------------------------------------------------------------- SEO files

def test_robots_txt_is_served_as_plain_text(client):
    response = client.get("/robots.txt")
    assert response.status_code == 200
    assert response.mimetype == "text/plain"
    body = response.get_data(as_text=True)
    assert "User-agent: *" in body
    assert "Disallow: /dashboard" in body
    assert "Sitemap:" in body


def test_health_endpoint_is_not_advertised_to_crawlers(client):
    body = client.get("/robots.txt").get_data(as_text=True)
    assert body.count("Disallow: /healthz") == 1


def test_sitemap_lists_only_public_pages(client):
    response = client.get("/sitemap.xml")
    assert response.status_code == 200
    tree = ET.fromstring(response.get_data(as_text=True))
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    locations = [node.text for node in tree.findall(".//s:loc", ns)]
    assert len(locations) >= 3
    joined = " ".join(locations)
    for public in ("/login", "/register"):
        assert public in joined
    for private in ("/dashboard", "/profile", "/settings"):
        assert private not in joined


# ------------------------------------------------------------ page structure

def _all_pages():
    return [("public", path) for path in PUBLIC_PAGES if path.startswith("/") and not path.endswith(".txt")]


def test_public_pages_have_one_h1_a_title_and_a_description(client):
    for path in ["/", "/login", "/register"]:
        html = client.get(path).get_data(as_text=True)
        page = scan(html)
        assert page.h1 == 1, f"{path} should have exactly one <h1>, found {page.h1}"
        assert page.titles and page.titles[0].strip(), f"{path} has an empty <title>"
        assert page.descriptions and page.descriptions[0].strip(), f"{path} has no meta description"
        assert page.lang == "en", f"{path} should declare <html lang>"
        assert page.skip_links == 1, f"{path} should offer exactly one skip link"


def test_student_pages_have_one_h1_each(student_client):
    for path in STUDENT_PAGES:
        response = student_client.get(path, follow_redirects=True)
        assert response.status_code == 200, f"{path} returned {response.status_code}"
        page = scan(response.get_data(as_text=True))
        assert page.h1 == 1, f"{path} should have exactly one <h1>, found {page.h1}"


def test_mentor_pages_have_one_h1_each(mentor_client):
    for path in MENTOR_PAGES:
        response = mentor_client.get(path, follow_redirects=True)
        assert response.status_code == 200, f"{path} returned {response.status_code}"
        page = scan(response.get_data(as_text=True))
        assert page.h1 == 1, f"{path} should have exactly one <h1>, found {page.h1}"


def test_page_titles_are_unique(app, student_client):
    """Each page needs its own <title>.

    Student pages are collected first (the client is signed in), then the cached
    user is cleared so the public pages render for an anonymous visitor — a
    signed-in user is redirected away from /login and /register.
    """
    titles = {}

    def record(html: str, path: str) -> None:
        found = scan(html).titles
        assert found, f"{path} rendered no <title>"
        titles.setdefault(found[0].strip(), []).append(path)

    for path in STUDENT_PAGES:
        record(student_client.get(path, follow_redirects=True).get_data(as_text=True), path)

    from flask import g

    g.pop("_login_user", None)  # fixtures share one app context
    anonymous = app.test_client()
    for path in ["/", "/login", "/register"]:
        record(anonymous.get(path).get_data(as_text=True), path)

    duplicates = {t: paths for t, paths in titles.items() if len(paths) > 1}
    assert not duplicates, f"duplicate page titles: {duplicates}"


def test_heading_levels_do_not_skip(student_client):
    """h1 → h3 without an h2 in between makes the outline confusing."""
    for path in ["/", "/dashboard", "/profile", "/challenges", "/settings"]:
        page = scan(student_client.get(path, follow_redirects=True).get_data(as_text=True))
        previous = 0
        for level in page.headings:
            assert level <= previous + 1, f"{path} jumps from h{previous} to h{level}: {page.headings}"
            previous = max(previous, level)


def test_every_form_control_is_labelled(student_client, mentor_client):
    for path in ["/login", "/register", "/settings", "/evidence/new", "/discover"]:
        page = scan(student_client.get(path, follow_redirects=True).get_data(as_text=True))
        assert page.unlabelled_fields == 0, f"{path} has {page.unlabelled_fields} unlabelled field(s)"


def test_images_all_have_alt_text(student_client):
    for path in ["/", "/dashboard", "/profile"]:
        page = scan(student_client.get(path, follow_redirects=True).get_data(as_text=True))
        assert page.images_without_alt == 0


def test_error_pages_render_for_anonymous_visitors(client):
    """The 404 used to render an empty body for signed-out visitors."""
    html = client.get("/definitely-not-a-page").get_data(as_text=True)
    page = scan(html)
    assert page.h1 == 1
    assert "We could not find that page" in html
    assert "Back to the home page" in html


def test_error_pages_have_no_javascript_links(client):
    html = client.get("/definitely-not-a-page").get_data(as_text=True)
    assert "javascript:" not in html


# -------------------------------------------------------------- design system

def test_stylesheet_uses_the_chosen_typeface_not_inter():
    css = CSS.read_text()
    # Only the font stacks matter; comments may legitimately mention the old font.
    stacks = re.findall(r"font-family:\s*([^;]+);", css)
    assert stacks, "the stylesheet should declare font families"
    assert not any("inter" in stack.lower() for stack in stacks), stacks
    assert '@font-face' in css
    assert "public-sans-latin.woff2" in css
    assert FONT.exists(), "the self-hosted font file must ship with the app"
    assert FONT.stat().st_size > 5_000


def test_stylesheet_avoids_gradients_glows_and_purple():
    css = CSS.read_text().lower()
    # Gradients and coloured glows were the most obvious generated-looking tell.
    assert "linear-gradient" not in css
    assert "radial-gradient" not in css
    assert "drop-shadow" not in css
    assert "#7d6bd6" not in css  # the old violet accent
    assert "backdrop-filter" not in css


def test_labels_are_not_tiny_uppercase():
    css = CSS.read_text()
    for selector in (".eyebrow", ".stat-label", ".def-list dt", ".card-title-sm", ".opp-type", ".brand-tag"):
        block = re.search(re.escape(selector) + r"\s*\{[^}]*\}", css)
        assert block, f"{selector} rule is missing"
        assert "uppercase" not in block.group(0), f"{selector} still forces uppercase"
        size = re.search(r"font-size:\s*([\d.]+)rem", block.group(0))
        if size:
            assert float(size.group(1)) >= 0.75, f"{selector} is smaller than 12px"


def test_mobile_navigation_is_capped_and_off_canvas():
    css = CSS.read_text()
    assert "--drawer-w: min(84vw, 300px)" in css
    assert "translateX(-100%)" in css
    assert ".nav-scrim" in css


def test_tables_switch_to_labelled_rows_on_small_screens():
    css = CSS.read_text()
    assert "td::before" in css and "attr(data-label)" in css


# ------------------------------------------------------- retired UI patterns

def test_templates_no_longer_use_the_retired_patterns():
    offenders = []
    for path in TEMPLATES.rglob("*.html"):
        text = path.read_text()
        for pattern, label in (
            (r'class="eyebrow"', "eyebrow label"),
            (r'class="reveal"', "scroll-reveal wrapper"),
            (r'class="feature-icon"', "decorative icon box"),
            (r"javascript:", "javascript: link"),
            (r"<main[^>]*>\s*<main", "nested <main>"),
        ):
            if re.search(pattern, text):
                offenders.append(f"{path.name}: {label}")
    assert not offenders, f"retired UI patterns still present: {offenders}"


def test_landing_page_keeps_honest_wording(client):
    html = client.get("/").get_data(as_text=True).lower()
    assert "machine learning" in html  # the disclaimer is required by the brief
    assert "not machine learning" in html or "is not machine learning" in html
    for banned in ("revolutionary", "world-class", "best-in-class", "game-changing"):
        assert banned not in html


def test_reason_text_is_cut_on_a_sentence_boundary(client):
    """Long explanations used to end mid-word with an ellipsis."""
    from backend import create_app

    app = create_app("testing")
    with app.app_context():
        sentence = app.jinja_env.filters["sentence"]
        two = "Your communication profile is weak. This challenge fixes that over time."
        assert sentence(two) == "Your communication profile is weak."
        long_single = "word " * 60
        assert sentence(long_single, 40).endswith("…")
        assert len(sentence(long_single, 40)) <= 41
