"""
AI Career Profiler - Task 1: Know Your Player (adaptive career game)

How it works
------------
- Careers and scenario questions are stored in the database (see db.load_catalog).
- Every answer option (8 per question) adds points to 10 personality TRAITS.
- Every career has its own trait pattern, a category and a PATH type
  (open / bridge / professional degree) that says how reachable it is.
- Before the game the player tells us their education, field and experience.
- The next question is the one whose options best split the leading careers,
  so each of the 6-7 answers narrows the field as much as possible.
- When the game ends we build a SHORTLIST of realistic careers (personality
  similarity x path factor). The AI then reads the full profile and decides the
  final top 3 (ai_engine.ai_match). Our own ranking is only the backup.
"""

import math
import re

import db

MAX_QUESTIONS = 7
MIN_QUESTIONS = 6
SHORTLIST_SIZE = 20                   # careers the AI chooses from
OPENERS = ["saturday", "zombie"]      # always asked first, to get a broad picture
CLEAR_LEAD = 0.08                     # stop early if the top career leads by this much

TRAITS = {
    "tech": "💻 Tech builder",
    "analytic": "🧠 Analytical thinker",
    "creative": "🎨 Creative mind",
    "people": "🤝 People person",
    "lead": "🚀 Natural leader",
    "order": "📋 Organiser",
    "hands": "🔧 Hands-on maker",
    "active": "🏃 Action seeker",
    "words": "🎤 Storyteller",
    "science": "🔬 Curious explorer",
}


# =====================================================
# CAREERS AND QUESTIONS (loaded from the database)
# =====================================================
# They live in the Supabase tables "careers" and "questions" (seeded from data/*.json
# with seed_catalog.py). Without Supabase keys the same JSON files are read directly.

CATEGORIES, CAREERS, QUESTIONS = db.load_catalog()
QUESTIONS_BY_ID = {question["id"]: question for question in QUESTIONS}
# Path type and "direct" fields of study for every career (see career_path below)
CAREER_PATHS = {career_id: (career["path_type"], career["path_fields"]) for career_id, career in CAREERS.items()}


# =====================================================
# ENGINE
# =====================================================

def cosine(vector_a, vector_b, *, traits=TRAITS):
    dot = sum(vector_a.get(trait, 0) * vector_b.get(trait, 0) for trait in traits)
    size_a = math.sqrt(sum(value ** 2 for value in vector_a.values()))
    size_b = math.sqrt(sum(value ** 2 for value in vector_b.values()))
    if size_a == 0 or size_b == 0:
        return 0
    return dot / (size_a * size_b)


def player_traits(answers):
    """Add up the traits of every chosen option. answers = [{"q": id, "o": index}, ...]"""
    totals = {trait: 0 for trait in TRAITS}
    for answer in answers:
        option = QUESTIONS_BY_ID[answer["q"]]["options"][answer["o"]]
        for trait, points in option["traits"].items():
            totals[trait] += points
    return totals


# =====================================================
# CAREER PATHS (how reachable a career is from the player's education)
# =====================================================
# open   = anyone can get in through short courses / on-the-job training
# bridge = needs a related background, or a conversion course (about 1-2 years)
# degree = needs a specific professional degree (doctor, lawyer, engineer...)
# Each career stores its path type and the fields of study that lead straight into it.


# How much each path type is allowed to pull a career down the ranking
PATH_INFO = {
    "direct": ("✅ On your path", 1.0,
               "Your background leads straight into this career."),
    "open": ("🟢 Open to everyone", 1.0,
             "Reachable from any background through short courses and on-the-job training."),
    "next_step": ("🟢 Right time to choose", 1.0,
                  "You are at the right stage - pick a related diploma or degree next."),
    "bridge": ("🟡 Bridge path", 0.9,
               "Reachable from your background with a conversion course or graduate diploma (about 1-2 years)."),
    "long": ("🔴 Long path", 0.55,
             "Needs a new professional degree (about 4-6 years plus training) - a big restart from your current studies."),
}


def career_path(career_id, about=None):
    """How reachable this career is for the player: label, note and ranking factor."""
    kind, fields = CAREER_PATHS[career_id]
    if not about:
        key = "open"
    elif about.get("field") in fields:
        key = "direct"
    elif kind == "open":
        key = "open"
    elif about.get("education") == "secondary":
        key = "next_step"                     # still choosing a diploma/degree, so every door is open
    elif kind == "bridge":
        key = "bridge"
    else:
        key = "long"
    label, factor, note = PATH_INFO[key]
    return {"type": key, "label": label, "note": note, "factor": factor}


def rank_careers(traits, about=None):
    """Return [(career_id, score), ...] best first.
    score = personality similarity x how reachable the career is from the player's education."""
    scores = [(career_id, cosine(traits, career["traits"]) * career_path(career_id, about)["factor"])
              for career_id, career in CAREERS.items()]
    return sorted(scores, key=lambda item: item[1], reverse=True)


STAGE_OPENER = {"student": "school_project", "fresher": "first_week",
                "working": "best_workday", "switcher": "best_workday"}


