"""
AI Career Profiler - Flask backend

Endpoints
---------
GET  /api/health               -> check the server is running
GET  /api/about?stage=fresher   -> options for the "About you" step (asked before the game)
POST /api/next                 -> Task 1: next adaptive question, or {"done": true} after 6-7 answers
                                  {"stage": "fresher", "about": {...}, "answers": [{"q": "zombie", "o": 2}, ...]}
POST /api/match                -> AI decides the top 3 careers from a shortlist of the career database
                                  {"stage", "about", "answers"}
POST /api/result               -> Task 1 + 2: build the structured profile and run the AI engine
                                  {"name", "stage", "answers", "about", "career_id", "matches": AI top 3}
POST /api/jobs                 -> Task 3: ranked Singapore jobs for a saved profile
                                  {"profile_id": "..."}
GET  /api/result/<profile_id>  -> a saved result (profile + analysis + jobs)
GET  /r/<profile_id>            -> mobile career pamphlet opened by the QR code
GET  /r/<profile_id>/report.pdf -> the player's PDF career report

If API_KEY is set, every /api/ request (except health and unlock) must either send it in
the "X-API-Key" header (server-side clients) or come from a website listed in ALLOWED_ORIGINS
(the React frontend, which cannot keep a secret). AI endpoints are rate limited per IP, and
if APP_PASSWORD is set the browser must first POST /api/unlock to get an access token. The /r/ report links are
public so phones can open them; each id is a random UUID and links expire after
REPORT_DAYS days.
"""

import os
import time
from datetime import datetime, timedelta, timezone
from flask import Flask, Response, jsonify, render_template, request, url_for
from urllib.parse import quote, quote_plus

import access
import ai_engine
import db
import dream
import guidance
import jobs
import pamphlet
import quiz
import report
import study
from courses import COURSE_CAREERS, POPULAR, courses_for
from roadmaps import roadmap_for, starting_title

app = Flask(__name__)
app.json.sort_keys = False
PUBLIC_BACKEND_URL = os.environ.get("PUBLIC_BACKEND_URL", "")   # the address phones use to reach this server
REPORT_DAYS = int(os.environ.get("REPORT_DAYS", 30))


@app.post("/api/translate")
def translate_career_copy():
    if request.content_length and request.content_length > 30000:
        return jsonify({"error": "Translation request is too large."}), 413
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Invalid translation request."}), 400
    language, texts = payload.get("language"), payload.get("texts")
    if (not isinstance(language, str) or language not in ai_engine.TRANSLATION_LANGUAGES
            or not isinstance(texts, list) or not 1 <= len(texts) <= 10
            or any(not isinstance(text, str) or not 1 <= len(text) <= 600 for text in texts)):
        return jsonify({"error": "Invalid translation request."}), 400
    if not os.environ.get("GROQ_API_KEY"):
        return jsonify({"error": "Live translation is unavailable."}), 503
    try:
        return jsonify({"translations": ai_engine.translate_career_text(texts, language)})
    except Exception:
        app.logger.warning("Career guidance translation failed.")
        return jsonify({"error": "Live translation is unavailable."}), 503


STAGES = {
    "student": "Student",
    "fresher": "Fresh graduate",
    "working": "Working professional",
    "switcher": "Working professional thinking of switching careers",
}


# Work experience implied by each life stage on the About-you page: (summary, years)
STAGE_EXPERIENCE = {
    "early": ("Under 5 years of work experience", 2),
    "mid": ("5-15 years of work experience", 8),
    "senior": ("15+ years of work experience", 15),
    "returner": ("Returning to work after a career break or between roles", 5),
    "experienced": ("3+ years of work experience", 4),
}


# ---------- Access rules (see access.py) ----------

app.before_request(access.check_access)
app.after_request(access.add_headers)


def json_body():
    """The request's JSON object, or {} if it is missing or not an object."""
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


