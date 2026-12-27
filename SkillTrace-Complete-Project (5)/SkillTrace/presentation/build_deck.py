"""Build presentation/SkillTrace-Pitch.pptx from deck_content.py.

Run:  python3 build_deck.py
Requires: python-pptx, Pillow
"""
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

from deck_content import SLIDES

HERE = Path(__file__).resolve().parent
OUT = HERE / "SkillTrace-Pitch.pptx"

# ---------------------------------------------------------------- design tokens
NAVY = RGBColor(0x0B, 0x1A, 0x2D)
NAVY_SOFT = RGBColor(0x16, 0x2A, 0x42)
TEAL = RGBColor(0x12, 0xB4, 0x89)
TEAL_LIGHT = RGBColor(0x2F, 0xD3, 0xA5)
IVORY = RGBColor(0xF7, 0xF4, 0xEC)
PAPER = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x0E, 0x1A, 0x2A)
SOFT = RGBColor(0x46, 0x58, 0x6F)
LINE = RGBColor(0xD6, 0xDD, 0xE4)
AMBER = RGBColor(0xD9, 0x90, 0x23)
MUTED_ON_DARK = RGBColor(0xA8, 0xBC, 0xCC)

FONT = "Arial"
W, H = Inches(13.333), Inches(7.5)
MARGIN = Inches(0.62)

prs = Presentation()
prs.slide_width, prs.slide_height = W, H
BLANK = prs.slide_layouts[6]


# ---------------------------------------------------------------- helpers
def new_slide(bg=IVORY):
    slide = prs.slides.add_slide(BLANK)
    bgfill = slide.shapes.add_shape(1, 0, 0, W, H)
    bgfill.fill.solid()
    bgfill.fill.fore_color.rgb = bg
    bgfill.line.fill.background()
    bgfill.shadow.inherit = False
    return slide


def add_rect(slide, l, t, w, h, fill=PAPER, line=None, radius=None, shadow=False):
    shape = slide.shapes.add_shape(1, Inches(l), Inches(t), Inches(w), Inches(h))
    if fill is None:
        shape.fill.background()
    else:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(0.75)
    shape.shadow.inherit = False
    return shape


def add_text(slide, l, t, w, h, text, size=14, bold=False, color=INK, align=PP_ALIGN.LEFT,
             anchor=MSO_ANCHOR.TOP, line_spacing=1.16, space_after=0, italic=False, caps=False):
    box = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    lines = text.split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        p.space_after = Pt(space_after)
        run = p.add_run()
        run.text = line.upper() if caps else line
        f = run.font
        f.name = FONT
        f.size = Pt(size)
        f.bold = bold
        f.italic = italic
        f.color.rgb = color
    return box


def add_rule(slide, l, t, w, color=TEAL, thickness=Pt(2.2)):
    bar = add_rect(slide, l, t, w, 0.035, fill=color)
    return bar


def header(slide, eyebrow, title, dark=False, title_size=30):
    eyebrow_color = TEAL_LIGHT if dark else TEAL
    add_text(slide, 0.62, 0.44, 11.5, 0.3, eyebrow, size=11, bold=True, color=eyebrow_color, caps=True)
    add_text(slide, 0.62, 0.74, 12.1, 1.0, title, size=title_size, bold=True,
             color=PAPER if dark else INK, line_spacing=1.02)
    add_rule(slide, 0.62, 1.68, 1.6)


def footer(slide, index, dark=False, note=""):
    color = MUTED_ON_DARK if dark else SOFT
    if note:
        add_text(slide, 0.62, 6.72, 10.9, 0.34, note, size=10, color=color, italic=False)
    add_text(slide, 11.35, 6.72, 0.6, 0.3, "SkillTrace", size=9, bold=True, color=color, align=PP_ALIGN.RIGHT)
    add_text(slide, 12.1, 6.72, 0.62, 0.3, f"{index:02d}", size=9, bold=True, color=color, align=PP_ALIGN.RIGHT)


