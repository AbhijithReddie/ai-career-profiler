"""
Builds the one-page PDF career roadmap opened from the QR code.
"""

import logging
import re
from pathlib import Path

from fpdf import FPDF

import quiz
from courses import courses_for
from roadmaps import roadmap_for

logging.getLogger("fpdf").setLevel(logging.ERROR)     # quiet "missing glyph" notices

FONTS = Path(__file__).parent / "fonts"
FONT = "NotoSans"
# Names and AI text can be in any script: Chinese, Tamil, Telugu and Hindi fall back to these fonts
FALLBACK_FONTS = {"NotoSC": "NotoSansSC-Regular.ttf", "NotoTamil": "NotoSansTamil-Regular.ttf",
                  "NotoTelugu": "NotoSansTelugu-Regular.ttf", "NotoDeva": "NotoSansDevanagari-Regular.ttf"}

INK = (20, 35, 58)
VIOLET = (29, 53, 87)
MUTED = (74, 85, 104)
LILAC = (238, 242, 246)
AQUA = (230, 242, 241)
PEACH = (246, 241, 231)
WHITE = (255, 255, 255)

# Emojis and symbols no font here can draw
NO_FONT = re.compile("[\U0001F000-\U0001FFFF\u2600-\u27BF\u2B00-\u2BFF\uFE00-\uFE0F\u200D\u20E3]")


def clean(text):
    """Drop emojis (no emoji font in the PDF) and tidy the spaces."""
    text = NO_FONT.sub("", str(text))
    return " ".join(text.split())


def new_pdf():
    pdf = FPDF()
    pdf.add_font(FONT, "", FONTS / "NotoSans-Regular.ttf")
    pdf.add_font(FONT, "B", FONTS / "NotoSans-Bold.ttf")
    pdf.add_font(FONT, "I", FONTS / "NotoSans-Italic.ttf")
    for family, file in FALLBACK_FONTS.items():
        pdf.add_font(family, "", FONTS / file)
    pdf.set_fallback_fonts(list(FALLBACK_FONTS), exact_match=False)
    try:
        pdf.set_text_shaping(True)        # joins Tamil, Telugu and Hindi letters correctly
    except Exception:                     # uharfbuzz not installed: text still prints, unshaped
        pass
    return pdf


def box(pdf, x, y, w, h, colour):
    pdf.set_fill_color(*colour)
    pdf.rect(x, y, w, h, "F")


def text(pdf, x, y, width, value, *, size=10, bold=False, colour=INK, lines=1, link=""):
    """Lay out bounded text so long generated prose never overlaps another card."""
    value = clean(value)
    style = "B" if bold else ""
    pdf.set_font(FONT, style, size)
    pdf.set_text_color(*colour)
    line_height = size * 0.44
    wrapped = pdf.multi_cell(width, line_height, value, align="L", dry_run=True, output="LINES")
    if len(wrapped) > lines:
        limit = wrapped[lines - 1].rstrip(".,; ")
        while limit and pdf.get_string_width(limit + "…") > width - 2 * pdf.c_margin:
            limit = limit[:-1]
        wrapped = [*wrapped[:lines - 1], limit + "…"]
    pdf.set_xy(x, y)
    pdf.multi_cell(width, line_height, "\n".join(wrapped), align="L", new_x="LEFT", new_y="NEXT", link=link)


def circle(pdf, x, y, diameter, fill):
    pdf.set_fill_color(*fill)
    pdf.ellipse(x, y, diameter, diameter, "F")


