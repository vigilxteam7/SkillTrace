"""Build presentation/SkillTrace-Pitch.pdf from deck_content.py.

Renders the same content as build_deck.py through headless Chromium, so the PDF
and the PPTX always agree. Run:  python3 build_pdf.py
Requires: playwright (with chromium installed) — a build-time tool only.
"""
import html
from pathlib import Path

from playwright.sync_api import sync_playwright

from deck_content import SLIDES

HERE = Path(__file__).resolve().parent
HTML_OUT = HERE / "_slides.html"
PDF_OUT = HERE / "SkillTrace-Pitch.pdf"

CSS = """
@page { size: 1280px 720px; margin: 0; }
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { background: #F7F4EC; }
body { font-family: 'Liberation Sans', Arial, Helvetica, sans-serif; color: #0E1A2A;
       -webkit-font-smoothing: antialiased; }
.slide { position: relative; width: 1280px; height: 720px; padding: 44px 56px 34px;
         overflow: hidden; page-break-after: always; background: #F7F4EC; }
.slide:last-child { page-break-after: auto; }
.dark { background: #0B1A2D; color: #FFFFFF; }
.edge { position: absolute; left: 0; top: 0; width: 15px; height: 100%; background: #12B489; }
.eyebrow { font-size: 11.5px; font-weight: 700; letter-spacing: .14em; text-transform: uppercase;
           color: #12B489; margin-bottom: 12px; }
.dark .eyebrow { color: #2FD3A5; }
h1 { font-size: 42px; line-height: 1.08; font-weight: 700; letter-spacing: -0.02em; }
.rule { width: 96px; height: 3px; background: #12B489; margin: 18px 0 0; }
.footer { position: absolute; left: 56px; right: 56px; bottom: 18px; display: flex;
          justify-content: space-between; align-items: center; font-size: 10px; color: #46586F; }
.footer .brand { font-weight: 700; }
.dark .footer { color: #5C748A; }
.note { max-width: 980px; }
.num { font-weight: 700; }

/* ---------- title ---------- */
.title-name { font-size: 86px; font-weight: 700; letter-spacing: -0.03em; line-height: 1; margin-top: 26px; }
.tagline { font-size: 27px; color: #2FD3A5; margin-top: 14px; }
.title-rule { width: 130px; height: 3px; background: #12B489; margin: 26px 0; }
.title-body { font-size: 15px; line-height: 1.6; color: #A8BCCC; max-width: 700px; }
.title-meta { position: absolute; left: 56px; bottom: 86px; font-size: 12.5px; line-height: 1.7; color: #7E96AB; }
.rings { position: absolute; right: -120px; top: 210px; width: 620px; height: 620px; }
.rings span { position: absolute; border: 1px solid #1E3952; border-radius: 50%; display: block; }
.rings span:nth-child(1) { inset: 0; }
.rings span:nth-child(2) { inset: 80px; }
.rings span:nth-child(3) { inset: 160px; }
.rings span:nth-child(4) { inset: 240px; border-color: #24506B; }

/* ---------- quote / kpi ---------- */
.quote { background: #ECF7F2; border-left: 4px solid #12B489; border-radius: 8px;
         padding: 16px 20px; font-size: 13px; font-style: italic; line-height: 1.55; color: #1C4A3C;
         margin: 26px 0 22px; }
.twocol { display: flex; gap: 34px; }
.col { flex: 1; }
.section-label { font-size: 10px; font-weight: 700; letter-spacing: .14em; text-transform: uppercase;
                 color: #12B489; margin-bottom: 14px; }
.item { margin-bottom: 15px; }
.item b { display: block; font-size: 13.5px; margin-bottom: 3px; }
.item span { font-size: 11.5px; line-height: 1.45; color: #46586F; display: block; }
.kpis { display: flex; flex-direction: column; gap: 12px; }
.kpi { background: #FFFFFF; border: 1px solid #D6DDE4; border-left: 3px solid #12B489;
       border-radius: 8px; padding: 12px 16px; }
.kpi b { display: block; font-size: 20px; color: #12B489; margin-bottom: 4px; }
.kpi span { font-size: 10.5px; color: #46586F; line-height: 1.4; }

/* ---------- compare ---------- */
.grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 14px 18px; margin-top: 22px; }
.syscard { background: #FFF; border: 1px solid #D6DDE4; border-left: 3px solid #12B489;
           border-radius: 8px; padding: 13px 16px; }
.syscard.alt { border-left-color: #38C3D4; }
.syscard b { font-size: 13.5px; }
.syscard .rec { font-size: 11px; color: #46586F; margin-top: 4px; }
.syscard .fail { font-size: 11px; color: #8A4A3A; margin-top: 5px; line-height: 1.35; }
.conclusion { background: #E9F7F1; border: 1px solid #A9DCC8; border-radius: 8px;
              padding: 13px 18px; font-size: 12px; font-weight: 700; color: #145A46; margin-top: 18px; }

/* ---------- four cards ---------- */
.lead { font-size: 13px; font-style: italic; color: #46586F; max-width: 1050px; line-height: 1.6;
        margin: 22px 0 20px; }
.cards4 { display: grid; grid-template-columns: 1fr 1fr; gap: 16px 18px; }
.pathcard { background: #FFF; border: 1px solid #D6DDE4; border-radius: 10px; padding: 16px 18px;
            position: relative; border-top: 3px solid #12B489; }
.pathcard.alt { border-top-color: #38C3D4; }
.pathcard .hd { display: flex; justify-content: space-between; align-items: baseline; }
.pathcard b { font-size: 15px; }
.pathcard code { font-size: 10.5px; color: #12B489; font-weight: 700; }
.pathcard p { font-size: 11.5px; color: #46586F; line-height: 1.5; margin-top: 8px; }
.pill { display: inline-block; font-size: 9px; font-weight: 700; letter-spacing: .08em;
        background: #E9F7F1; color: #145A46; border-radius: 99px; padding: 3px 9px; margin-top: 10px; }

/* ---------- image slides ---------- */
.imgrow { display: flex; gap: 30px; margin-top: 24px; align-items: flex-start; }
.imgcol { flex: 0 0 580px; background: #FFF; border: 1px solid #D6DDE4; border-radius: 10px;
           padding: 12px; max-height: 512px; overflow: hidden; }
.imgcol img { display: block; border-radius: 6px; max-width: 100%; max-height: 468px;
               width: auto; height: auto; margin: 0 auto; }
.caption { font-size: 9.5px; color: #46586F; margin-top: 8px; }
.bullets { flex: 1; }
.bullets .item b { font-size: 13px; }
.bullets .item span { font-size: 11px; }
.callout { background: #FBF3E4; border: 1px solid #E9C892; border-left: 4px solid #D99023;
           border-radius: 8px; padding: 12px 16px; font-size: 11.5px; color: #6B4B14;
           line-height: 1.5; margin-top: 16px; }

/* ---------- full image ---------- */
.wide { background: #FFF; border: 1px solid #D6DDE4; border-radius: 10px; padding: 12px; margin-top: 22px; }
.wide img { width: 100%; display: block; }
.twocol-small { display: grid; grid-template-columns: 1fr 1fr; gap: 10px 40px; margin-top: 18px; }

/* ---------- gallery ---------- */
.gallery { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px 18px; margin-top: 22px; }
.shot { background: #FFF; border: 1px solid #D6DDE4; border-radius: 10px; padding: 7px; }
.shot img { width: 100%; height: 168px; object-fit: cover; object-position: top left; display: block;
            border-radius: 5px; background: #0B1A2D; }
.shot.phone img { object-fit: contain; object-position: center; background: #F7F4EC; }
.shot span { display: block; font-size: 9.5px; color: #46586F; padding: 6px 4px 2px; }
.creds { background: #E9F7F1; border: 1px solid #A9DCC8; border-radius: 8px; padding: 11px 18px;
         font-size: 11px; font-weight: 700; color: #145A46; margin-top: 16px; }

/* ---------- two column + closing ---------- */
.panel { background: #FFF; border: 1px solid #D6DDE4; border-radius: 10px; padding: 20px 22px;
         min-height: 424px; }
.panel.impact { border-top: 3px solid #12B489; }
.panel.limits { border-top: 3px solid #D99023; }
.panel h3 { font-size: 14px; margin-bottom: 14px; }
.panel .item b { font-size: 12px; }
.panel .item span { font-size: 10.5px; color: #46586F; }
.strip { background: #0B1A2D; color: #A8BCCC; border-radius: 8px; padding: 12px 18px; font-size: 11px;
         line-height: 1.5; margin-top: 16px; }
.closing-name { font-size: 60px; font-weight: 700; letter-spacing: -0.02em; }
.links { margin-top: 26px; display: grid; gap: 12px; }
.link { display: flex; gap: 22px; font-size: 13px; }
.link b { flex: 0 0 130px; color: #2FD3A5; font-size: 11.5px; letter-spacing: .06em; text-transform: uppercase; }
.closing-block { margin-top: 26px; }
.closing-block h3 { font-size: 11px; letter-spacing: .12em; text-transform: uppercase; color: #2FD3A5;
                    margin-bottom: 7px; }
.closing-block p { font-size: 12px; color: #E6EEF4; line-height: 1.55; max-width: 980px; }
hr.sep { border: none; border-top: 1px solid #244059; margin: 22px 0; }
"""