def allowed(question, stage):
    return stage in question.get("stages", [stage])


def pick_next_question(answers, stage, about=None):
    """Adaptive step: pick the question that best splits the leading careers."""
    asked = [answer["q"] for answer in answers]

    for question_id in OPENERS + [STAGE_OPENER[stage]]:
        if question_id not in asked:
            return QUESTIONS_BY_ID[question_id]

    traits = player_traits(answers)
    leaders = [career_id for career_id, _ in rank_careers(traits, about)[:8]]

    best_question = None
    best_score = None
    for question in QUESTIONS:
        if question["id"] in asked or not allowed(question, stage):
            continue
        # Which option would each leading career pick? A good question splits
        # the leaders into many small groups, so each answer rules out the most careers.
        groups = {}
        for career_id in leaders:
            career_traits = CAREERS[career_id]["traits"]
            choice = max(range(len(question["options"])),
                         key=lambda index: cosine(question["options"][index]["traits"], career_traits))
            groups[choice] = groups.get(choice, 0) + 1
        score = (len(groups), -max(groups.values()))
        if best_score is None or score > best_score:
            best_score = score
            best_question = question
    return best_question


def is_finished(answers, about=None):
    if len(answers) >= MAX_QUESTIONS:
        return True
    if len(answers) < MIN_QUESTIONS:
        return False
    ranking = rank_careers(player_traits(answers), about)
    return ranking[0][1] - ranking[1][1] >= CLEAR_LEAD


def top_matches(answers, count=3, about=None):
    """Best careers for the player. Ranked by personality x reachability, but 'fit' shows the
    pure personality match so the number stays honest."""
    traits = player_traits(answers)
    return [career_card(career_id, traits, about) for career_id, _ in rank_careers(traits, about)[:count]]


def career_card(career_id, traits, about):
    """What the frontend and the AI need to know about one career for this player."""
    career = CAREERS[career_id]
    return {"id": career_id, "name": career["name"], "emoji": career["emoji"],
            "category": CATEGORIES[career["category"]], "category_id": career["category"],
            "fit": round(cosine(traits, career["traits"]) * 100), "path": career_path(career_id, about)}


def shortlist(answers, about=None, size=SHORTLIST_SIZE):
    """Realistic candidates for the AI to choose from, with their key skills."""
    traits = player_traits(answers)
    return [{**career_card(career_id, traits, about), "skills": CAREERS[career_id]["skills"]}
            for career_id, _ in rank_careers(traits, about)[:size]]


def dream_career(answers, about, matches):
    """The best pure-personality career, if it was pushed out of the top matches by a long path.
    Shown honestly as 'also fits you, but it is a long path from your studies'."""
    best_id = rank_careers(player_traits(answers))[0][0]
    if about is None or best_id in [match["id"] for match in matches]:
        return None
    return career_card(best_id, player_traits(answers), about)


def top_traits(answers, count=3):
    traits = player_traits(answers)
    ranked = sorted(traits, key=traits.get, reverse=True)
    return [TRAITS[trait] for trait in ranked[:count] if traits[trait] > 0]


def check_answers(answers, stage):
    """Return an error message if the answers list is not valid, else None."""
    if stage not in STAGE_OPENER:
        return "Invalid stage."
    if not isinstance(answers, list) or len(answers) > MAX_QUESTIONS:
        return "Invalid answers."
    seen = set()
    for answer in answers:
        question = QUESTIONS_BY_ID.get(answer.get("q")) if isinstance(answer, dict) else None
        if question is None or question["id"] in seen or not allowed(question, stage):
            return "Invalid answers."
        if answer.get("o") not in range(len(question["options"])):
            return "Invalid answers."
        seen.add(question["id"])
    return None


def public_question(question):
    """The question as sent to the frontend (without the hidden trait points)."""
    return {"id": question["id"], "emoji": question["emoji"], "text": question["text"],
            "options": [option["label"] for option in question["options"]]}


# =====================================================
# PROFILE HELPERS (soft skills, skills, fit scores)
# =====================================================

# Each soft skill is estimated from the traits that show it
SOFT_SKILLS = {
    "Communication": ["words", "people"],
    "Teamwork": ["people", "order"],
    "Leadership": ["lead"],
    "Problem Solving": ["analytic", "tech"],
    "Creativity": ["creative"],
    "Organisation": ["order"],
    "Adaptability": ["active", "creative"],
    "Empathy": ["people"],
}


def soft_skill_scores(answers):
    """Soft-skill scores (0-100) based on how strongly each related trait showed up."""
    traits = player_traits(answers)
    strongest = max(traits.values()) or 1
    scores = {}
    for skill, related in SOFT_SKILLS.items():
        average = sum(traits[trait] for trait in related) / len(related)
        # 20% floor: these are estimates from a short game, so no one is scored near zero
        scores[skill] = round(20 + 80 * min(1, average / strongest))
    return dict(sorted(scores.items(), key=lambda item: item[1], reverse=True))