def image_fit(slide, path, l, t, w, h, shadow=True):
    """Place an image inside the box, preserving aspect ratio, centred."""
    full = (HERE / path).resolve()
    iw, ih = Image.open(full).size
    scale = min(w / iw, h / ih)
    dw, dh = iw * scale, ih * scale
    left = l + (w - dw) / 2
    top = t + (h - dh) / 2
    return slide.shapes.add_picture(str(full), Inches(left), Inches(top), Inches(dw), Inches(dh))


def bullet_block(slide, items, l, t, w, label_size=13.5, body_size=11.5, gap=0.09, dark=False,
                 label_color=None, body_color=None):
    y = t
    for label, body in items:
        add_text(slide, l, y, w, 0.28, label, size=label_size, bold=True,
                 color=label_color or (PAPER if dark else INK))
        add_text(slide, l, y + 0.27, w, 0.5, body, size=body_size,
                 color=body_color or (MUTED_ON_DARK if dark else SOFT), line_spacing=1.14)
        y += 0.27 + 0.26 + gap + (0.19 if len(body) > 78 else 0.0)
    return y


def kpi_row(slide, kpis, t=5.5, dark=False):
    n = len(kpis)
    gap = 0.22
    total = 12.09
    cw = (total - gap * (n - 1)) / n
    for i, (big, small) in enumerate(kpis):
        l = 0.62 + i * (cw + gap)
        add_rect(slide, l, t, cw, 1.12, fill=NAVY_SOFT if dark else PAPER, line=None if dark else LINE)
        add_rect(slide, l, t, 0.045, 1.12, fill=TEAL)
        add_text(slide, l + 0.22, t + 0.13, cw - 0.4, 0.34, big, size=17, bold=True,
                 color=TEAL_LIGHT if dark else TEAL)
        add_text(slide, l + 0.22, t + 0.5, cw - 0.4, 0.55, small, size=9.5,
                 color=MUTED_ON_DARK if dark else SOFT, line_spacing=1.1)


def banner(slide, text, t, color=AMBER):
    add_rect(slide, 0.62, t, 12.09, 0.62, fill=RGBColor(0xFB, 0xF3, 0xE4), line=RGBColor(0xE9, 0xC8, 0x92))
    add_rect(slide, 0.62, t, 0.05, 0.62, fill=color)
    add_text(slide, 0.85, t + 0.13, 11.6, 0.42, text, size=10.5, color=RGBColor(0x6B, 0x4B, 0x14),
             line_spacing=1.1)


# ---------------------------------------------------------------- slide builders
def slide_title(d, index):
    s = new_slide(NAVY)
    add_rect(s, 0, 0, 0.16, 7.5, fill=TEAL)
    add_text(s, 0.9, 1.05, 10.5, 0.32, d["eyebrow"], size=11.5, bold=True, color=TEAL_LIGHT, caps=True)
    add_text(s, 0.9, 1.5, 11.5, 1.5, d["title"], size=64, bold=True, color=PAPER, line_spacing=0.95)
    add_text(s, 0.9, 3.05, 11.5, 0.5, d["tagline"], size=22, color=TEAL_LIGHT)
    add_rule(s, 0.9, 3.72, 2.2)
    add_text(s, 0.9, 4.0, 9.6, 0.9, "\n".join(d["body"]), size=13.5, color=MUTED_ON_DARK, line_spacing=1.35)
    add_text(s, 0.9, 5.55, 11.0, 1.0, "\n".join(d["meta"]), size=11.5, color=RGBColor(0x7E, 0x96, 0xAB),
             line_spacing=1.4)
    add_text(s, 0.9, 6.9, 11.5, 0.3, d["note"], size=10, color=RGBColor(0x5C, 0x74, 0x8A))
    # decorative radar-inspired rings
    for i, r in enumerate([1.5, 2.3, 3.1]):
        ring = s.shapes.add_shape(9, Inches(10.9 - r / 2), Inches(4.3 - r / 2), Inches(r), Inches(r))
        ring.fill.background()
        ring.line.color.rgb = RGBColor(0x1E, 0x39, 0x52)
        ring.line.width = Pt(1.0)
        ring.shadow.inherit = False


