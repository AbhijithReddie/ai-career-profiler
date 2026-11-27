"""
AI Career Profiler - Streamlit frontend (Task 4: Build the Final Experience)

Flow:  Welcome -> About you -> Questions (6-7, adaptive, 8 options each) -> AI picks your careers
       -> Your match -> Your career plan (4 parts)

Run locally:  python -m streamlit run app.py
"""

import os
from html import escape

import requests
import segno
import streamlit as st

from art import career_picture, question_picture

BACKEND_URL = os.environ.get("BACKEND_URL", "http://127.0.0.1:5000").rstrip("/")
API_KEY = os.environ.get("API_KEY", "")
APP_PASSWORD = os.environ.get("APP_PASSWORD", "")

STAGES = {
    "student": "🎒 Student",
    "fresher": "🎓 Fresh graduate",
    "working": "💼 Working",
    "switcher": "🔄 Switching careers",
}

# The 4 parts of the career plan, shown as a guided tour after the match
PLAN_PARTS = [
    ("fit", "📊 Why you fit"),
    ("path", "🧭 Path & roadmap"),
    ("jobs", "💼 Jobs"),
    ("home", "📱 Take it home"),
]

st.set_page_config(page_title="AI Career Profiler", page_icon="🔮", layout="centered")

st.markdown("""
<style>
.block-container {padding-top: 1.6rem; max-width: 760px;}
[data-testid="stAppViewContainer"] {background: linear-gradient(180deg, #f3f7fe 0%, #ffffff 60%);}
@keyframes fadeUp {from {opacity: 0; transform: translateY(10px);} to {opacity: 1; transform: none;}}
.hero, .card, .qcard, .plan-intro {animation: fadeUp .35s ease both;}
.hero {background: linear-gradient(135deg, #0b3d91 0%, #257de0 100%); color: white; text-align: center;
       padding: 2rem 1.5rem 1.7rem; border-radius: 22px; margin-bottom: 1.2rem;
       box-shadow: 0 10px 30px rgba(11, 61, 145, .18);}
.hero .big {font-size: 3.2rem; line-height: 1.1;}
.hero h1 {color: white; font-size: 2rem; margin: .4rem 0; padding: 0;}
.hero p {color: #e3edfb; font-size: 1.05rem; margin: 0;}
.badge {display: inline-block; background: rgba(255,255,255,.16); color: white; border-radius: 999px;
        padding: .3rem .9rem; font-size: .9rem; margin-top: .7rem;}
.path-badge {display: inline-block; background: #eef4fd; color: #0b3d91; border-radius: 999px;
             padding: .15rem .65rem; font-size: .8rem; font-weight: 700;}
.steps {display: flex; justify-content: center; gap: .4rem; margin: 0 0 1.1rem; flex-wrap: wrap;}
.steps div {font-size: .8rem; padding: .25rem .75rem; border-radius: 999px; background: #eef2f8; color: #8a97ab;}
.steps div.done {background: #dff7e8; color: #1e6b3a;}
.steps div.now {background: #257de0; color: white; font-weight: 700;}
.qcard {text-align: center; margin: .4rem 0 1rem;}
.qcard .emoji {font-size: 3rem;}
.qcard .text {font-size: 1.35rem; font-weight: 700; color: #14213d; line-height: 1.35; margin-top: .7rem;}
.dots {text-align: center; letter-spacing: .35rem; color: #257de0; font-size: .9rem;}
.dots span {color: #c9d8ef;}
.counter {text-align: center; color: #6b7a90; font-size: .85rem; margin-top: .2rem;}
.st-key-options button {min-height: 62px; border-radius: 16px; font-size: .98rem; white-space: normal;
       border: 2px solid #dfe8f5; background: white; transition: all .12s ease;}
.st-key-options button p, .st-key-options button div {white-space: normal !important; overflow: visible !important;
       text-overflow: clip !important; line-height: 1.35;}
.st-key-options button:hover {border-color: #257de0; background: #f0f6ff; transform: translateY(-2px);}
.st-key-stages button {min-height: 64px; border-radius: 16px; font-size: 1.05rem;}
.st-key-plan_nav button {min-height: 58px; border-radius: 14px; font-weight: 700; transition: all .15s ease;}
.st-key-plan_nav button:hover {transform: translateY(-2px);}
.st-key-next_part button, .st-key-go_plan button {min-height: 56px; border-radius: 14px; font-size: 1.05rem;}
.plan-intro {text-align: center; color: #44546a; margin: .2rem 0 .6rem;}
.plan-intro b {color: #0b3d91;}
.part-title {font-size: 1.3rem; font-weight: 800; color: #0b3d91; margin: .9rem 0 .5rem;}
.card {background: white; border: 1px solid #dfe8f5; border-radius: 16px; padding: 1rem 1.2rem;
       margin-bottom: .8rem; box-shadow: 0 2px 8px rgba(11, 61, 145, .05);}
.card h4 {margin: 0 0 .3rem; padding: 0; color: #0b3d91; font-size: 1.05rem;}
.card p {margin: 0; color: #333;}
.label {color: #257de0; font-weight: 700; letter-spacing: .06em; font-size: .78rem; text-transform: uppercase;}
.kpi {text-align: center;}
.kpi .value {font-size: 1.6rem; font-weight: 800; color: #0b3d91;}
.pill {float: right; background: #e6f0fc; color: #0b3d91; border-radius: 999px; padding: .2rem .7rem; font-weight: 700;}
.ring {width: 120px; height: 120px; border-radius: 50%; margin: 0 auto; display: flex; align-items: center; justify-content: center;}
.ring div {width: 86px; height: 86px; border-radius: 50%; background: white; display: flex; align-items: center;
       justify-content: center; font-size: 1.5rem; font-weight: 800; color: #0b3d91;}
.qr {display: flex; gap: 1.2rem; align-items: center; justify-content: space-between;}
.qr img {width: 210px; height: 210px; flex-shrink: 0;}
@media (max-width: 640px) {.qr {flex-direction: column; text-align: center;}}
.tag.have {background: #dff7e8; color: #1e6b3a;}
.tag.missing {background: #fdeeee; color: #9b1c1c;}
.tag {display: inline-block; padding: .3rem .75rem; margin: .2rem .3rem .2rem 0; border-radius: 999px;
      font-size: .9rem; background: #e6f0fc; color: #0b3d91;}
.bar {background: #e6f0fc; border-radius: 999px; height: 10px; margin: .35rem 0 .2rem;}
.bar div {background: #257de0; border-radius: 999px; height: 10px;}
.step {display: flex; gap: .9rem; align-items: flex-start; margin-bottom: .7rem;}
.step .num {background: #257de0; color: white; border-radius: 999px; min-width: 30px; height: 30px;
            text-align: center; line-height: 30px; font-weight: 700;}
</style>
""", unsafe_allow_html=True)