def esc(text):
    return html.escape(text, quote=False)


def footer(index, note=""):
    return (f'<div class="footer"><div class="note">{esc(note)}</div>'
            f'<div><span class="brand">SkillTrace</span> &nbsp; <span class="num">{index:02d}</span></div></div>')


def render(slide, index):
    kind = slide["kind"]
    dark = kind in {"title", "closing"}
    cls = "slide dark" if dark else "slide"
    body = [f'<section class="{cls}">']
    if dark:
        body.append('<div class="edge"></div>')

    if kind == "title":
        body.append('<div class="rings"><span></span><span></span><span></span><span></span></div>')
        body.append(f'<div class="eyebrow">{esc(slide["eyebrow"])}</div>')
        body.append(f'<div class="title-name">{esc(slide["title"])}</div>')
        body.append(f'<div class="tagline">{esc(slide["tagline"])}</div>')
        body.append('<div class="title-rule"></div>')
        body.append('<div class="title-body">' + "<br>".join(esc(x) for x in slide["body"]) + "</div>")
        body.append('<div class="title-meta">' + "<br>".join(esc(x) for x in slide["meta"]) + "</div>")
        body.append(f'<div class="footer"><div class="note" style="color:#5C748A">{esc(slide["note"])}</div>'
                    f'<div><span class="num">SkillTrace</span></div></div>')

    elif kind == "content":
        body.append(f'<div class="eyebrow">{esc(slide["eyebrow"])}</div><h1>{esc(slide["title"])}</h1>')
        body.append(f'<div class="quote">{esc(slide["quote"])}</div>')
        body.append('<div class="twocol"><div class="col"><div class="section-label">Why it persists</div>')
        for label, text in slide["bullets"]:
            body.append(f'<div class="item"><b>{esc(label)}</b><span>{esc(text)}</span></div>')
        body.append('</div><div class="col"><div class="section-label">The demand is already there</div>'
                    '<div class="kpis">')
        for big, small in slide["kpis"]:
            body.append(f'<div class="kpi"><b>{esc(big)}</b><span>{esc(small)}</span></div>')
        body.append("</div></div></div>")
        body.append(footer(index, slide.get("note", "")))

    elif kind == "compare":
        body.append(f'<div class="eyebrow">{esc(slide["eyebrow"])}</div><h1>{esc(slide["title"])}</h1>')
        body.append('<div class="grid2">')
        for i, (name, records, fails) in enumerate(slide["columns"]):
            alt = " alt" if i % 2 else ""
            body.append(f'<div class="syscard{alt}"><b>{esc(name)}</b>'
                        f'<div class="rec">Records: {esc(records)}</div>'
                        f'<div class="fail">Cannot: {esc(fails)}</div></div>')
        body.append("</div>")
        body.append(f'<div class="conclusion">{esc(slide["conclusion"])}</div>')
        body.append(footer(index, slide.get("note", "")))

    elif kind == "four":
        body.append(f'<div class="eyebrow">{esc(slide["eyebrow"])}</div><h1>{esc(slide["title"])}</h1>')
        body.append(f'<div class="lead">{esc(slide["lead"])}</div>')
        body.append('<div class="cards4">')
        for i, (name, route, text) in enumerate(slide["cards"]):
            alt = " alt" if i == 3 else ""
            pill = '<span class="pill">DEFAULT PATH</span>' if i == 3 else ""
            body.append(f'<div class="pathcard{alt}"><div class="hd"><b>{esc(name)}</b>'
                        f'<code>{esc(route)}</code></div><p>{esc(text)}</p>{pill}</div>')
        body.append("</div>")
        body.append(footer(index, slide.get("note", "")))

    elif kind == "image-right":
        body.append(f'<div class="eyebrow">{esc(slide["eyebrow"])}</div><h1>{esc(slide["title"])}</h1>')
        body.append('<div class="imgrow"><div class="imgcol">'
                    f'<img src="{esc(slide["image"])}" alt="">'
                    f'<div class="caption">{esc(slide.get("caption",""))}</div></div>'
                    '<div class="bullets">')
        for label, text in slide["bullets"]:
            body.append(f'<div class="item"><b>{esc(label)}</b><span>{esc(text)}</span></div>')
        if slide.get("banner"):
            body.append(f'<div class="callout">{esc(slide["banner"])}</div>')
        body.append("</div></div>")
        body.append(footer(index, slide.get("note", "")))

    elif kind == "image-full":
        body.append(f'<div class="eyebrow">{esc(slide["eyebrow"])}</div><h1>{esc(slide["title"])}</h1>')
        body.append(f'<div class="wide"><img src="{esc(slide["image"])}" alt=""></div>')
        body.append('<div class="twocol-small">')
        for label, text in slide["bullets"]:
            body.append(f'<div class="item"><b>{esc(label)}</b><span>{esc(text)}</span></div>')
        body.append("</div>")
        body.append(footer(index, slide.get("note", "")))

    elif kind == "gallery":
        body.append(f'<div class="eyebrow">{esc(slide["eyebrow"])}</div><h1>{esc(slide["title"])}</h1>')
        body.append('<div class="gallery">')
        for path, caption in slide["images"]:
            cls2 = "phone" if "mobile" in path.lower() else ""
            body.append(f'<div class="shot {cls2}"><img src="{esc(path)}" alt=""><span>{esc(caption)}</span></div>')
        body.append("</div>")
        body.append(f'<div class="creds">{esc(slide["creds"])}</div>')
        body.append(footer(index, slide.get("note", "")))

    elif kind == "two-col":
        body.append(f'<div class="eyebrow">{esc(slide["eyebrow"])}</div><h1>{esc(slide["title"])}</h1>')
        body.append('<div class="twocol" style="margin-top:22px">')
        for title, items, cls2 in ((slide["left_title"], slide["left"], "impact"),
                                   (slide["right_title"], slide["right"], "limits")):
            body.append(f'<div class="panel {cls2}"><h3>{esc(title)}</h3>')
            for label, text in items:
                body.append(f'<div class="item"><b>{esc(label)}</b><span>{esc(text)}</span></div>')
            body.append("</div>")
        body.append("</div>")
        body.append(f'<div class="strip">{esc(slide["footer_strip"])}</div>')
        body.append(footer(index, slide.get("note", "")))

    elif kind == "closing":
        body.append(f'<div class="eyebrow">{esc(slide["eyebrow"])}</div>')
        body.append(f'<div class="closing-name">{esc(slide["title"])}</div>')
        body.append(f'<div class="tagline">{esc(slide["tagline"])}</div><div class="title-rule"></div>')
        body.append('<div class="links">')
        for label, value in slide["links"]:
            body.append(f'<div class="link"><b>{esc(label)}</b><span>{esc(value)}</span></div>')
        body.append("</div><hr class='sep'>")
        body.append(f'<div class="closing-block"><h3>{esc(slide["team_title"])}</h3>'
                    f'<p>{esc(slide["team"])}</p></div>')
        body.append(f'<div class="closing-block"><h3>{esc(slide["ai_title"])}</h3>'
                    f'<p>{esc(slide["ai"])}</p></div>')
        body.append(f'<div class="footer"><div class="note" style="color:#5C748A">{esc(slide["note"])}</div>'
                    f'<div><span class="num">SkillTrace</span> &nbsp; <span class="num">{index:02d}</span></div></div>')

    body.append("</section>")
    return "".join(body)


doc = ("<!doctype html><html><head><meta charset='utf-8'>"
       f"<title>SkillTrace — pitch</title><style>{CSS}</style></head><body>"
       + "".join(render(s, i) for i, s in enumerate(SLIDES, start=1))
       + "</body></html>")
HTML_OUT.write_text(doc, encoding="utf-8")

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1280, "height": 720}, device_scale_factor=2)
    page.goto(HTML_OUT.as_uri())
    page.wait_for_timeout(700)
    page.pdf(path=str(PDF_OUT), width="1280px", height="720px", print_background=True,
             margin={"top": "0", "bottom": "0", "left": "0", "right": "0"})
    shots = HERE / "_preview"
    shots.mkdir(exist_ok=True)
    for i, el in enumerate(page.query_selector_all("section"), start=1):
        el.screenshot(path=str(shots / f"slide-{i:02d}.png"))
    browser.close()

print(f"wrote {PDF_OUT} and {len(SLIDES)} preview images")