@app.get("/")
@app.get("/api/health")
def health():
    return jsonify({
        "status": "ok",
        "database": "supabase" if db.supabase else "in-memory",
        "ai": "groq" if os.environ.get("GROQ_API_KEY") else "fallback",
        "locked": bool(access.APP_PASSWORD),
    })


@app.post("/api/unlock")
def unlock():
    """Check the site password on the server and give the browser an access token."""
    token = access.check_password(json_body().get("password", ""))
    if token:
        return jsonify({"token": token})
    time.sleep(1)                                 # slow down password guessing
    return jsonify({"error": "Wrong password."}), 401


# ---------- Task 1: adaptive assessment ----------

@app.get("/api/about")
def about_step():
    stage = request.args.get("stage")
    flow = request.args.get("flow")
    if flow in study.FLOWS:
        options = {"study": study.options()}
    elif flow == guidance.FLOW:
        options = {"education": quiz.EDUCATION, "field": quiz.FIELDS, "stages": guidance.STAGE_CHOICES,
                   "stage_education": guidance.STAGE_EDUCATION, "education_only_stage": guidance.EDUCATION_ONLY}
    else:
        if stage not in STAGES:
            return jsonify({"error": "Invalid stage."}), 400
        options = quiz.about_options(stage)
    items = guidance.items_for(flow)
    if items:
        options["art_sequence"] = [item[1] for item in items]
    return jsonify(options)


@app.post("/api/next")
def next_question():
    data = json_body()
    stage = data.get("stage")
    answers = data.get("answers", [])
    about = data.get("about")
    items = guidance.items_for(data.get("flow"))
    if items:
        _, error = booth_input(stage, about, answers, items, data.get("flow"))
        if error:
            return jsonify({"error": error}), 400
        if len(answers) == len(items):
            return jsonify({"done": True})
        return jsonify({"done": False, "number": len(answers) + 1, "max": len(items),
                        "question": guidance.question_at(len(answers), items),
                        "next_art_id": items[len(answers) + 1][1] if len(answers) + 1 < len(items) else None})
    error = quiz.check_answers(answers, stage) or (about is not None and quiz.check_about(about, stage))
    if error:
        return jsonify({"error": error}), 400

    if quiz.is_finished(answers, about):
        return jsonify({"done": True, "traits": quiz.top_traits(answers)})

    question = quiz.pick_next_question(answers, stage, about)
    return jsonify({"done": False, "number": len(answers) + 1, "max": quiz.MAX_QUESTIONS,
                    "question": quiz.public_question(question)})


@app.post("/api/match")
def match_careers():
    """The AI decides the top 3 careers from a shortlist of realistic careers in the database."""
    data = json_body()
    stage = data.get("stage")
    answers = data.get("answers", [])
    about = data.get("about")
    flow = data.get("flow")
    items = guidance.items_for(flow)
    if items:
        simple_intake = flow in (guidance.FLOW, *study.FLOWS)
        about, error = booth_input(stage, about, answers, items, flow, complete=True)
        if error:
            return jsonify({"error": error}), 400
        player = player_summary(stage, about, answers, booth_items=items, simple_intake=simple_intake)
        matches = guidance.suggestions(answers, about, stage, player["skills"], items,
                                       extended_pathways=flow in study.EXTENDED_FLOWS)
        context = [flow, stage, about]
        return jsonify({"matches": matches, "limited_experience": guidance.limited_experience(answers, items),
                        "signature": access.sign_matches(matches, answers, context)})
    error = quiz.check_about(about, stage) or quiz.check_answers(answers, stage)
    if error:
        return jsonify({"error": error}), 400
    if not quiz.is_finished(answers, about):
        return jsonify({"error": "Please finish the questions first."}), 400

    candidates = quiz.shortlist(answers, about)
    matches, ai_used = ai_engine.ai_match(player_summary(stage, about, answers), candidates)
    return jsonify({"matches": matches, "ai_used": ai_used, "traits": quiz.top_traits(answers),
                    "dream": quiz.dream_career(answers, about, matches),
                    "signature": access.sign_matches(matches, answers)})