def slide_content(d, index):
    s = new_slide()
    header(s, d["eyebrow"], d["title"], title_size=28)
    add_rect(s, 0.62, 1.95, 12.09, 1.02, fill=RGBColor(0xEC, 0xF7, 0xF2), line=RGBColor(0xC3, 0xE6, 0xD8))
    add_rect(s, 0.62, 1.95, 0.05, 1.02, fill=TEAL)
    add_text(s, 0.9, 2.1, 11.6, 0.8, d["quote"], size=12, italic=True, color=RGBColor(0x1C, 0x4A, 0x3C),
             line_spacing=1.24)
    col_w = 6.0
    add_text(s, 0.62, 3.2, col_w, 0.3, "WHY IT PERSISTS", size=10, bold=True, color=TEAL)
    y = 3.55
    for label, body in d["bullets"]:
        add_text(s, 0.62, y, col_w, 0.26, label, size=12.5, bold=True, color=INK)
        add_text(s, 0.62, y + 0.245, col_w, 0.46, body, size=10.5, color=SOFT, line_spacing=1.12)
        y += 0.78
    add_text(s, 7.05, 3.2, 5.6, 0.3, "THE DEMAND IS ALREADY THERE", size=10, bold=True, color=TEAL)
    kpi_row(s, d["kpis"], t=3.55)
    for i in range(len(d["kpis"])):
        pass
    footer(s, index, note=d.get("note", ""))


def slide_compare(d, index):
    s = new_slide()
    header(s, d["eyebrow"], d["title"], title_size=26)
    cols = 2
    gap = 0.22
    cw = (12.09 - gap) / cols
    ch = 1.16
    for i, (name, records, fails) in enumerate(d["columns"]):
        row, col = divmod(i, cols)
        l = 0.62 + col * (cw + gap)
        t = 2.0 + row * (ch + 0.18)
        add_rect(s, l, t, cw, ch, fill=PAPER, line=LINE)
        add_rect(s, l, t, 0.045, ch, fill=TEAL if i % 2 == 0 else RGBColor(0x38, 0xC3, 0xD4))
        add_text(s, l + 0.22, t + 0.13, cw - 0.45, 0.28, name, size=12.5, bold=True, color=INK)
        add_text(s, l + 0.22, t + 0.44, cw - 0.45, 0.26, "Records: " + records, size=10, color=SOFT)
        add_text(s, l + 0.22, t + 0.72, cw - 0.45, 0.36, "Cannot: " + fails, size=10, color=RGBColor(0x8A, 0x4A, 0x3A),
                 line_spacing=1.1)
    add_rect(s, 0.62, 6.06, 12.09, 0.52, fill=RGBColor(0xE9, 0xF7, 0xF1), line=RGBColor(0xA9, 0xDC, 0xC8))
    add_text(s, 0.86, 6.16, 11.6, 0.34, d["conclusion"], size=11, bold=True, color=RGBColor(0x14, 0x5A, 0x46))
    footer(s, index, note=d.get("note", ""))