# ---------- Optional password (keeps the site private while testing) ----------

if APP_PASSWORD and not st.session_state.get("unlocked"):
    st.markdown("### 🔒 AI Career Profiler")
    password = st.text_input("Enter the access password", type="password")
    if password == APP_PASSWORD:
        st.session_state.unlocked = True
        st.rerun()
    elif password:
        st.error("Wrong password.")
    st.stop()


# ---------- Backend calls ----------

@st.cache_resource
def http_session():
    """One reusable connection to the backend (much faster than reconnecting every click)."""
    session = requests.Session()
    session.headers["X-API-Key"] = API_KEY
    return session


def call_api(path, payload=None):
    """POST when there is a payload, otherwise GET."""
    try:
        if payload is None:
            response = http_session().get(BACKEND_URL + path, timeout=20)
        else:
            response = http_session().post(BACKEND_URL + path, json=payload, timeout=40)
        if response.status_code == 200:
            return response.json()
        try:
            st.session_state.error = response.json().get("error", "Something went wrong.")
        except ValueError:
            st.session_state.error = f"Server error ({response.status_code}). Please try again."
    except requests.RequestException:
        st.session_state.error = "Could not reach the server. Please try again."
    return None


@st.cache_data(ttl=30, show_spinner=False)
def backend_status(backend_url):
    """Check the backend once every 30 seconds so problems show a clear message."""
    try:
        response = http_session().get(backend_url + "/api/health", timeout=8)
        return response.json() if response.status_code == 200 else None
    except (requests.RequestException, ValueError):
        return None