def booth_input(stage, about, answers, items, flow, complete=False):
    if flow in study.FLOWS:
        try:
            about = {"study": study.normalize(about, stage)}
        except ValueError as error:
            return None, str(error)
        if not guidance.valid_answers(answers, items):
            return None, "Invalid answers."
        if complete and len(answers) != len(items):
            return None, "Please finish the quiz first."
        return about, None
    simple_intake = flow == guidance.FLOW
    error = booth_error(stage, about, answers, items, simple_intake=simple_intake, complete=complete)
    if error:
        return None, error
    if simple_intake:
        about = {"education": about["education"], "field": about["field"]}
    return about, None


def booth_error(stage, about, answers, items, *, simple_intake=False, complete=False):
    if not isinstance(stage, str) or (not simple_intake and stage not in STAGES):
        return "Invalid stage."
    if not guidance.valid_answers(answers, items):
        return "Invalid answers."
    if complete and len(answers) != len(items):
        return "Please finish the quiz first."
    if not simple_intake:
        return quiz.check_about(about, stage)
    error = quiz.check_education(about)
    if error:
        return error
    if about["education"] in guidance.STAGE_EDUCATION:
        if stage not in guidance.STAGE_CHOICES:
            return "Please choose your current status."
    elif stage != guidance.EDUCATION_ONLY:
        return "Invalid stage."
    return None


def player_summary(stage, about, answers, booth_items=None, simple_intake=False):
    """Who the player is: education, experience, skills, game answers and trait scores."""
    # Skills the player tapped, plus any they typed (comma separated)
    skills = [skill.strip() for skill in about.get("skills", []) if skill.strip()]
    for extra in str(about.get("other_skills", ""))[:200].split(","):
        if extra.strip() and extra.strip().lower() not in [skill.lower() for skill in skills]:
            skills.append(extra.strip()[:40])

    stage_label = (guidance.STAGE_LABELS if simple_intake else STAGES).get(stage, "")
    if simple_intake:
        info = about.get("study", {})
        experience = {"summary": STAGE_EXPERIENCE.get(stage, ("", 0))[0], "years": STAGE_EXPERIENCE.get(stage, ("", 0))[1],
                      "current_role": info.get("role", "")}
    elif stage in ["working", "switcher"]:
        experience = {"summary": quiz.YEARS[about["years"]] + " of work experience",
                      "years": quiz.YEARS_NUMBER[about["years"]],
                      "current_role": str(about.get("role", "")).strip()[:60]}
    else:
        experience = {"summary": quiz.EARLY_EXPERIENCE[about["experience"]], "years": 0, "current_role": ""}

    readable_answers = guidance.readable_answers(answers, booth_items) if booth_items else [
        {"question": quiz.QUESTIONS_BY_ID[answer["q"]]["text"],
         "answer": quiz.QUESTIONS_BY_ID[answer["q"]]["options"][answer["o"]]["label"]}
        for answer in answers
    ]

    return {
        "stage_label": stage_label,
        "education": (study.profile_education(about["study"]) if "study" in about else
                      {"level": quiz.EDUCATION[about["education"]], "field": quiz.FIELDS[about["field"]]}),
        "skills": skills,
        "experience": experience,
        "interests": {} if booth_items else quiz.trait_scores(answers),
        "answers": readable_answers,
    }


def clean_client_matches(items, traits, about):
    """The AI's top 3 (sent back by the frontend). Only known careers, scores 0-100, short reasons."""
    matches = []
    for item in items if isinstance(items, list) else []:
        if not isinstance(item, dict) or item.get("id") not in quiz.CAREERS or len(matches) == 3:
            continue
        if item["id"] in [match["id"] for match in matches]:
            continue
        card = quiz.career_card(item["id"], traits, about)
        try:
            card["fit"] = max(0, min(100, int(item.get("fit", card["fit"]))))
        except (TypeError, ValueError):
            pass
        card["reason"] = str(item.get("reason", ""))[:250]
        matches.append(card)
    return matches


