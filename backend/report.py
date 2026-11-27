"""
Builds the downloadable career report (PDF): profile, AI analysis and job matches.
"""

from datetime import date

from fpdf import FPDF

BLUE = (37, 125, 224)
NAVY = (11, 61, 145)
DARK = (25, 25, 25)
GREY = (102, 102, 102)
LIGHT = (230, 240, 252)
GREEN = (30, 107, 58)
RED = (155, 28, 28)

# The built-in PDF fonts only support basic characters
REPLACE = {"‘": "'", "’": "'", "“": '"', "”": '"', "–": "-",
           "—": "-", "•": "-", "…": "...", " ": " ", "→": "->"}


def clean(text):
    """Swap smart punctuation and drop emojis (the PDF font cannot draw them)."""
    text = str(text)
    for old, new in REPLACE.items():
        text = text.replace(old, new)
    text = text.encode("latin-1", "ignore").decode("latin-1")
    return " ".join(text.split())


def heading(pdf, text):
    if pdf.get_y() > 255:
        pdf.add_page()
    pdf.ln(3)
    pdf.set_font("Helvetica", "B", 12.5)
    pdf.set_text_color(*NAVY)
    pdf.cell(0, 7, clean(text), new_x="LMARGIN", new_y="NEXT")
    pdf.set_draw_color(*BLUE)
    pdf.set_line_width(0.6)
    pdf.line(pdf.l_margin, pdf.get_y(), pdf.l_margin + 22, pdf.get_y())
    pdf.ln(2.5)


def body(pdf, text, bold=False, size=10, color=DARK):
    pdf.set_font("Helvetica", "B" if bold else "", size)
    pdf.set_text_color(*color)
    pdf.multi_cell(0, 5.2, clean(text), align="L", new_x="LMARGIN", new_y="NEXT")


def bar(pdf, percent):
    y = pdf.get_y() + 0.3
    pdf.set_fill_color(*LIGHT)
    pdf.rect(pdf.l_margin, y, 180, 2.2, "F")
    pdf.set_fill_color(*BLUE)
    pdf.rect(pdf.l_margin, y, 180 * max(0, min(100, percent)) / 100, 2.2, "F")
    pdf.ln(3.8)