# ---------- Button actions (run before the page redraws, so each click = one redraw) ----------

def start(stage):
    options = call_api(f"/api/about?stage={stage}")
    if options is None:
        return
    st.session_state.stage = stage
    st.session_state.name = st.session_state.get("name_input", "").strip()
    st.session_state.about_options = options
    st.session_state.page = "about"


def submit_about():
    field = st.session_state.get("about_field")
    about = {
        "education": st.session_state.get("about_education"),
        "field": field,
        "skills": st.session_state.get(f"about_skills_{field}") or [],
        "other_skills": st.session_state.get("about_other_skills", ""),
        "experience": st.session_state.get("about_experience"),
        "years": st.session_state.get("about_years"),
        "role": st.session_state.get("about_role", ""),
    }
    working = st.session_state.stage in ["working", "switcher"]
    if not about["education"] or not field or not (about["years"] if working else about["experience"]):
        st.session_state.error = "Please answer the questions marked with *."
        return
    st.session_state.about = about
    st.session_state.answers = []
    load_next()


def choose(question_id, option_index):
    # Ignore double taps: only answer the question that is actually on screen right now
    current = st.session_state.get("current") or {}
    if st.session_state.page != "quiz" or current.get("question", {}).get("id") != question_id:
        return
    st.session_state.answers.append({"q": question_id, "o": option_index})
    load_next()


def undo():
    if st.session_state.page == "quiz" and st.session_state.answers:
        st.session_state.answers.pop()
        load_next()


def load_next():
    data = call_api("/api/next", {"stage": st.session_state.stage, "about": st.session_state.about,
                                  "answers": st.session_state.answers})
    if data is None:
        return
    if data["done"]:
        st.session_state.page = "matching"          # the AI now decides the careers
    else:
        st.session_state.current = data
        st.session_state.page = "quiz"


def next_guess():
    st.session_state.guess += 1


def confirm(career_id):
    st.session_state.chosen_id = career_id
    st.session_state.result = None
    st.session_state.jobs = None
    st.session_state.part = "fit"
    st.session_state.page = "result"


def show_part(part):
    st.session_state.part = part


def play_again():
    unlocked = st.session_state.get("unlocked")
    st.session_state.clear()
    st.session_state.unlocked = unlocked


# ---------- Small HTML helpers ----------

def steps_bar(active):
    """Progress pills at the top of every page, so players always know what comes next."""
    names = ["About you", "Questions", "Your match", "Your career plan"]
    pills = ""
    for index, name in enumerate(names):
        css = "done" if index < active else "now" if index == active else ""
        mark = "✓ " if index < active else ""
        pills += f'<div class="{css}">{mark}{name}</div>'
    st.markdown(f'<div class="steps">{pills}</div>', unsafe_allow_html=True)


def bar_rows(scores, limit=5):
    return "".join(f'<div style="font-size:.9rem;margin-top:.45rem">{escape(name)}'
                   f'<span style="float:right">{score}%</span>'
                   f'<div class="bar"><div style="width:{score}%"></div></div></div>'
                   for name, score in list(scores.items())[:limit])


def ring(percent, label):
    return (f'<div style="text-align:center"><div class="ring" style="background:conic-gradient(#257de0 {percent}%, '
            f'#e6f0fc 0)"><div>{percent}%</div></div><div class="label" style="margin-top:.4rem">{label}</div></div>')


def tags(skills, kind):
    mark = "✓ " if kind == "have" else "+ "
    return "".join(f'<span class="tag {kind}">{mark}{escape(skill)}</span>' for skill in skills)


def scroll_to_top_on_new_view():
    """Streamlit keeps the scroll position between pages - jump back to the top on every new view."""
    view = (st.session_state.page, st.session_state.get("part"), len(st.session_state.get("answers", [])),
            st.session_state.get("guess"))
    if st.session_state.get("last_view") != view:
        st.session_state.last_view = view
        st.iframe(f"""<script>
            // view {escape(str(view))}
            const doc = window.parent.document;
            for (const selector of ['[data-testid="stMain"]', 'section.main', '[data-testid="stAppViewContainer"]']) {{
                const element = doc.querySelector(selector);
                if (element) element.scrollTo({{top: 0, behavior: 'smooth'}});
            }}
            window.parent.scrollTo({{top: 0, behavior: 'smooth'}});
        </script>""", height=1)