def build_profile(data):
    """Turn the About-you answers, game answers and the AI's career picks into the structured profile."""
    stage = data["stage"]
    answers = data["answers"]
    about = data["about"]
    traits = quiz.player_traits(answers)
    player = player_summary(stage, about, answers)

    picked = clean_client_matches(data.get("matches"), traits, about)
    if not picked:
        picked = ai_engine.fallback_matches(quiz.shortlist(answers, about))

    # Overall fit = 70% AI match score + 30% skills already in hand
    matches = [{**match, **quiz.career_fit(match["id"], match["fit"], player["skills"])} for match in picked]

    chosen = next((match for match in matches if match["id"] == data["career_id"]), None)
    if chosen is None:
        card = quiz.career_card(data["career_id"], traits, about)
        chosen = {**card, "reason": "", **quiz.career_fit(data["career_id"], card["fit"], player["skills"])}
        matches = [chosen] + matches[:2]

    chosen["route"] = quiz.CAREERS[chosen["id"]]["route"]   # the usual way into this career

    return {
        "name": str(data.get("name", ""))[:40].strip(),
        "stage": stage,
        **player,
        "soft_skills": quiz.soft_skill_scores(answers),
        "matches": matches,
        "chosen": chosen,
    }


# ---------- Task 2: AI career engine ----------

@app.post("/api/result")
def create_result():
    data = json_body()
    stage = data.get("stage")
    answers = data.get("answers", [])
    items = guidance.items_for(data.get("flow"))
    if items:
        return create_booth_result(data, stage, answers, items)

    error = quiz.check_about(data.get("about"), stage)
    if error:
        return jsonify({"error": error}), 400
    if quiz.check_answers(answers, stage) or not quiz.is_finished(answers, data["about"]):
        return jsonify({"error": "Please finish the quiz first."}), 400
    if data.get("career_id") not in quiz.CAREERS:
        return jsonify({"error": "Invalid career."}), 400
    # Only accept career picks that this server made in /api/match (signed), never edited ones
    if not access.matches_signed(data.get("matches"), answers, data.get("signature")):
        return jsonify({"error": "Your session has expired. Please play again."}), 400

    profile = build_profile(data)
    analysis = ai_engine.career_story(profile)
    return save_report(profile, analysis)


def create_booth_result(data, stage, answers, items):
    flow = data["flow"]
    simple_intake = flow in (guidance.FLOW, *study.FLOWS)
    about, error = booth_input(stage, data.get("about"), answers, items, flow, complete=True)
    if error:
        return jsonify({"error": error}), 400
    player = player_summary(stage, about, answers, booth_items=items, simple_intake=simple_intake)
    matches = guidance.suggestions(answers, about, stage, player["skills"], items,
                                   extended_pathways=flow in study.EXTENDED_FLOWS)
    if not access.matches_signed(matches, answers, data.get("signature"), [data["flow"], stage, about]):
        return jsonify({"error": "Your session has expired. Please play again."}), 400
    chosen = next((match for match in matches if match["id"] == data.get("career_id")), None)
    if chosen is None:
        return jsonify({"error": "Please choose one of your suggested careers."}), 400
    profile = {"name": str(data.get("name", ""))[:40].strip(), "stage": stage, **player,
               "matches": matches, "chosen": chosen}
    analysis = {"headline": "A role to explore based on your answers.",
                "summary": "Use the roadmap to check what the role involves and how to test your interest.",
                "careers": [], "strengths": [], "ai_used": False}
    if simple_intake:
        profile["career_skills"] = quiz.CAREERS[chosen["id"]]["skills"]
    if flow in (*study.FLOWS, guidance.FLOW, guidance.REVEAL_FLOW):
        message = ai_engine.booth_reveal_message(profile)
        if message:
            analysis.update(reveal_message=message, ai_used=True)
    return save_report(profile, analysis)