def roadmap_page(pdf, profile):
    route = roadmap_for(profile)
    chosen = profile["chosen"]
    pathway = chosen.get("pathway") or {}
    pdf.add_page()
    box(pdf, 0, 0, 210, 297, (246, 247, 249))
    box(pdf, 0, 0, 210, 50, INK)
    box(pdf, 0, 50, 210, 1.2, (15, 110, 106))      # thin teal rule under the header

    name = (profile.get("name") or "").strip()
    text(pdf, 14, 8, 136, f"{name}’s career roadmap" if name else "Your career roadmap",
         size=10.2, bold=True, colour=(200, 215, 230), lines=1)
    text(pdf, 14, 17, 152, chosen["name"], size=22, bold=True, colour=WHITE, lines=2)
    dream = profile.get("dream") or {}
    note = (f"Skill check {dream['score']}/{dream['total']} · {dream['label']}" if dream.get("total")
            else "AI Career Coach · your next steps")
    text(pdf, 14, 40, 151, note, size=9.3, colour=(200, 215, 230))

    top = 58
    first = None
    if pathway.get("requirement"):
        first = ("Before you start", f"{pathway['requirement']} {pathway.get('title', '')}: {pathway.get('detail', '')}")
    elif route["starting_point"]:
        first = route["starting_point"]
    if first:
        box(pdf, 15, top, 180, 24, AQUA)
        text(pdf, 18, top + 2, 174, first[0], size=10, bold=True)
        text(pdf, 18, top + 8, 174, first[1], size=9.3, colour=MUTED, lines=3)
        top += 29

    text(pdf, 14, top, 180, "Your next steps", size=13, bold=True)
    top += 9
    stages = list(route["stages"])[:4]
    stride = 21
    pdf.set_draw_color(150, 165, 185)
    pdf.set_line_width(.8)
    pdf.line(19, top + 8, 19, top + (len(stages) - 1) * stride + 8)
    for index, (label, guidance) in enumerate(stages):
        y = top + index * stride
        box(pdf, 29, y, 166, stride - 3, WHITE)
        circle(pdf, 15, y + 4, 8, VIOLET)
        text(pdf, 16.25, y + 6, 5.5, str(index + 1), size=8.4, bold=True, colour=WHITE)
        text(pdf, 33, y + 2, 158, label, size=11, bold=True)
        text(pdf, 33, y + 7.5, 158, guidance, size=9, colour=MUTED, lines=3)
    top += len(stages) * stride + 4

    skills = profile.get("career_skills") or quiz.CAREERS.get(chosen["id"], {}).get("skills", [])
    if skills:
        text(pdf, 14, top, 180, "Skills to build", size=13, bold=True)
        pdf.set_font(FONT, "B", 9.5)
        x, y = 15, top + 9
        for skill in skills[:6]:
            width = pdf.get_string_width(clean(skill)) + 10
            if x + width > 195:
                x, y = 15, y + 10
            box(pdf, x, y, width, 8, LILAC)
            text(pdf, x + 3, y + 1.6, width - 4, skill, size=9.5, bold=True)
            x += width + 4
        top = y + 15

    for index, (label, content, colour) in enumerate([
        ("Do", route["do"], AQUA), ("Watch out", route["dont"], PEACH),
    ]):
        x = 15 + index * 92
        box(pdf, x, top, 88, 23, colour)
        text(pdf, x + 3, top + 2.5, 82, label, size=11.5, bold=True)
        text(pdf, x + 3, top + 8.5, 82, content, size=9, colour=MUTED, lines=3)
    top += 27

    offered = courses_for(chosen["id"])
    if offered:
        text(pdf, 14, top, 181, "Courses that can help", size=13, bold=True)
        top += 8
        for index, course in enumerate(offered[:2]):
            x = 15 + index * 92
            box(pdf, x, top, 88, 14, LILAC)
            text(pdf, x + 3, top + 2, 82, course["kind"].upper(), size=7.4, bold=True, colour=(15, 110, 106))
            text(pdf, x + 3, top + 5.8, 82, course["name"], size=9, bold=True, colour=VIOLET, lines=2,
                 link=course["url"])
        top += 18

    text(pdf, 14, top, 181, "Check the current requirements", size=9.3, bold=True)
    for index, (label, url) in enumerate(route["sources"][:3]):
        text(pdf, 14 + index * 61, top + 6, 59, label, size=8.3, colour=VIOLET, lines=2, link=url)
    text(pdf, 14, 285, 181, "A starting point, not a decision. Admission, registration and hiring depend on the relevant organisation.",
         size=7.6, colour=MUTED, lines=2)


def build_pdf(profile):
    pdf = new_pdf()
    pdf.set_title(f"{clean(profile['chosen']['name'])} roadmap | AI Career Coach")
    pdf.set_auto_page_break(False)
    roadmap_page(pdf, profile)
    return bytes(pdf.output())