if "page" not in st.session_state:
    st.session_state.page = "welcome"

if st.session_state.get("error"):
    st.error(st.session_state.pop("error"))

scroll_to_top_on_new_view()


# =====================================================
# WELCOME
# =====================================================

if st.session_state.page == "welcome":
    st.markdown("""
    <div class="hero">
      <div class="big">🔮</div>
      <h1>AI Career Profiler</h1>
      <p>Tell us a little about you, answer a few fun questions, and our AI will pick the
      career you were made for from 150+ careers - with a plan to get there. All in under 3 minutes.</p>
    </div>
    """, unsafe_allow_html=True)

    status = backend_status(BACKEND_URL)
    if status is None:
        st.error(f"⚠️ Can't reach the server at {BACKEND_URL}. Make sure the backend is running "
                 "(python app.py in the backend folder), then refresh this page.")
    elif status.get("ai") != "groq":
        st.caption("ℹ️ AI key not set on the server - results will use the built-in career guide.")

    st.text_input("What should we call you?", key="name_input", placeholder="Your first name (optional)")
    st.markdown("**Who are you right now?** Tap to start 👇")
    with st.container(key="stages"):
        columns = st.columns(2)
        for index, (stage, label) in enumerate(STAGES.items()):
            columns[index % 2].button(label, key=f"stage_{stage}", on_click=start, args=(stage,),
                                      width="stretch")


# =====================================================
# ABOUT YOU (asked first, so suggestions fit the player's education)
# =====================================================

elif st.session_state.page == "about":
    options = st.session_state.about_options
    working = st.session_state.stage in ["working", "switcher"]
    steps_bar(0)

    st.markdown('<div class="hero" style="padding:1.3rem 1.5rem 1.1rem"><h1 style="font-size:1.6rem">'
                'First, a little about you 👋</h1><p>Your studies and experience shape which careers are '
                'realistic for you - so the AI only suggests paths that make sense.</p></div>',
                unsafe_allow_html=True)

    st.markdown("**🎓 Your highest education \\***")
    st.pills("Education", list(options["education"]), format_func=options["education"].get,
             key="about_education", label_visibility="collapsed")
    st.markdown("**📚 Field of study \\***")
    st.pills("Field", list(options["field"]), format_func=options["field"].get,
             key="about_field", label_visibility="collapsed")

    if working:
        st.markdown("**💼 Years of work experience \\***")
        st.pills("Years", list(options["years"]), format_func=options["years"].get,
                 key="about_years", label_visibility="collapsed")
        st.text_input("Current or last job title", key="about_role", placeholder="Current or last job title (optional)")
    else:
        st.markdown("**💼 Your experience so far \\***")
        st.pills("Experience", list(options["experience"]), format_func=options["experience"].get,
                 key="about_experience", label_visibility="collapsed")

    field = st.session_state.get("about_field")
    if field:
        st.markdown("**🛠️ Skills you already have** (optional - tap all that apply)")
        st.pills("Skills", options["skills"][field], selection_mode="multi", key=f"about_skills_{field}",
                 label_visibility="collapsed")
        st.text_input("Other skills", key="about_other_skills", placeholder="Other skills, comma separated (optional)",
                      label_visibility="collapsed")

    st.write("")
    with st.container(key="go_plan"):
        st.button("Start the questions →", on_click=submit_about, type="primary", width="stretch")


# =====================================================
# QUIZ (one tap per question)
# =====================================================