# ---------- Dream Path: the player already has a career in mind ----------

@app.get("/api/careers")
def career_list():
    careers = dream.catalogue()
    used = {career["category"] for career in careers}
    return jsonify({"categories": {id_: name for id_, name in quiz.CATEGORIES.items() if id_ in used},
                    "careers": careers, "popular": POPULAR})


def dream_input(data):
    """Check the About-you answers and the chosen career for the Dream Path."""
    stage = data.get("stage")
    if data.get("career_id") not in COURSE_CAREERS:
        return None, "Please choose a career."
    try:
        return {"study": study.normalize(data.get("about"), stage)}, None
    except ValueError as error:
        return None, str(error)


@app.post("/api/dream/quiz")
def dream_quiz():
    data = json_body()
    _, error = dream_input(data)
    if error:
        return jsonify({"error": error}), 400
    name = dream.display_name(data["career_id"], data.get("title"))
    questions, ai_used = dream.skill_check(data["career_id"], data["stage"], name)
    return jsonify({"questions": questions, "ai_used": ai_used})


@app.post("/api/dream/result")
def dream_result():
    data = json_body()
    about, error = dream_input(data)
    if error:
        return jsonify({"error": error}), 400
    score, total = data.get("score", 0), data.get("total", 0)
    if type(score) is not int or type(total) is not int or total not in (0, dream.QUESTIONS) or not 0 <= score <= total:
        return jsonify({"error": "Invalid score."}), 400
    stage, career_id = data["stage"], data["career_id"]
    player = player_summary(stage, about, [], simple_intake=True)
    player["interests"] = {}
    chosen = guidance.career_entry(career_id, about, stage)
    chosen["name"] = dream.display_name(career_id, data.get("title"))
    chosen["evidence_option"], chosen["evidence_type"] = "", "dream"
    profile = {"name": str(data.get("name", ""))[:40].strip(), "stage": stage, **player,
               "matches": [chosen], "chosen": chosen, "career_skills": quiz.CAREERS[career_id]["skills"],
               "dream": {"score": score, "total": total, **dream.readiness(score, total)},
               "nearby": dream.nearby(career_id)}
    analysis = {"headline": f"Your path to becoming {dream.a(chosen['name'])}.",
                "summary": "Follow the roadmap one stage at a time and test your interest early.",
                "reveal_message": dream.message(chosen["name"], score, total),
                "careers": [], "strengths": [], "ai_used": False}
    return save_report(profile, analysis)


def save_report(profile, analysis):
    route = roadmap_for(profile)
    next_milestone = starting_title(route)
    steps = ([route["starting_point"]] if route["starting_point"] else []) + list(route["stages"])
    roadmap = {"steps": [{"title": title, "detail": detail} for title, detail in steps][:5],
               "do": route.get("do", ""), "dont": route.get("dont", "")}
    try:
        profile_id = db.save_result(profile, analysis, REPORT_DAYS)
    except Exception as error:     # keep the player's plan even if the database is down
        print("Could not save the result:", error)
        return jsonify({"profile_id": None, "profile": profile, "analysis": analysis,
                        "next_milestone": next_milestone, "roadmap": roadmap, "report_url": None})
    base = (PUBLIC_BACKEND_URL or request.host_url).rstrip("/")
    return jsonify({"profile_id": profile_id, "profile": profile, "analysis": analysis, "next_milestone": next_milestone,
                    "roadmap": roadmap, "report_url": f"{base}/r/{profile_id}"})


# ---------- Task 3: job matching ----------