def slide_four(d, index):
    s = new_slide()
    header(s, d["eyebrow"], d["title"], title_size=28)
    add_text(s, 0.62, 1.9, 11.6, 0.6, d["lead"], size=12.5, italic=True, color=SOFT, line_spacing=1.25)
    cw = (12.09 - 0.24) / 2
    ch = 1.68
    for i, (name, route, body) in enumerate(d["cards"]):
        row, col = divmod(i, 2)
        l = 0.62 + col * (cw + 0.24)
        t = 2.66 + row * (ch + 0.2)
        add_rect(s, l, t, cw, ch, fill=PAPER, line=LINE)
        add_rect(s, l, t, 0.05, ch, fill=TEAL if i < 3 else RGBColor(0x38, 0xC3, 0xD4))
        add_text(s, l + 0.24, t + 0.16, cw - 1.5, 0.3, name, size=14, bold=True, color=INK)
        add_text(s, l + cw - 1.42, t + 0.19, 1.26, 0.26, route, size=9.5, bold=True, color=TEAL,
                 align=PP_ALIGN.RIGHT)
        add_text(s, l + 0.24, t + 0.58, cw - 0.5, 0.92, body, size=10.5, color=SOFT, line_spacing=1.2)
        if i == 3:
            add_rect(s, l + 0.24, t + 1.36, 1.4, 0.22, fill=RGBColor(0xE9, 0xF7, 0xF1), line=None)
            add_text(s, l + 0.3, t + 1.38, 1.3, 0.2, "DEFAULT", size=8, bold=True, color=RGBColor(0x14, 0x5A, 0x46))
    footer(s, index, note=d.get("note", ""))


def slide_image_right(d, index):
    s = new_slide()
    header(s, d["eyebrow"], d["title"], title_size=27)
    end_y = bullet_block(s, d["bullets"], 0.62, 1.95, 5.85, label_size=12.5, body_size=10.4, gap=0.12)
    if d.get("banner"):
        banner(s, d["banner"], t=max(end_y + 0.18, 5.55))
    add_rect(s, 6.72, 1.95, 6.0, 4.56, fill=PAPER, line=LINE)
    image_fit(s, d["image"], 6.86, 2.08, 5.72, 4.3)
    add_text(s, 6.86, 6.24, 5.72, 0.28, d.get("caption", ""), size=9, color=SOFT)
    footer(s, index, note=d.get("note", ""))


def slide_image_full(d, index):
    s = new_slide()
    header(s, d["eyebrow"], d["title"], title_size=28)
    add_rect(s, 0.62, 1.95, 12.09, 2.9, fill=PAPER, line=LINE)
    image_fit(s, d["image"], 0.76, 2.06, 11.8, 2.68)
    y = 5.05
    for label, body in d["bullets"]:
        add_text(s, 0.62, y, 5.9, 0.26, label, size=11.5, bold=True, color=INK)
        add_text(s, 0.62, y + 0.24, 5.9, 0.4, body, size=9.8, color=SOFT, line_spacing=1.12)
        y += 0.42 if y < 5.5 else 0.0
        if y >= 5.5:
            break
    # right column (remaining two)
    y2 = 5.05
    for label, body in d["bullets"][2:]:
        add_text(s, 6.8, y2, 5.9, 0.26, label, size=11.5, bold=True, color=INK)
        add_text(s, 6.8, y2 + 0.24, 5.9, 0.4, body, size=9.8, color=SOFT, line_spacing=1.12)
        y2 += 0.78
    footer(s, index, note=d.get("note", ""))


def slide_gallery(d, index):
    s = new_slide()
    header(s, d["eyebrow"], d["title"], title_size=28)
    cols, rows = 3, 2
    gap = 0.18
    cw = (12.09 - gap * (cols - 1)) / cols
    ch = 1.86
    for i, (path, caption) in enumerate(d["images"]):
        row, col = divmod(i, cols)
        l = 0.62 + col * (cw + gap)
        t = 1.95 + row * (ch + gap + 0.22)
        add_rect(s, l, t, cw, ch, fill=PAPER, line=LINE)
        image_fit(s, path, l + 0.07, t + 0.07, cw - 0.14, ch - 0.34)
        add_text(s, l + 0.1, t + ch - 0.24, cw - 0.2, 0.2, caption, size=8.5, color=SOFT)
    add_rect(s, 0.62, 6.24, 12.09, 0.4, fill=RGBColor(0xE9, 0xF7, 0xF1), line=RGBColor(0xA9, 0xDC, 0xC8))
    add_text(s, 0.84, 6.31, 11.6, 0.26, d["creds"], size=9.5, bold=True, color=RGBColor(0x14, 0x5A, 0x46))
    footer(s, index, note=d.get("note", ""))


