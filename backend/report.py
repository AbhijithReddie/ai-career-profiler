"""
Builds the two-page PDF with a career roadmap and a BELLS Tech advertisement.
"""

import logging
import re
from pathlib import Path

from fpdf import FPDF

from pamphlet import CATALOGUE, CONTACT, WHATSAPP, advert_tracks
from roadmaps import roadmap_for

logging.getLogger("fpdf").setLevel(logging.ERROR)     # quiet "missing glyph" notices

FONTS = Path(__file__).parent / "fonts"
FONT = "NotoSans"
# Names and AI text can be in any script: Chinese, Tamil, Telugu and Hindi fall back to these fonts
FALLBACK_FONTS = {"NotoSC": "NotoSansSC-Regular.ttf", "NotoTamil": "NotoSansTamil-Regular.ttf",
                  "NotoTelugu": "NotoSansTelugu-Regular.ttf", "NotoDeva": "NotoSansDevanagari-Regular.ttf"}

INK = (35, 23, 85)
VIOLET = (78, 54, 183)
MUTED = (76, 68, 103)
LILAC = (236, 228, 255)
AQUA = (224, 246, 249)
PEACH = (255, 239, 225)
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
    stages = route["stages"]
    pdf.add_page()
    box(pdf, 0, 0, 210, 297, (248, 246, 255))
    box(pdf, 0, 0, 210, 53, INK)
    pdf.set_draw_color(111, 89, 184)
    pdf.set_line_width(.45)
    for size in (24, 34, 45):
        pdf.ellipse(176 - size / 2, 24 - size / 2, size, size)
    circle(pdf, 174, 22, 4, (169, 147, 255))

    name = (profile.get("name") or "").strip()
    text(pdf, 14, 8, 136, f"{name}’s career roadmap" if name else "Your career roadmap",
         size=10.2, bold=True, colour=(220, 207, 255), lines=1)
    text(pdf, 14, 17, 152, profile["chosen"]["name"], size=22, bold=True, colour=WHITE, lines=2)
    text(pdf, 14, 43, 151, "Singapore career pathways", size=9.3, colour=(220, 207, 255))

    school = route["starting_point"]
    top = 63
    if school:
        box(pdf, 15, 58, 180, 22, LILAC)
        text(pdf, 18, 59.5, 174, school[0], size=9.1, bold=True)
        text(pdf, 18, 65, 174, school[1], size=9.5, colour=MUTED, lines=3)
        top = 85

    bottom = 221
    stride = min(39, (bottom - top) / len(stages))
    pdf.set_draw_color(159, 137, 220)
    pdf.set_line_width(.8)
    pdf.line(19, top + 9, 19, top + (len(stages) - 1) * stride + 9)
    for index, (label, guidance) in enumerate(stages):
        y = top + index * stride
        box(pdf, 29, y, 166, stride - 3.1, WHITE)
        box(pdf, 29, y, 1.6, stride - 3.1, (LILAC, AQUA, PEACH)[index % 3])
        circle(pdf, 15, y + 4, 8, VIOLET)
        text(pdf, 16.25, y + 6, 5.5, str(index + 1), size=8.4, bold=True, colour=WHITE)
        text(pdf, 33, y + 2, 158, label, size=11.5, bold=True)
        text(pdf, 33, y + 8.2, 158, guidance, size=9.55, colour=MUTED, lines=3)

    for index, (label, content, colour) in enumerate([
        ("Do", route["do"], AQUA), ("Don’t", route["dont"], PEACH),
    ]):
        x = 15 + index * 92
        box(pdf, x, 226, 88, 34, colour)
        text(pdf, x + 3, 228.5, 82, label, size=12, bold=True)
        text(pdf, x + 3, 236, 82, content, size=9.3, colour=MUTED, lines=5)

    text(pdf, 14, 265, 181, "Check the current requirements", size=9.3, bold=True)
    for index, (label, url) in enumerate(route["sources"][:3]):
        text(pdf, 14 + index * 61, 271, 59, label, size=8.3, colour=VIOLET, lines=2, link=url)
    text(pdf, 14, 285, 181, "Use this roadmap to plan next steps. Admission, registration and hiring decisions depend on the relevant organisation.",
         size=7.6, colour=MUTED, lines=2)


def advert_page(pdf):
    pdf.add_page()
    box(pdf, 0, 0, 210, 297, (250, 248, 255))
    box(pdf, 0, 0, 210, 102, LILAC)
    box(pdf, 0, 0, 210, 3, VIOLET)
    text(pdf, 14, 12, 150, "BELLS TECH", size=16, bold=True, colour=VIOLET)
    text(pdf, 14, 21, 150, "BELLS Institute of Higher Learning  ·  Singapore", size=9.5, colour=MUTED)
    text(pdf, 14, 33, 143, "Build the skills for\nyour next move", size=29, bold=True, lines=2)
    text(pdf, 14, 68, 126, "Explore hands-on short courses and career transition programmes in technology and digital skills.",
         size=11, colour=MUTED, lines=3)
    pdf.set_draw_color(160, 136, 225)
    pdf.set_line_width(.5)
    for size in (32, 44, 57):
        pdf.ellipse(174 - size / 2, 62 - size / 2, size, size)
    circle(pdf, 164, 52, 20, WHITE)
    circle(pdf, 170, 58, 8, VIOLET)
    circle(pdf, 146, 56, 6, (20, 123, 141))
    circle(pdf, 190, 42, 5, (178, 97, 148))
    circle(pdf, 181, 83, 4, VIOLET)

    text(pdf, 14, 110, 182, "Explore BELLS Tech courses", size=17, bold=True)
    for index, (title, courses) in enumerate(advert_tracks()):
        x = 15 + index % 2 * 92
        y = 124 + index // 2 * 47
        colour = (AQUA, PEACH, LILAC, (238, 232, 252))[index]
        box(pdf, x, y, 88, 43, colour)
        text(pdf, x + 4, y + 3, 80, title, size=12.2, bold=True)
        for course_index, course in enumerate(courses):
            course_y = y + 13 + course_index * 12
            circle(pdf, x + 5, course_y + 1.6, 1.6, VIOLET)
            text(pdf, x + 9, course_y, 73, course["name"], size=9.7, colour=VIOLET, lines=2, link=course["url"])

    box(pdf, 15, 222, 180, 15, WHITE)
    text(pdf, 19, 225, 171, "Check the course page for schedules, entry requirements and funding eligibility.",
         size=9.2, colour=MUTED, lines=2)
    box(pdf, 15, 242, 180, 35, INK)
    text(pdf, 19, 245, 172, "Find a course that fits your goals", size=14, bold=True, colour=WHITE)
    text(pdf, 19, 256, 77, "Browse bellstech.sg/courses", size=10, bold=True, colour=(220, 207, 255), link=CATALOGUE)
    text(pdf, 104, 256, 85, "WhatsApp +65 8087 0497", size=10, bold=True, colour=(199, 244, 247), link=WHATSAPP)
    text(pdf, 19, 265, 171, "2 Leng Kee Road, Thye Hong Centre #04-08, Singapore 159086",
         size=8.8, colour=WHITE, link=CONTACT)
    text(pdf, 14, 284, 182, "Sponsored course guide  /  BELLS Tech", size=8.4, colour=MUTED)


def build_pdf(profile):
    pdf = new_pdf()
    pdf.set_title("Singapore career roadmap | BELLS Tech")
    pdf.set_auto_page_break(False)
    roadmap_page(pdf, profile)
    advert_page(pdf)
    return bytes(pdf.output())
