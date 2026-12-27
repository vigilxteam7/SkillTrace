"""SkillTrace UI/UX audit harness.

Logs in as a demo student and a demo mentor, walks every page, and records
objective problems at four viewport widths: horizontal overflow, elements that
spill past the viewport, touch targets below 40 px, heading structure, images
without alt text, and form fields without an accessible label.

Usage:  python3 audit.py <base_url> <out_dir> [--label name]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

WIDTHS = [(1440, 900, "desktop"), (1024, 800, "laptop"), (768, 1024, "tablet"),
          (390, 844, "phone"), (320, 700, "phone-sm")]

STUDENT_PAGES = [
    "/", "/login", "/register", "/start", "/dashboard", "/discover", "/assess",
    "/profile", "/roadmap", "/challenges", "/evidence", "/evidence/new",
    "/mentors", "/opportunities", "/collaborators", "/settings", "/assess/start",
]
MENTOR_PAGES = ["/mentor", "/mentor/mentees", "/mentor/requests", "/settings"]
ANON_PAGES = ["/", "/login", "/register", "/start", "/nonexistent-page"]

MEASURE_JS = r"""
() => {
  const vw = window.innerWidth;
  const docW = document.documentElement.scrollWidth;
  const vis = el => {
    const r = el.getBoundingClientRect();
    const s = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none';
  };
  const label = el => {
    const id = el.id ? '#' + el.id : '';
    const cls = el.className && typeof el.className === 'string'
      ? '.' + el.className.trim().split(/\s+/).slice(0, 2).join('.') : '';
    const txt = (el.innerText || el.value || '').trim().slice(0, 34).replace(/\s+/g, ' ');
    return `${el.tagName.toLowerCase()}${id}${cls}${txt ? ' "' + txt + '"' : ''}`;
  };
  const spill = [];
  for (const el of document.querySelectorAll('body *')) {
    if (!vis(el)) continue;
    const r = el.getBoundingClientRect();
    if (r.right > vw + 1.5 || r.left < -1.5) {
      const p = el.parentElement;
      const parentScrolls = p && ['auto', 'scroll'].includes(getComputedStyle(p).overflowX);
      if (!parentScrolls) spill.push({what: label(el), left: Math.round(r.left), right: Math.round(r.right)});
    }
  }
  const targets = [];
  for (const el of document.querySelectorAll('a, button, input, select, textarea, [role=button], summary')) {
    if (!vis(el)) continue;
    const t = el.tagName.toLowerCase();
    if (t === 'input' && ['hidden'].includes(el.type)) continue;
    const r = el.getBoundingClientRect();
    if (r.height < 40 || r.width < 40) {
      targets.push({what: label(el), w: Math.round(r.width), h: Math.round(r.height)});
    }
  }
  const heads = [...document.querySelectorAll('h1,h2,h3,h4,h5,h6')].filter(vis)
    .map(h => ({level: +h.tagName[1], text: (h.innerText || '').trim().slice(0, 50)}));
  const imgsNoAlt = [...document.querySelectorAll('img')].filter(i => !i.hasAttribute('alt')).map(label);
  const unlabelled = [];
  for (const el of document.querySelectorAll('input, select, textarea')) {
    if (['hidden', 'submit', 'button', 'reset', 'image'].includes(el.type)) continue;
    if (el.getAttribute('aria-label') || el.getAttribute('aria-labelledby')) continue;
    if (el.id && document.querySelector(`label[for="${CSS.escape(el.id)}"]`)) continue;
    if (el.closest('label')) continue;
    if (el.type === 'checkbox' || el.type === 'radio') {
      unlabelled.push({what: label(el), kind: 'choice-no-label'});
      continue;
    }
    unlabelled.push({what: label(el), kind: 'field-no-label'});
  }
  const uppercase = [...document.querySelectorAll('body *')].filter(el => {
    if (!vis(el) || el.children.length) return false;
    const s = getComputedStyle(el);
    const t = (el.innerText || '').trim();
    return s.textTransform === 'uppercase' && t.length > 2 && parseFloat(s.fontSize) <= 11.5;
  }).map(label).slice(0, 12);
  return {
    vw, docW, overflow: docW - vw, spill: spill.slice(0, 10), spillCount: spill.length,
    smallTargets: targets.slice(0, 10), smallTargetCount: targets.length,
    h1Count: heads.filter(h => h.level === 1).length, heads: heads.slice(0, 14),
    imgsNoAlt, unlabelled: unlabelled.slice(0, 8), unlabelledCount: unlabelled.length,
    tinyUppercase: uppercase, title: document.title,
  };
}
"""


def login(page, base, email, password="Demo@1234"):
    page.goto(f"{base}/login", wait_until="domcontentloaded")
    page.fill('input[name="email"]', email)
    page.fill('input[name="password"]', password)
    page.click('button[type="submit"], input[type="submit"]')
    page.wait_for_load_state("domcontentloaded")
    return page.url


def walk(base, out_dir, label):
    results = []
    out_dir.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for user, pages in [("anon", ANON_PAGES), ("aditi@skilltrace.demo", STUDENT_PAGES),
                            ("meera@skilltrace.demo", MENTOR_PAGES)]:
            ctx = browser.new_context(viewport={"width": 1440, "height": 900})
            page = ctx.new_page()
            if user != "anon":
                url_after = login(page, base, user)
                if "/login" in url_after:
                    results.append({"user": user, "path": "/login", "error": "LOGIN FAILED"})
            for path in pages:
                if user == "anon" and path in ("/dashboard", "/profile"):
                    continue
                for w, h, wname in WIDTHS:
                    page.set_viewport_size({"width": w, "height": h})
                    try:
                        resp = page.goto(f"{base}{path}", wait_until="domcontentloaded", timeout=45000)
                        page.wait_for_timeout(220)
                        m = page.evaluate(MEASURE_JS)
                        m.update({"user": user, "path": path, "width": w, "wclass": wname,
                                  "status": resp.status if resp else None})
                        results.append(m)
                        if w in (1440, 390) and m.get("status") == 200:
                            slug = (user.split("@")[0] + path.strip("/").replace("/", "-") or "root")
                            page.screenshot(path=str(out_dir / f"{label}-{slug}-{w}.png"),
                                            full_page=True)
                    except Exception as exc:  # noqa: BLE001
                        results.append({"user": user, "path": path, "width": w,
                                        "wclass": wname, "error": str(exc)[:120]})
            ctx.close()
        browser.close()
    return results


def summarise(results, out_dir, label):
    problems = []
    for r in results:
        if r.get("error"):
            problems.append({"kind": "error", "user": r["user"], "path": r["path"], "w": r.get("width"),
                             "detail": r["error"]})
            continue
        where = f'{r["user"]} {r["path"]} @{r["width"]}'
        if r["overflow"] > 1:
            problems.append({"kind": "h-overflow", "where": where,
                             "detail": f'{r["overflow"]}px', "spill": r["spill"][:4]})
        if r["smallTargetCount"]:
            problems.append({"kind": "small-targets", "where": where,
                             "detail": f'{r["smallTargetCount"]} targets < 40px',
                             "sample": r["smallTargets"][:5]})
        if r["h1Count"] != 1:
            problems.append({"kind": "h1-count", "where": where, "detail": r["h1Count"],
                             "heads": r["heads"]})
        if r["imgsNoAlt"]:
            problems.append({"kind": "img-no-alt", "where": where, "detail": r["imgsNoAlt"]})
        if r["unlabelledCount"]:
            problems.append({"kind": "unlabelled-field", "where": where,
                             "detail": r["unlabelled"][:4], "count": r["unlabelledCount"]})
        if r.get("tinyUppercase"):
            problems.append({"kind": "tiny-uppercase", "where": where, "detail": r["tinyUppercase"][:6]})
    (out_dir / f"{label}-raw.json").write_text(json.dumps(results, indent=1))
    buckets = {}
    for pr in problems:
        buckets.setdefault(pr["kind"], []).append(pr)
    lines = [f"# Audit: {label} ({len(results)} page/width combinations)", ""]
    for kind, items in sorted(buckets.items(), key=lambda kv: -len(kv[1])):
        lines.append(f"## {kind} — {len(items)} occurrences")
        seen = set()
        for it in items:
            key = (it.get("where", "").split("@")[1] if "@" in it.get("where", "") else "", it["kind"])
            lines.append(f'- {it.get("where", it.get("path", ""))}: {json.dumps(it.get("detail"))[:200]}')
        lines.append("")
    (out_dir / f"{label}-summary.md").write_text("\n".join(lines))
    print("\n".join(lines[:80]))
    return problems


if __name__ == "__main__":
    base = sys.argv[1].rstrip("/")
    out = Path(sys.argv[2])
    label = sys.argv[4] if len(sys.argv) > 4 else "local"
    res = walk(base, out, label)
    summarise(res, out, label)
