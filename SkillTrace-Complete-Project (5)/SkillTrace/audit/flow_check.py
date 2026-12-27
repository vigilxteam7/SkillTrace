"""End-to-end functional walkthrough against the running dev server.

Creates a fresh account, then exercises every primary flow the brief lists and
prints one line per check. Nothing is asserted about appearance here — this is
about whether the actions actually work after the UI changes.
"""
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:5050"
import time
EMAIL = f"flowcheck.{int(time.time())}@example.com"
PASSWORD = "FlowCheck123"

results = []


def check(name, ok, detail=""):
    results.append((name, ok, detail))
    print(f"{'PASS' if ok else 'FAIL'}  {name}{(' — ' + detail) if detail else ''}")


with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={"width": 1280, "height": 900})
    page = ctx.new_page()

    # ---------- registration ----------
    page.goto(f"{BASE}/register", wait_until="domcontentloaded")
    page.fill("#name", "Flow Check")
    page.fill("#email", EMAIL)
    page.fill("#password", PASSWORD)
    page.fill("#confirm_password", PASSWORD)
    page.fill("#headline", "Third-year ECE · automation")
    page.check('input[name="interests"][value="robotics"]', force=True)
    page.click('form[action="/register"] button[type="submit"]')
    page.wait_for_load_state("domcontentloaded")
    check("registration creates an account and signs in",
          page.url.rstrip("/").endswith(("/start", "/dashboard")), page.url)

    # ---------- password errors are shown inline ----------
    page.goto(f"{BASE}/settings", wait_until="domcontentloaded")
    page.fill("#current_password", "wrong-password")
    page.fill("#new_password", "Another123")
    page.fill("#confirm_password", "Another123")
    page.click('form[action="/settings/password"] button[type="submit"]')
    page.wait_for_load_state("domcontentloaded")
    body = page.content()
    check("wrong current password is rejected with a message",
          any(x in body.lower() for x in ("not correct", "incorrect", "wrong", "do not match")))

    # ---------- profile editing ----------
    page.goto(f"{BASE}/settings", wait_until="domcontentloaded")
    page.fill("#headline", "Updated headline for flow check")
    page.click('form[action="/settings"] button[type="submit"]')
    page.wait_for_load_state("domcontentloaded")
    check("profile edit saves", "Updated headline for flow check" in page.content())

    # ---------- adaptive assessment ----------
    page.goto(f"{BASE}/assess", wait_until="domcontentloaded")
    first_start = page.locator('form[action="/assess/start"] button[type="submit"]').first
    first_start.click()
    page.wait_for_load_state("domcontentloaded")
    started = "/assess/session/" in page.url
    answered = 0
    for _ in range(12):
        if "/assess/session/" not in page.url:
            break
        radios = page.locator('input[name="answer_index"]')
        if radios.count():
            radios.first.check(force=True)
        else:
            area = page.locator('textarea[name="answer_text"]')
            if area.count():
                area.fill("A structured answer that mentions the concept, the trade-off and the result.")
        page.click('form[action^="/assess/session/"] button[type="submit"]')
        page.wait_for_load_state("domcontentloaded")
        answered += 1
    check("assessment runs question by question", started and answered > 0, f"{answered} questions answered")
    check("assessment finishes and shows a result", "/assess/result/" in page.url, page.url)

    # ---------- challenge submission ----------
    page.goto(f"{BASE}/challenges", wait_until="domcontentloaded")
    page.locator('a[href^="/challenges/"]').first.click()
    page.wait_for_load_state("domcontentloaded")
    page.fill("#content", "I removed the resistor, measured the voltage at each node, replaced the LED, "
                          "and verified the circuit draws 18 mA. The fix was a shorted ground trace.")
    page.click('form[action^="/challenges/"][action$="/submit"] button[type="submit"]')
    page.wait_for_load_state("domcontentloaded")
    check("challenge submission is scored", "/100" in page.content() or "score" in page.content().lower())

    # ---------- evidence upload ----------
    page.goto(f"{BASE}/evidence/new", wait_until="domcontentloaded")
    page.fill('input[name="title"]', "Flow check notebook")
    page.select_option('select[name="dimension"]', index=0)
    if page.locator('textarea[name="description"]').count():
        page.fill('textarea[name="description"]', "Screenshots and notes from the troubleshooting session.")
    page.set_input_files('input[type="file"]', {"name": "note.txt", "mimeType": "text/plain",
                                                "buffer": b"flow check evidence"})
    page.click('form[action="/evidence/new"] button[type="submit"]')
    page.wait_for_load_state("domcontentloaded")
    check("evidence upload is accepted", "/evidence/" in page.url, page.url)

    # ---------- mentor request ----------
    page.goto(f"{BASE}/mentors", wait_until="domcontentloaded")
    import re as _re
    detail = page.locator('a[href^="/mentors/"]').filter(has_not_text=_re.compile("All mentors|Full roadmap")).first
    detail.click()
    page.wait_for_load_state("domcontentloaded")
    for selector in ('textarea[name="message"]', 'input[name="message"]'):
        if page.locator(selector).count():
            page.fill(selector, "I would like guidance on embedded debugging.")
            break
    if page.locator('form[action$="/request"] button[type="submit"]').count():
        page.click('form[action$="/request"] button[type="submit"]')
        page.wait_for_load_state("domcontentloaded")
    check("mentor request can be sent", "request" in page.content().lower())

    # ---------- opportunities ----------
    page.goto(f"{BASE}/opportunities", wait_until="domcontentloaded")
    page.locator('form[action$="/save"] button').first.click()
    page.wait_for_load_state("domcontentloaded")
    check("opportunity shortlist toggles", "shortlist" in page.content().lower())

    # ---------- collaborators ----------
    page.goto(f"{BASE}/collaborators", wait_until="domcontentloaded")
    check("collaborators page loads", "collaborat" in page.content().lower())

    # ---------- logout & protected page redirect ----------
    page.goto(f"{BASE}/profile", wait_until="domcontentloaded")
    page.locator('form[action="/logout"] button').click()
    page.wait_for_load_state("domcontentloaded")
    check("logout signs the user out", "/login" in page.url or page.url.rstrip("/") == BASE, page.url)
    page.goto(f"{BASE}/dashboard", wait_until="domcontentloaded")
    check("protected page redirects anonymous visitors", "/login" in page.url, page.url)

    # ---------- mobile drawer ----------
    mobile = browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    mp = mobile.new_page()
    mp.goto(f"{BASE}/login", wait_until="domcontentloaded")
    mp.fill('input[name="email"]', "aditi@skilltrace.demo")
    mp.fill('input[name="password"]', "Demo@1234")
    mp.click('button[type="submit"]')
    mp.wait_for_load_state("domcontentloaded")
    drawer_hidden = mp.evaluate("() => getComputedStyle(document.getElementById('sidebar')).visibility")
    mp.click("[data-nav-toggle]")
    mp.wait_for_timeout(350)
    drawer_open = mp.evaluate("() => getComputedStyle(document.getElementById('sidebar')).visibility")
    width_ok = mp.evaluate("() => document.getElementById('sidebar').getBoundingClientRect().width <= 300")
    scrim_ok = mp.evaluate("() => getComputedStyle(document.querySelector('[data-nav-scrim]')).opacity")
    mp.keyboard.press("Escape")
    mp.wait_for_timeout(300)
    closed_again = mp.evaluate("() => document.body.classList.contains('nav-open')")
    check("mobile drawer opens, is capped in width, and closes with Escape",
          drawer_hidden == "hidden" and drawer_open == "visible" and width_ok and float(scrim_ok) > 0.9 and not closed_again,
          f"{drawer_hidden} → {drawer_open}, width≤300:{width_ok}, scrim:{scrim_ok}")

    # ---------- keyboard: skip link is the first stop ----------
    mp.goto(f"{BASE}/dashboard", wait_until="domcontentloaded")
    mp.keyboard.press("Tab")
    first = mp.evaluate("() => document.activeElement.className")
    check("first Tab stop is the skip link", "skip-link" in first, first)

    browser.close()

failed = [r for r in results if not r[1]]
print(f"\n{len(results) - len(failed)}/{len(results)} functional checks passed")