elif st.session_state.page == "quiz":
    current = st.session_state.current
    question = current["question"]
    done = current["number"] - 1
    steps_bar(1)

    dots = "●" * done + "<span>" + "●" * (current["max"] - done) + "</span>"
    st.markdown(f'<div class="dots">{dots}</div>'
                f'<div class="counter">Question {current["number"]} · the AI may guess early 👀</div>',
                unsafe_allow_html=True)
    picture = question_picture(question["id"]) or f'<div class="emoji">{question["emoji"]}</div>'
    st.markdown(f'<div class="qcard">{picture}'
                f'<div class="text">{escape(question["text"])}</div></div>', unsafe_allow_html=True)

    with st.container(key="options"):
        columns = st.columns(2)
        for index, label in enumerate(question["options"]):
            columns[index % 2].button(label, key=f"opt_{question['id']}_{index}", on_click=choose,
                                      args=(question["id"], index), width="stretch")

    if st.session_state.answers:
        st.button("↩ Undo last answer", on_click=undo, type="tertiary")


# =====================================================
# THE AI PICKS THE CAREERS (short loading step between the questions and the guess)
# =====================================================

elif st.session_state.page == "matching":
    steps_bar(2)
    st.markdown('<div class="hero"><div class="big">🔮</div><h1>Reading your answers...</h1>'
                '<p>Our AI is comparing you with 150+ careers.</p></div>', unsafe_allow_html=True)
    with st.status("🤖 The AI is choosing your best careers...", expanded=True) as status:
        st.write("✅ Shortlisted realistic careers for your studies and experience")
        st.write("🤖 The AI is weighing your answers, education and skills...")
        data = call_api("/api/match", {"stage": st.session_state.stage, "about": st.session_state.about,
                                       "answers": st.session_state.answers})
        if data is None:
            status.update(label="Something went wrong", state="error")
            st.error(st.session_state.pop("error", "Something went wrong."))
            st.button("Try again", on_click=lambda: None)
            st.stop()
        status.update(label="✅ Done!", state="complete")
    st.session_state.current = data
    st.session_state.guess = 0
    st.session_state.page = "reveal"
    st.rerun()


# =====================================================
# YOUR MATCH (the AI's guess)
# =====================================================

elif st.session_state.page == "reveal":
    matches = st.session_state.current["matches"]
    dream = st.session_state.current.get("dream")
    guess = st.session_state.guess
    steps_bar(2)

    if guess < len(matches):
        match = matches[guess]
        intro = ["🔮 I've got it... I think you'd make a brilliant",
                 "🤔 Hmm, okay. Then you must be a",
                 "😏 Last guess. You're definitely a"][guess]
        st.markdown(f"""
        <div class="hero">
          <p>{intro}</p>
          <div style="margin:.8rem 0 .4rem">{career_picture(match['id'], 210, match['category_id'])}</div>
          <h1>{escape(match['name'])}</h1>
          <p>{escape(match['category'])} · AI match <b>{match['fit']}%</b></p>
          <div class="badge">{escape(match['path']['label'])} · {escape(match['path']['note'])}</div>
        </div>
        """, unsafe_allow_html=True)
        if match.get("reason"):
            reason_label = "Why the AI picked this" if st.session_state.current.get("ai_used") else "Why this fits you"
            st.markdown(f'<div class="card" style="text-align:center"><div class="label">{reason_label}</div>'
                        f'<p style="margin-top:.3rem">{escape(match["reason"])}</p></div>', unsafe_allow_html=True)
        traits = " ".join(f'<span class="tag">{escape(t)}</span>' for t in st.session_state.current["traits"])
        st.markdown(f'<div style="text-align:center">{traits}</div>', unsafe_allow_html=True)
        st.write("")
        with st.container(key="go_plan"):
            st.button("🎉 Yes, that's me!  See my career plan →", on_click=confirm, args=(match["id"],),
                      type="primary", width="stretch")
        st.button("🙅 Not quite - guess again", on_click=next_guess, width="stretch")
        st.markdown('<div class="plan-intro">Next: <b>your personal career plan</b> - why you fit, '
                    'your path and roadmap, real jobs, and a report to take home.</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="hero"><div class="big">😅</div><h1>You\'re hard to read!</h1>'
                    '<p>Which of my guesses was closest? Tap it to see your career plan.</p></div>',
                    unsafe_allow_html=True)
        for match in matches:
            st.button(f"{match['emoji']} {match['name']}  ·  {match['fit']}%  ·  {match['path']['label']}",
                      key=f"pick_{match['id']}", on_click=confirm, args=(match["id"],), width="stretch")

    if dream:
        st.markdown(f'<div class="card"><div class="label">Your answers also fit</div>'
                    f'<h4 style="margin-top:.3rem">{dream["emoji"]} {escape(dream["name"])} · {dream["fit"]}%</h4>'
                    f'<p><span class="path-badge">{escape(dream["path"]["label"])}</span> '
                    f'{escape(dream["path"]["note"])}</p></div>', unsafe_allow_html=True)
        st.button(f"I still want to explore {dream['name']} →", key="pick_dream", on_click=confirm,
                  args=(dream["id"],), type="tertiary")