def build_pdf(profile, story, job_data=None):
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=14)
    pdf.add_page()
    chosen = profile["chosen"]
    reasons = {item["id"]: item for item in story["careers"]}

    # ---------- Header ----------
    pdf.set_fill_color(*NAVY)
    pdf.rect(0, 0, 210, 44, "F")
    pdf.set_xy(15, 9)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(200, 220, 250)
    pdf.cell(0, 5, clean(f"AI CAREER PROFILER  |  {profile['name'] or 'Your'} career report  |  "
                         f"{date.today().strftime('%d %B %Y')}"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_x(15)
    pdf.set_font("Helvetica", "B", 22)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 12, clean(chosen["name"]), new_x="LMARGIN", new_y="NEXT")
    pdf.set_x(15)
    pdf.set_font("Helvetica", "I", 11)
    pdf.cell(0, 6, clean(story["headline"]))
    pdf.set_y(51)

    body(pdf, f"Overall fit {chosen['overall_fit']}%   |   AI match {chosen['personality_fit']}%   |   "
              f"Skills ready {chosen['skills_ready']}%", bold=True, color=BLUE)
    if chosen.get("path"):
        body(pdf, f"Path from your education: {chosen['path']['label'].split(' ', 1)[1]} - {chosen['path']['note']}")

    # ---------- Profile (Task 1) ----------
    heading(pdf, "Your profile")
    body(pdf, f"Stage: {profile['stage_label']}   |   Education: {profile['education']['level']} "
              f"({profile['education']['field']})")
    experience = profile["experience"]["summary"]
    if profile["experience"]["current_role"]:
        experience += f" - {profile['experience']['current_role']}"
    body(pdf, f"Experience: {experience}")
    body(pdf, "Skills: " + (", ".join(profile["skills"]) or "None listed yet"))
    body(pdf, "Top interests: " + ", ".join(f"{clean(t)} {s}%" for t, s in list(profile["interests"].items())[:3]))
    body(pdf, "Top soft skills: " + ", ".join(f"{t} {s}%" for t, s in list(profile["soft_skills"].items())[:4]))

    # ---------- AI analysis (Task 2) ----------
    heading(pdf, "Who you are")
    body(pdf, story["summary"])
    pdf.ln(1)
    for strength in story["strengths"]:
        body(pdf, strength["title"], bold=True, size=10)
        body(pdf, strength["detail"], size=9.5, color=GREY)
    pdf.ln(1)
    body(pdf, "Transferable skills: " + ", ".join(story["transferable_skills"]))

    heading(pdf, f"Your skill gap for {chosen['name']}")
    body(pdf, "You have: " + (", ".join(chosen["have_skills"]) or "None yet"), color=GREEN)
    plan = {item["skill"]: item["how"] for item in story["gap_plan"]}
    for skill in chosen["missing_skills"]:
        body(pdf, f"To build - {skill}: {plan.get(skill, '')}", size=9.5, color=RED)

    heading(pdf, "Your learning roadmap")
    for step in story["roadmap"]:
        body(pdf, step["step"], bold=True)
        body(pdf, step["action"], size=9.5)
    pdf.ln(1)
    body(pdf, "Getting started in Singapore: " + story["singapore_tip"], size=9.5, color=GREY)

    heading(pdf, "Your top career matches")
    for match in profile["matches"]:
        pdf.set_font("Helvetica", "B", 10.5)
        pdf.set_text_color(*DARK)
        pdf.cell(130, 6, clean(match["name"]))
        pdf.set_text_color(*BLUE)
        pdf.cell(0, 6, f"{match['overall_fit']}% fit", align="R", new_x="LMARGIN", new_y="NEXT")
        bar(pdf, match["overall_fit"])
        body(pdf, f"AI match {match['personality_fit']}%  |  Skills ready {match['skills_ready']}%  |  "
                  f"To build: {', '.join(match['missing_skills'][:3]) or 'none'}", size=8.5, color=GREY)
        body(pdf, reasons.get(match["id"], {}).get("why", ""), size=9.5)
        pdf.ln(1.5)

    # ---------- Job matches (Task 3) ----------
    if job_data:
        heading(pdf, "Real jobs in Singapore for you")
        if not job_data["jobs"]:
            body(pdf, f"{job_data.get('message', '')} Search: {job_data['search_url']}", size=9.5)
        for job in job_data["jobs"][:6]:
            if pdf.get_y() > 262:
                pdf.add_page()
            salary = (f"S${job['salary_min']:,} - S${job['salary_max']:,}"
                      if job["salary_min"] and job["salary_max"] else "Salary not shown")
            body(pdf, f"{job['title']}  ({job['match_score']}% match)", bold=True)
            body(pdf, f"{job['company']}  |  {salary}  |  {job['min_experience'] or 0}+ yrs", size=9, color=GREY)
            body(pdf, "Matched: " + (", ".join(job["matched_skills"][:5]) or "-") + "   |   To build: "
                      + (", ".join(job["missing_skills"][:4]) or "-"), size=9)
            pdf.set_font("Helvetica", "U", 9)
            pdf.set_text_color(*BLUE)
            pdf.cell(0, 5, "Apply on MyCareersFuture", link=job["url"], new_x="LMARGIN", new_y="NEXT")
            pdf.ln(1.5)

    pdf.ln(3)
    note = "AI analysis" if story.get("ai_used") else "Analysis from our career guide"
    body(pdf, f"{note} based on your answers. Job listings come from MyCareersFuture.gov.sg and change daily. "
              "Use this report as a starting point.", size=8, color=GREY)

    return bytes(pdf.output())
