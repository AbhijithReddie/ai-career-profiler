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
GET  /r/<profile_id>            -> mobile page opened by the QR code (starts the download)
GET  /r/<profile_id>/report.pdf -> the player's PDF career report

If API_KEY is set, every /api/ request (except health and unlock) must either send it in
the "X-API-Key" header (server-side clients) or come from a website listed in ALLOWED_ORIGINS
(the React frontend, which cannot keep a secret). AI endpoints are rate limited per IP, and
if APP_PASSWORD is set the browser must first POST /api/unlock to get an access token. The /r/ report links are
public so phones can open them; each id is a random UUID and links expire after
REPORT_DAYS days.
"""

import hashlib
import hmac
import os
import time
from datetime import datetime, timedelta, timezone
from html import escape

from flask import Flask, Response, jsonify, request

import ai_engine
import db
import jobs
import quiz
import report

app = Flask(__name__)
app.json.sort_keys = False
API_KEY = os.environ.get("API_KEY")
PUBLIC_BACKEND_URL = os.environ.get("PUBLIC_BACKEND_URL", "")   # the address phones use to reach this server
REPORT_DAYS = int(os.environ.get("REPORT_DAYS", 30))

STAGES = {
    "student": "Student",
    "fresher": "Fresh graduate",
    "working": "Working professional",
    "switcher": "Working professional thinking of switching careers",
}


# ---------- Access rules for the browser (React) frontend ----------
# A React app runs in the visitor's browser, so it cannot keep a secret API key.
# Instead: only our own website may call the API (CORS), the AI endpoints are rate limited,
# and the optional site password is checked here on the server.

ALLOWED_ORIGINS = [origin.strip().rstrip("/") for origin in os.environ.get("ALLOWED_ORIGINS", "").split(",")
                   if origin.strip()]
APP_PASSWORD = os.environ.get("APP_PASSWORD", "")
ACCESS_TOKEN = hmac.new((APP_PASSWORD or "open").encode(), b"career-profiler-access", hashlib.sha256).hexdigest()

RATE_LIMIT = int(os.environ.get("RATE_LIMIT", 20))       # AI requests per IP per 10 minutes (0 = off)
RATE_LIMITED = {"/api/match": 1, "/api/result": 1, "/api/jobs": 2}     # x RATE_LIMIT
RATE_WINDOW = 600
recent_calls = {}


def origin_allowed(origin):
    """Which websites get CORS headers. With no list set (local development) any site may call."""
    return bool(origin) and (not ALLOWED_ORIGINS or origin.rstrip("/") in ALLOWED_ORIGINS)


def too_many_requests():
    if not RATE_LIMIT or request.path not in RATE_LIMITED:
        return False
    limit = RATE_LIMIT * RATE_LIMITED[request.path]
    ip = (request.headers.get("X-Forwarded-For") or request.remote_addr or "?").split(",")[0].strip()
    now = time.time()
    key = (ip, request.path)
    calls = [moment for moment in recent_calls.get(key, []) if now - moment < RATE_WINDOW]
    calls.append(now)
    recent_calls[key] = calls
    return len(calls) > limit


@app.before_request
def check_access():
    if request.method == "OPTIONS":
        return Response(status=204)          # CORS preflight; headers are added below
    public = request.path in ["/", "/api/health", "/api/unlock"] or request.path.startswith("/r/")
    if public:
        return None
    has_key = API_KEY and request.headers.get("X-API-Key") == API_KEY       # server-side clients (Streamlit, tests)
    from_site = (request.headers.get("Origin") or "").rstrip("/") in ALLOWED_ORIGINS   # our React website
    if API_KEY and not has_key and not from_site:
        return jsonify({"error": "Invalid or missing API key"}), 401
    if APP_PASSWORD and not has_key and request.headers.get("X-Access-Token") != ACCESS_TOKEN:
        return jsonify({"error": "Please enter the access password.", "locked": True}), 401
    if not has_key and too_many_requests():
        return jsonify({"error": "Too many requests. Please wait a few minutes and try again."}), 429
    return None


@app.after_request
def add_cors_headers(response):
    origin = request.headers.get("Origin")
    if origin_allowed(origin):
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Vary"] = "Origin"
        response.headers["Access-Control-Allow-Headers"] = "Content-Type, X-Access-Token"
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
        response.headers["Access-Control-Max-Age"] = "86400"
    return response


@app.get("/")
@app.get("/api/health")
def health():
    return jsonify({
        "status": "ok",
        "database": "supabase" if db.supabase else "in-memory",
        "ai": "groq" if os.environ.get("GROQ_API_KEY") else "fallback",
        "locked": bool(APP_PASSWORD),
    })


@app.post("/api/unlock")
def unlock():
    """Check the site password on the server and give the browser an access token."""
    password = str((request.get_json(silent=True) or {}).get("password", ""))
    if not APP_PASSWORD or hmac.compare_digest(password, APP_PASSWORD):
        return jsonify({"token": ACCESS_TOKEN})
    time.sleep(1)                                 # slow down password guessing
    return jsonify({"error": "Wrong password."}), 401


# ---------- Task 1: adaptive assessment ----------

@app.get("/api/about")
def about_step():
    stage = request.args.get("stage")
    if stage not in STAGES:
        return jsonify({"error": "Invalid stage."}), 400
    return jsonify(quiz.about_options(stage))


@app.post("/api/next")
def next_question():
    data = request.get_json(silent=True) or {}
    stage = data.get("stage")
    answers = data.get("answers", [])
    about = data.get("about")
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
    data = request.get_json(silent=True) or {}
    stage = data.get("stage")
    answers = data.get("answers", [])
    about = data.get("about")
    error = quiz.check_about(about, stage) or quiz.check_answers(answers, stage)
    if error:
        return jsonify({"error": error}), 400
    if not quiz.is_finished(answers, about):
        return jsonify({"error": "Please finish the questions first."}), 400

    candidates = quiz.shortlist(answers, about)
    matches, ai_used = ai_engine.ai_match(player_summary(stage, about, answers), candidates)
    return jsonify({"matches": matches, "ai_used": ai_used, "traits": quiz.top_traits(answers),
                    "dream": quiz.dream_career(answers, about, matches)})


def player_summary(stage, about, answers):
    """Who the player is: education, experience, skills, game answers and trait scores."""
    # Skills the player tapped, plus any they typed (comma separated)
    skills = [skill.strip() for skill in about.get("skills", []) if skill.strip()]
    for extra in str(about.get("other_skills", ""))[:200].split(","):
        if extra.strip() and extra.strip().lower() not in [skill.lower() for skill in skills]:
            skills.append(extra.strip()[:40])

    if stage in ["working", "switcher"]:
        experience = {"summary": quiz.YEARS[about["years"]] + " of work experience",
                      "years": quiz.YEARS_NUMBER[about["years"]],
                      "current_role": str(about.get("role", "")).strip()[:60]}
    else:
        experience = {"summary": quiz.EARLY_EXPERIENCE[about["experience"]], "years": 0, "current_role": ""}

    readable_answers = []
    for answer in answers:
        question = quiz.QUESTIONS_BY_ID[answer["q"]]
        readable_answers.append({"question": question["text"],
                                 "answer": question["options"][answer["o"]]["label"]})

    return {
        "stage_label": STAGES[stage],
        "education": {"level": quiz.EDUCATION[about["education"]], "field": quiz.FIELDS[about["field"]]},
        "skills": skills,
        "experience": experience,
        "interests": quiz.trait_scores(answers),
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
    data = request.get_json(silent=True) or {}
    stage = data.get("stage")
    answers = data.get("answers", [])

    error = quiz.check_about(data.get("about"), stage)
    if error:
        return jsonify({"error": error}), 400
    if quiz.check_answers(answers, stage) or not quiz.is_finished(answers, data["about"]):
        return jsonify({"error": "Please finish the quiz first."}), 400
    if data.get("career_id") not in quiz.CAREERS:
        return jsonify({"error": "Invalid career."}), 400

    profile = build_profile(data)
    analysis = ai_engine.career_story(profile)
    profile_id = db.save_result(profile, analysis)
    base = (PUBLIC_BACKEND_URL or request.host_url).rstrip("/")
    return jsonify({"profile_id": profile_id, "profile": profile, "analysis": analysis,
                    "report_url": f"{base}/r/{profile_id}"})


# ---------- Task 3: job matching ----------

@app.post("/api/jobs")
def job_matches():
    data = request.get_json(silent=True) or {}
    row = find_row(data.get("profile_id", ""))
    if row is None:
        return jsonify({"error": "Result not found"}), 404

    result = jobs.find_jobs(row["profile"])
    db.save_job_matches(row["id"], result)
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

REPORT_PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Your career report</title>
<style>
body {{margin:0; font-family:Arial, Helvetica, sans-serif; background:#f3f7fe; color:#14213d;
       display:flex; min-height:100vh; align-items:center; justify-content:center;}}
.card {{background:white; border-radius:24px; padding:32px 24px; margin:20px; max-width:380px; text-align:center;
        box-shadow:0 10px 30px rgba(11,61,145,.15);}}
.emoji {{font-size:64px;}}
h1 {{font-size:24px; margin:8px 0 4px; color:#0b3d91;}}
p {{color:#555; line-height:1.5;}}
a.button {{display:block; margin-top:20px; padding:16px; border-radius:14px; background:#257de0; color:white;
           font-weight:bold; font-size:18px; text-decoration:none;}}
small {{display:block; margin-top:16px; color:#888;}}
</style></head>
<body><div class="card">
  <div class="emoji">{emoji}</div>
  <p>{name}, you were made to be a</p>
  <h1>{career}</h1>
  <p>Your personal career report is downloading...</p>
  <a class="button" href="{pdf_url}" download="{file_name}">Download my report (PDF)</a>
  <small>If the download does not start, tap the button. On iPhone, tap Share then "Save to Files".</small>
</div>
<script>setTimeout(function () {{ window.location.href = "{pdf_url}"; }}, 900);</script>
</body></html>"""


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


@app.get("/r/<profile_id>")
def report_page(profile_id):
    row, error = report_row(profile_id)
    if error:
        return error
    chosen = row["profile"]["chosen"]
    page = REPORT_PAGE.format(emoji=chosen["emoji"], name=escape(row["profile"]["name"] or "You"),
                              career=escape(chosen["name"]), pdf_url=f"/r/{profile_id}/report.pdf",
                              file_name=escape(file_name(row)))
    return Response(page, mimetype="text/html")


@app.get("/r/<profile_id>/report.pdf")
def report_pdf(profile_id):
    row, error = report_row(profile_id)
    if error:
        return error
    pdf = report.build_pdf(row["profile"], row["analysis"], row.get("jobs"))
    return Response(pdf, mimetype="application/pdf",
                    headers={"Content-Disposition": f'attachment; filename="{file_name(row)}"'})


if __name__ == "__main__":
    # HOST=0.0.0.0 lets phones on the same Wi-Fi reach this server for local QR testing
    app.run(host=os.environ.get("HOST", "127.0.0.1"), port=int(os.environ.get("PORT", 5000)))