def slide_two_col(d, index):
    s = new_slide()
    header(s, d["eyebrow"], d["title"], title_size=27)
    for col, (title, items, accent) in enumerate([
        (d["left_title"], d["left"], TEAL),
        (d["right_title"], d["right"], AMBER),
    ]):
        l = 0.62 + col * 6.2
        add_rect(s, l, 1.95, 5.95, 3.9, fill=PAPER, line=LINE)
        add_rect(s, l, 1.95, 5.95, 0.05, fill=accent)
        add_text(s, l + 0.26, 2.14, 5.4, 0.3, title, size=13, bold=True, color=INK)
        y = 2.6
        for label, body in items:
            add_text(s, l + 0.26, y, 5.4, 0.26, label, size=11, bold=True,
                     color=RGBColor(0x14, 0x5A, 0x46) if accent == TEAL else RGBColor(0x8A, 0x5B, 0x12))
            add_text(s, l + 0.26, y + 0.235, 5.4, 0.36, body, size=9.6, color=SOFT, line_spacing=1.1)
            y += 0.78
    add_rect(s, 0.62, 6.04, 12.09, 0.54, fill=NAVY)
    add_text(s, 0.86, 6.16, 11.6, 0.34, d["footer_strip"], size=9.5, color=MUTED_ON_DARK, line_spacing=1.1)
    footer(s, index, note=d.get("note", ""))


def slide_closing(d, index):
    s = new_slide(NAVY)
    add_rect(s, 0, 0, 0.16, 7.5, fill=TEAL)
    add_text(s, 0.9, 0.72, 10.5, 0.3, d["eyebrow"], size=11, bold=True, color=TEAL_LIGHT, caps=True)
    add_text(s, 0.9, 1.05, 11.0, 0.9, d["title"], size=46, bold=True, color=PAPER)
    add_text(s, 0.9, 1.9, 11.0, 0.4, d["tagline"], size=17, color=TEAL_LIGHT)
    add_rule(s, 0.9, 2.44, 2.0)
    y = 2.72
    for label, value in d["links"]:
        add_text(s, 0.9, y, 1.6, 0.28, label, size=10.5, bold=True, color=TEAL_LIGHT)
        add_text(s, 2.55, y, 9.9, 0.28, value, size=11.5, color=PAPER)
        y += 0.44
    add_rect(s, 0.9, 4.32, 11.5, 0.012, fill=RGBColor(0x24, 0x40, 0x59))
    add_text(s, 0.9, 4.56, 2.6, 0.26, d["team_title"], size=10, bold=True, color=TEAL_LIGHT)
    add_text(s, 0.9, 4.84, 11.3, 0.3, d["team"], size=11, color=PAPER)
    add_text(s, 0.9, 5.3, 2.6, 0.26, d["ai_title"], size=10, bold=True, color=TEAL_LIGHT)
    add_text(s, 0.9, 5.58, 11.3, 0.7, d["ai"], size=10.5, color=MUTED_ON_DARK, line_spacing=1.2)
    add_text(s, 0.9, 6.72, 11.5, 0.3, d["note"], size=9.5, color=RGBColor(0x5C, 0x74, 0x8A))


BUILDERS = {
    "title": slide_title,
    "content": slide_content,
    "compare": slide_compare,
    "four": slide_four,
    "image-right": slide_image_right,
    "image-full": slide_image_full,
    "gallery": slide_gallery,
    "two-col": slide_two_col,
    "closing": slide_closing,
}

for i, data in enumerate(SLIDES, start=1):
    BUILDERS[data["kind"]](data, i)

prs.save(OUT)
print(f"wrote {OUT} with {len(prs.slides.__iter__.__self__._sldIdLst)} slides")