def trait_scores(answers):
    """Interest profile: every trait as 0-100, strongest first."""
    traits = player_traits(answers)
    strongest = max(traits.values()) or 1
    scores = {TRAITS[trait]: round(points / strongest * 100) for trait, points in traits.items()}
    return dict(sorted(scores.items(), key=lambda item: item[1], reverse=True))


def skill_options(career_ids):
    """Skills to offer as tap-chips: the skills needed for the player's top careers."""
    options = []
    for career_id in career_ids:
        for skill in CAREERS[career_id]["skills"]:
            if skill not in options:
                options.append(skill)
    return options


def contains_words(small, big):
    """True if `small` appears in `big` as whole words ('excel' is not in 'excellent')."""
    return re.search(r"(?<![a-z0-9])" + re.escape(small) + r"(?![a-z0-9])", big) is not None


def same_skill(skill_a, skill_b):
    """'Power BI / Tableau' matches 'Tableau'; 'Python' matches 'Python Programming'."""
    for part_a in skill_a.lower().split("/"):
        for part_b in skill_b.lower().split("/"):
            part_a, part_b = part_a.strip(), part_b.strip()
            if part_a and part_b and (contains_words(part_a, part_b) or contains_words(part_b, part_a)):
                return True
    return False


def skill_gap(career_id, user_skills):
    """Which of the career's required skills the user has, and which are missing."""
    have, missing = [], []
    for skill in CAREERS[career_id]["skills"]:
        if any(same_skill(skill, user_skill) for user_skill in user_skills):
            have.append(skill)
        else:
            missing.append(skill)
    return have, missing


def career_fit(career_id, personality_fit, user_skills):
    """Overall fit = 70% personality match + 30% skills already in hand."""
    have, missing = skill_gap(career_id, user_skills)
    readiness = round(len(have) / len(CAREERS[career_id]["skills"]) * 100)
    overall = round(0.7 * personality_fit + 0.3 * readiness)
    return {"personality_fit": personality_fit, "skills_ready": readiness, "overall_fit": overall,
            "have_skills": have, "missing_skills": missing}


# =====================================================
# "ABOUT YOU" OPTIONS (asked before the game)
# =====================================================

EDUCATION = {
    "secondary": "Secondary / O-Level / A-Level",
    "ite_diploma": "ITE / Polytechnic Diploma",
    "degree": "Bachelor's degree",
    "postgrad": "Master's / PhD",
}

FIELDS = {
    "it_eng": "IT / Engineering",
    "business": "Business / Finance",
    "science_health": "Science / Health",
    "arts_media": "Arts / Design / Media",
    "humanities": "Humanities / Social Sciences",
    "other": "Other / Not yet",
}

EARLY_EXPERIENCE = {
    "none": "No work experience yet",
    "projects": "Projects / competitions",
    "part_time": "Part-time job",
    "internship": "Internship",
}

YEARS = {
    "lt_1": "Less than 1 year",
    "1_3": "1 - 3 years",
    "3_5": "3 - 5 years",
    "5_10": "5 - 10 years",
    "10_plus": "10+ years",
}

YEARS_NUMBER = {"lt_1": 0, "1_3": 1, "3_5": 3, "5_10": 5, "10_plus": 10}


def field_skills(field):
    """Skill chips for a field of study: the most common key skills of careers in that field."""
    career_ids = [career_id for career_id, (_, fields) in CAREER_PATHS.items() if field in fields]
    if not career_ids:
        career_ids = [career_id for career_id, (kind, _) in CAREER_PATHS.items() if kind == "open"]
    counts = {}
    for career_id in career_ids:
        for skill in CAREERS[career_id]["skills"]:
            counts[skill] = counts.get(skill, 0) + 1
    return sorted(counts, key=lambda skill: -counts[skill])[:18]


def about_options(stage):
    options = {"education": EDUCATION, "field": FIELDS,
               "skills": {field: field_skills(field) for field in FIELDS}}
    if stage in ["working", "switcher"]:
        options["years"] = YEARS
    else:
        options["experience"] = EARLY_EXPERIENCE
    return options


def check_education(about):
    if not isinstance(about, dict):
        return "Please fill in the About you step."
    if (not isinstance(about.get("education"), str) or not isinstance(about.get("field"), str)
            or about["education"] not in EDUCATION or about["field"] not in FIELDS):
        return "Please choose your education and field of study."
    return None


def check_about(about, stage):
    """Return an error message if the 'About you' answers are not valid, else None."""
    error = check_education(about)
    if error:
        return error
    skills = about.get("skills", [])
    if not isinstance(skills, list) or len(skills) > 30 or not all(isinstance(x, str) and len(x) <= 40 for x in skills):
        return "Invalid skills."
    if stage in ["working", "switcher"]:
        if not isinstance(about.get("years"), str) or about["years"] not in YEARS:
            return "Please choose your years of experience."
        if len(str(about.get("role", ""))) > 60:
            return "Job title is too long."
    elif not isinstance(about.get("experience"), str) or about["experience"] not in EARLY_EXPERIENCE:
        return "Please choose your experience so far."
    return None
