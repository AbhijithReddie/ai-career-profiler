"""Dream Path: for players who already have a career in mind.

They pick the career, take a short skill-check game for that career (written by the AI,
with a fallback built from the catalogue), and get the roadmap for that career.
"""

import json
import os
import random
from pathlib import Path

import ai_engine
import quiz
from courses import COURSE_CAREERS, COURSE_TITLES

QUESTIONS = 7     # same length as the discovery quiz
DATA = Path(__file__).parent / "data"
ALIASES = json.loads((DATA / "career-aliases.json").read_text(encoding="utf-8"))
# Specific job titles players can search for; each one uses its broad career's roadmap and art.
# Only course-aligned careers and titles are offered (see courses.py).
TITLES = COURSE_TITLES
# Hand-written checks for popular careers: 7 questions from easy to medium, in order
# (correct answer listed first; options are shuffled when served)
BANK = json.loads((DATA / "skill-checks.json").read_text(encoding="utf-8"))
GENERIC_SKILLS = {"Communication", "Teamwork", "Problem Solving", "Attention to Detail", "Decision Making",
                  "Creativity", "Customer Service", "Writing", "Research", "Resilience", "Discipline", "Leadership"}

LEVEL_HINT = {
    "student": "a school or college student who has not worked in this field yet",
    "fresher": "a fresh graduate preparing for a first job",
    "early": "an early-career professional with under 5 years of work experience",
    "mid": "a mid-career professional with 5-15 years of work experience, possibly switching careers",
    "senior": "a senior professional with 15+ years of work experience, possibly switching careers",
    "returner": "an adult returning to work after a career break or between jobs",
    "experienced": "an experienced professional with 3+ years of work experience, possibly switching careers",
    "working": "a working professional",
}

PROMPT = (
    "You write a short skill-check game for a career guidance app. The player wants to become the supplied "
    "career. Write exactly 7 multiple-choice questions, ordered by difficulty: question 1 is the easiest and "
    "each next question is slightly harder, ending at MEDIUM. Never write a hard question: someone with a "
    "little knowledge of the field should get most of them right, a complete outsider should not. Mix types: a realistic "
    "on-the-job scenario ('A pipeline fails halfway...'), a core concept, the right tool for a job, and a common "
    "mistake to avoid. Each question has exactly 4 options. All 4 options must be plausible and come from the "
    "SAME broad field, so the answer cannot be guessed by elimination. For example, for a data engineer the wrong "
    "options for 'which tool schedules pipelines' should be real IT tools from nearby areas (Splunk, Ansible, "
    "Jenkins), never unrelated words. Do not ask 'which skill does this career need' with obviously off-topic "
    "options. Only one option is clearly best. Add a one-sentence explanation that teaches why. "
    "Keep questions under 180 characters, options under 70, explanations under 200. Pitch it at the supplied "
    "player level. No country-specific laws, no medical dosing, nothing dangerous. Return JSON: {\"questions\": "
    "[{\"question\": str, \"options\": [4 strings], \"answer\": index 0-3, \"why\": str}]}"
)


def a(name):
    """'a Doctor' / 'an Athlete'."""
    return ("an " if name[:1].lower() in "aeiou" else "a ") + name


TITLE_NAMES = {title.lower() for titles in TITLES.values() for title in titles}


def catalogue():
    """Every career the player can pick, with extra names they might search for."""
    return [{"id": id_, "name": career["name"], "emoji": career["emoji"], "category": career["category"],
             "aliases": [alias for alias in ALIASES.get(id_, []) if alias.lower() not in TITLE_NAMES],
             "titles": TITLES.get(id_, [])} for id_, career in quiz.CAREERS.items() if id_ in COURSE_CAREERS]


def display_name(career_id, title):
    """The specific title the player picked (e.g. Cardiologist), or the broad career name."""
    return title if title in TITLES.get(career_id, []) else quiz.CAREERS[career_id]["name"]


def clean_questions(reply):
    items = reply.get("questions") if isinstance(reply, dict) else None
    if not isinstance(items, list) or len(items) < QUESTIONS:
        return None
    questions = []
    for item in items[:QUESTIONS]:
        if not isinstance(item, dict):
            return None
        options = item.get("options")
        answer = item.get("answer")
        if (not isinstance(options, list) or len(options) != 4 or type(answer) is not int or not 0 <= answer < 4
                or not all(isinstance(option, str) and option.strip() for option in options)):
            return None
        question, why = ai_engine.text(item.get("question"), 220), ai_engine.text(item.get("why"), 240)
        if not question or len({option.strip().lower() for option in options}) != 4:
            return None
        questions.append({"question": question, "options": [ai_engine.text(option, 100) for option in options],
                          "answer": answer, "why": why})
    return questions