@app.post("/api/jobs")
def job_matches():
    data = json_body()
    row = find_row(data.get("profile_id", ""))
    if row is None:
        return jsonify({"error": "Result not found"}), 404

    result = jobs.find_jobs(row["profile"])
    try:
        db.save_job_matches(row["id"], result)
    except Exception as error:          # still show the jobs; the PDF just won't list them
        print("Could not save job matches:", error)
    return jsonify(result)


@app.get("/api/result/<profile_id>")
def get_result(profile_id):
    row = find_row(profile_id)
    if row is None:
        return jsonify({"error": "Result not found"}), 404
    return jsonify({"profile_id": row["id"], "profile": row["profile"], "analysis": row["analysis"],
                    "jobs": row.get("jobs")})


def find_row(profile_id):
    try:
        return db.get_result(profile_id)
    except Exception:
        return None  # e.g. not a valid id


# ---------- QR code report links (opened on the player's phone) ----------

def report_row(profile_id):
    """The saved result for a report link, or an error page if it is missing or expired."""
    row = find_row(profile_id)
    if row is None:
        return None, ("<h2 style='font-family:Arial'>Report not found.</h2>", 404)
    created = row.get("created_at")
    if created and datetime.fromisoformat(str(created).replace("Z", "+00:00")) < \
            datetime.now(timezone.utc) - timedelta(days=REPORT_DAYS):
        return None, ("<h2 style='font-family:Arial'>This report link has expired.</h2>", 410)
    return row, None


def file_name(row):
    return f"Career_Report_{(row['profile']['name'] or 'Me').replace(' ', '_')}.pdf"


def ascii_file_name(row):
    """A plain-ASCII version for old browsers (headers cannot carry other characters)."""
    name = "".join(char for char in file_name(row) if char.isascii() and (char.isalnum() or char in "._-"))
    return name if name != "Career_Report_.pdf" else "Career_Report.pdf"


@app.get("/r/<profile_id>")
def report_page(profile_id):
    row, error = report_row(profile_id)
    if error:
        return error
    profile, story = row["profile"], row["analysis"]
    chosen = profile["chosen"]
    job_data = row.get("jobs") or {}
    job_search = pamphlet.safe_job_url(job_data.get("search_url")) or (
        "https://www.mycareersfuture.gov.sg/search?search=" + quote_plus(chosen["name"])
    )
    roadmap = roadmap_for(profile)
    show_start = roadmap["starting_point"] and not (chosen.get("pathway") or {}).get("requirement")
    steps = ([roadmap["starting_point"]] if show_start else []) + list(roadmap["stages"])
    skills = profile.get("career_skills") or quiz.CAREERS.get(chosen["id"], {}).get("skills", [])
    page = render_template(
        "pamphlet.html", profile=profile, story=story, chosen=chosen, roadmap=roadmap,
        steps=steps[:4], skills=skills, courses=courses_for(chosen["id"]),
        guidance_link=(
            "https://www.myskillsfuture.gov.sg/content/student/en/preu/help/user-guides.html"
            if profile.get("stage") == "student" else
            "https://www.life.gov.sg/guides/support-for-your-job-search/get-career-advice-and-coaching"
        ),
        job_search=job_search, pdf_url=url_for("report_pdf", profile_id=profile_id),
    )
    return Response(page, mimetype="text/html", headers={"Cache-Control": "private, no-store"})


@app.get("/r/<profile_id>/report.pdf")
def report_pdf(profile_id):
    row, error = report_row(profile_id)
    if error:
        return error
    pdf = report.build_pdf(row["profile"])
    return Response(pdf, mimetype="application/pdf",
                    headers={"Cache-Control": "private, no-store",
                             "Content-Disposition": f'attachment; filename="{ascii_file_name(row)}"; '
                                                    f"filename*=UTF-8''{quote(file_name(row))}"})


if __name__ == "__main__":
    # HOST=0.0.0.0 lets phones on the same Wi-Fi reach this server for local QR testing
    app.run(host=os.environ.get("HOST", "127.0.0.1"), port=int(os.environ.get("PORT", 5000)))