# =====================================================
# YOUR CAREER PLAN (guided, 4 parts)
# =====================================================

elif st.session_state.page == "result":
    steps_bar(3)

    if st.session_state.result is None:
        with st.status("✨ Building your career plan...", expanded=True) as status:
            st.write("✅ Matched your answers and studies against 39 careers")
            st.write("🤖 The AI is writing your personal career story...")
            st.session_state.result = call_api("/api/result", {
                "name": st.session_state.name,
                "stage": st.session_state.stage,
                "answers": st.session_state.answers,
                "career_id": st.session_state.chosen_id,
                "about": st.session_state.about,
                "matches": st.session_state.current["matches"],     # the AI's top 3
            })
            if st.session_state.result is None:
                status.update(label="Something went wrong", state="error")
                st.error(st.session_state.pop("error", "Something went wrong."))
                st.button("Try again", on_click=confirm, args=(st.session_state.chosen_id,))
                st.stop()
            st.write("💼 Looking for real jobs in Singapore...")
            st.session_state.jobs = call_api("/api/jobs", {"profile_id": st.session_state.result["profile_id"]}) or {
                "jobs": [], "total_found": 0, "search_term": "",
                "message": st.session_state.pop("error", "Job search is not available right now."),
                "search_url": "https://www.mycareersfuture.gov.sg/"}
            status.update(label="✅ Your career plan is ready!", state="complete", expanded=False)

    profile = st.session_state.result["profile"]
    story = st.session_state.result["analysis"]
    job_data = st.session_state.jobs
    chosen = profile["chosen"]
    name = escape(profile["name"]) if profile["name"] else "you"
    reasons = {item["id"]: item for item in story["careers"]}
    part = st.session_state.part
    part_index = [key for key, _ in PLAN_PARTS].index(part)

    # ---------- Header (same picture as the guess, so the two pages feel connected) ----------
    st.markdown(f"""
    <div class="hero" style="padding:1.5rem 1.5rem 1.3rem">
      <p>Here's your career plan, {name}</p>
      <div style="margin:.6rem 0 .3rem">{career_picture(chosen['id'], 140, chosen['category_id'])}</div>
      <h1>{escape(chosen['name'])}</h1>
      <p>{escape(story['headline'])}</p>
      <div class="badge">{escape(chosen['path']['label'])}</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f'<div class="plan-intro">Your plan has <b>4 parts</b> - you are on part <b>{part_index + 1}</b>. '
                f'Tap any part, or use the button at the bottom 👇</div>', unsafe_allow_html=True)
    with st.container(key="plan_nav"):
        for column, (key, label) in zip(st.columns(4), PLAN_PARTS):
            done = "✓ " if [k for k, _ in PLAN_PARTS].index(key) < part_index else ""
            column.button(done + label, key=f"part_{key}", on_click=show_part, args=(key,),
                          type="primary" if key == part else "secondary", width="stretch")

    # ---------- Part 1: why you fit ----------
    if part == "fit":
        st.markdown('<div class="part-title">📊 Why you fit</div>', unsafe_allow_html=True)
        kpis = [("Overall fit", f"{chosen['overall_fit']}%"), ("AI match", f"{chosen['personality_fit']}%"),
                ("Skills ready", f"{chosen['skills_ready']}%")]
        for column, (label, value) in zip(st.columns(3), kpis):
            column.markdown(f'<div class="card kpi"><div class="label">{label}</div><div class="value">{value}</div></div>',
                            unsafe_allow_html=True)

        st.markdown(f'<div class="card"><div class="label">Who you are</div>'
                    f'<p style="margin-top:.4rem">{escape(story["summary"])}</p>'
                    f'<p style="margin-top:.6rem"><b>Why {escape(chosen["name"])}:</b> '
                    f'{escape(reasons.get(chosen["id"], {}).get("why", ""))}</p></div>', unsafe_allow_html=True)

        st.markdown("##### ⚡ Your strengths")
        for column, strength in zip(st.columns(len(story["strengths"])), story["strengths"]):
            column.markdown(f'<div class="card" style="height:100%"><h4>{escape(strength["title"])}</h4>'
                            f'<p>{escape(strength["detail"])}</p></div>', unsafe_allow_html=True)

        st.markdown("##### 🎯 Your top careers")
        rows = ""
        for match in profile["matches"]:
            star = " ⭐" if match["id"] == chosen["id"] else ""
            rows += (f'<div style="margin:.2rem 0 1rem"><b>{match["emoji"]} {escape(match["name"])}{star}</b>'
                     f'<span style="float:right;color:#257de0;font-weight:800">{match["overall_fit"]}%</span>'
                     f'<div class="bar" style="height:14px"><div style="width:{match["overall_fit"]}%;height:14px"></div></div>'
                     f'<div style="font-size:.85rem;color:#666">AI match {match["personality_fit"]}% · '
                     f'Skills ready {match["skills_ready"]}% · <span class="path-badge">{escape(match["path"]["label"])}</span></div>'
                     f'<div style="font-size:.9rem;margin-top:.2rem">{escape(reasons.get(match["id"], {}).get("why", ""))}</div></div>')
        st.markdown(f'<div class="card">{rows}<div style="font-size:.8rem;color:#888">'
                    f'Chosen by the AI from 150+ careers using your answers, studies and experience. '
                    f'Overall fit = 70% AI match + 30% skills you already have.</div></div>',
                    unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        col1.markdown(f'<div class="card"><div class="label">Your interests</div>{bar_rows(profile["interests"])}</div>',
                      unsafe_allow_html=True)
        col2.markdown(f'<div class="card"><div class="label">Your soft skills (estimated)</div>'
                      f'{bar_rows(profile["soft_skills"])}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="card"><div class="label">Transferable skills you already have</div>'
                    f'<div style="margin-top:.4rem">{tags(story["transferable_skills"], "plain")}</div></div>',
                    unsafe_allow_html=True)
        if not story.get("ai_used"):
            st.caption("AI was unavailable, so this analysis was built from our career guide.")

    # ---------- Part 2: path, skill gap and roadmap ----------
    elif part == "path":
        st.markdown('<div class="part-title">🧭 Your path & roadmap</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="card"><div class="label">Your path from {escape(profile["education"]["field"])}</div>'
                    f'<h4 style="margin-top:.3rem">{escape(chosen["path"]["label"])}</h4>'
                    f'<p>{escape(chosen["path"]["note"])}</p>'
                    f'<p style="margin-top:.6rem"><b>The usual route:</b> {escape(chosen["route"])}</p></div>',
                    unsafe_allow_html=True)

        col1, col2 = st.columns([1, 2])
        col1.markdown(f'<div class="card">{ring(chosen["skills_ready"], "Skills ready")}</div>',
                      unsafe_allow_html=True)
        col2.markdown(f'<div class="card"><div class="label">Skills you have</div><div style="margin:.4rem 0 .8rem">'
                      f'{tags(chosen["have_skills"], "have") or "None yet - that is okay!"}</div>'
                      f'<div class="label">Skills to build</div><div style="margin-top:.4rem">'
                      f'{tags(chosen["missing_skills"], "missing") or "None - you are ready to apply!"}</div></div>',
                      unsafe_allow_html=True)

        plan = {item["skill"]: item["how"] for item in story["gap_plan"]}
        if chosen["missing_skills"]:
            rows = "".join(f'<div style="margin:.5rem 0"><span class="tag missing">+ {escape(skill)}</span> '
                           f'<span style="color:#444">{escape(plan.get(skill, ""))}</span></div>'
                           for skill in chosen["missing_skills"])
            st.markdown(f'<div class="card"><div class="label">Courses & ways to close the gap</div>{rows}</div>',
                        unsafe_allow_html=True)

        st.markdown("##### 🗺️ Your learning roadmap")
        steps = "".join(f'<div class="step"><div class="num">{number}</div><div><b>{escape(step["step"])}</b><br>'
                        f'{escape(step["action"])}</div></div>'
                        for number, step in enumerate(story["roadmap"], start=1))
        st.markdown(f'<div class="card">{steps}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="card"><div class="label">🇸🇬 Getting started in Singapore</div>'
                    f'<p style="margin-top:.4rem">{escape(story["singapore_tip"])}</p></div>', unsafe_allow_html=True)

        for match in profile["matches"]:
            if match["id"] == chosen["id"]:
                continue
            with st.expander(f"Skill gap for {match['emoji']} {match['name']}"):
                st.markdown(f'{tags(match["have_skills"], "have")}{tags(match["missing_skills"], "missing")}',
                            unsafe_allow_html=True)

    # ---------- Part 3: job matches ----------
    elif part == "jobs":
        st.markdown('<div class="part-title">💼 Real jobs for you</div>', unsafe_allow_html=True)
        if not job_data["jobs"]:
            st.info(f'{job_data.get("message") or "No jobs found."} '
                    f'[Search MyCareersFuture yourself →]({job_data["search_url"]})')
        else:
            st.caption(f'{job_data["total_found"]} live listings found on MyCareersFuture.gov.sg for '
                       f'"{job_data["search_term"]}" · best matches first · ✓ skills you have · + skills to build')
            only_ready = st.toggle("Only show jobs that fit my experience")
            shown = [job for job in job_data["jobs"] if job["experience_ok"] or not only_ready]
            if not shown:
                st.info("None of the top matches fit your experience yet - switch the filter off to see them all.")
            for job in shown:
                if job["salary_min"] and job["salary_max"]:
                    salary = f'S${job["salary_min"]:,} - S${job["salary_max"]:,} {job["salary_type"].lower()}'
                else:
                    salary = "Salary not shown"
                experience = f'{job["min_experience"]}+ yrs experience' if job["min_experience"] else "No minimum experience"
                st.markdown(f"""<div class="card">
                    <span class="pill">{job["match_score"]}% match</span>
                    <b style="font-size:1.05rem">{escape(job["title"])}</b><br>
                    <span style="color:#555">{escape(job["company"])} · {escape(salary)} · {escape(experience)}</span>
                    <div style="margin-top:.5rem">{tags(job["matched_skills"][:5], "have")}{tags(job["missing_skills"][:4], "missing")}</div>
                    <a href="{escape(job["url"])}" target="_blank" style="display:inline-block;margin-top:.5rem;font-weight:700">
                    Apply on MyCareersFuture →</a></div>""", unsafe_allow_html=True)

    # ---------- Part 4: QR code - the report downloads on the player's own phone ----------
    else:
        st.markdown('<div class="part-title">📱 Take your plan home</div>', unsafe_allow_html=True)
        report_url = st.session_state.result["report_url"]
        qr_image = segno.make(report_url, error="m").svg_data_uri(scale=7, border=2, dark="#0b3d91")
        st.markdown(f"""
        <div class="card qr">
          <div>
            <div class="label">Your personal report</div>
            <h3 style="margin:.3rem 0 .4rem;padding:0;color:#0b3d91">Scan to download your career plan</h3>
            <p>Point your phone camera at the code. Your PDF report - with why you fit, your path,
            roadmap and job links - downloads straight to your phone.</p>
            <p style="font-size:.8rem;color:#888;margin-top:.5rem">Link valid for 30 days · unique to you</p>
          </div>
          <img src="{qr_image}" alt="QR code for your career report"/>
        </div>
        """, unsafe_allow_html=True)

    # ---------- Guided "next" button at the bottom of every part ----------
    st.write("")
    if part_index < len(PLAN_PARTS) - 1:
        next_key, next_label = PLAN_PARTS[part_index + 1]
        with st.container(key="next_part"):
            st.button(f"Next: {next_label} →", on_click=show_part, args=(next_key,), type="primary", width="stretch")
    else:
        with st.container(key="next_part"):
            st.button("🔁 Done - next player", on_click=play_again, type="primary", width="stretch")