def shuffled(questions, rng=random):
    """Serve options in a random order so the answer isn't always in the same place."""
    served = []
    for item in questions:
        options = list(item["options"])
        right = options[item["answer"]]
        rng.shuffle(options)
        served.append({**item, "options": options, "answer": options.index(right)})
    return served


def fallback_questions(career_id, name=None):
    """Skill questions built from the catalogue, used when there is no hand-written check and no AI.
    Wrong options come from careers in the same field, so they can't be ruled out at a glance."""
    career = quiz.CAREERS[career_id]
    name = name or career["name"]
    rng = random.Random(career_id)
    own = set(career["skills"])
    # Related but different fields (e.g. finance for an actuary is too close: maths would also be right)
    near = sorted((other for other in quiz.CAREERS.values() if other["category"] != career["category"]),
                  key=lambda other: -quiz.cosine(career["traits"], other["traits"]))[3:]
    pool = []
    for other in near:
        for skill in other["skills"]:
            if skill not in own and skill not in GENERIC_SKILLS and skill not in pool:
                pool.append(skill)
    answers = [skill for skill in career["skills"] if skill not in GENERIC_SKILLS] or career["skills"]
    prompts = [
        "Which of these is most central to the day-to-day work of {a}?",
        "You're preparing for your first job as {a}. Which one would you practise first?",
        "Which of these would {a} use far more than the others?",
        "An interviewer for {a} role asks about one skill. Which is it most likely to be?",
        "Which would you list first on your CV as {a}?",
        "A senior {name} says one skill matters most in the first year. Which is it?",
        "Which of these is the closest match to the core work of {a}?",
    ]
    questions = []
    for index, prompt in enumerate(prompts):
        # Easier questions draw wrong options from more distant fields, later ones from closer fields
        start = max(0, 24 - index * 4)
        window = pool[start:start + 10] if len(pool[start:start + 10]) >= 3 else pool[:10]
        skill = answers[index % len(answers)]
        options = [skill, *rng.sample(window, 3)]
        questions.append({"question": prompt.format(a=a(name), name=name), "options": options, "answer": 0,
                          "why": f"{skill} is a core skill for {a(name)}; the other options belong to related jobs."})
    return questions


def skill_check(career_id, stage, name=None):
    career = quiz.CAREERS[career_id]
    name = name or career["name"]
    specific = name != career["name"]           # e.g. Cardiologist: the AI can tailor it, the bank can't
    if career_id in BANK and not (specific and os.environ.get("GROQ_API_KEY")):
        return shuffled(BANK[career_id]), False
    if os.environ.get("GROQ_API_KEY"):
        facts = {"career": name, "player_level": LEVEL_HINT.get(stage, "a student"),
                 "core_skills": career["skills"]}
        try:
            reply = ai_engine.invoke_logged("dream_quiz", ai_engine.build_chain(max_tokens=2200, timeout=20),
                                            PROMPT, facts)
            questions = clean_questions(reply)
            if questions:
                return shuffled(questions), True
        except Exception:
            print("AI skill check unavailable; using the built-in questions.")
    if career_id in BANK:
        return shuffled(BANK[career_id]), False
    return shuffled(fallback_questions(career_id, name)), False


def readiness(score, total):
    if not total:
        return {"label": "Not tested yet", "level": 0}
    share = score / total
    if share >= .8:
        return {"label": "Strong start", "level": 3}
    if share >= .5:
        return {"label": "Good foundation", "level": 2}
    return {"label": "Room to grow", "level": 1}


def nearby(career_id, limit=3):
    """Careers close to the dream one (same field, similar work), shown as backup options."""
    career = quiz.CAREERS[career_id]
    ranked = sorted(((quiz.cosine(career["traits"], other["traits"]) + (other["category"] == career["category"]) * .3,
                      id_) for id_, other in quiz.CAREERS.items()
                     if id_ != career_id and id_ in COURSE_CAREERS), reverse=True)
    return [{"id": id_, "name": quiz.CAREERS[id_]["name"]} for _, id_ in ranked[:limit]]


def message(name, score, total):
    scan = "Scan the QR code for your step-by-step roadmap."
    if not total:
        return f"Great goal. {scan}"
    level = readiness(score, total)["level"]
    if level == 3:
        return f"You scored {score}/{total}. You already think like {a(name)}. {scan}"
    if level == 2:
        return f"You scored {score}/{total}, a solid base for {a(name)}. {scan}"
    return f"You scored {score}/{total}. Everyone starts somewhere. {scan}"
