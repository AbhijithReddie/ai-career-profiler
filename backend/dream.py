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

QUESTIONS = 5
DATA = Path(__file__).parent / "data"
ALIASES = json.loads((DATA / "career-aliases.json").read_text(encoding="utf-8"))
# Specific job titles players can search for; each one uses its broad career's roadmap and art
TITLES = json.loads((DATA / "career-titles.json").read_text(encoding="utf-8"))

LEVEL_HINT = {
    "student": "a school or college student who has not worked in this field yet",
    "fresher": "a fresh graduate preparing for a first job",
    "early": "an early-career professional with 0-3 years of work experience",
    "experienced": "an experienced professional with 3+ years of work experience, possibly switching careers",
    "working": "a working professional",
}

PROMPT = (
    "You write a short, fun skill-check game for a career guidance app. The player says they already want "
    "to become the supplied career. Write exactly 5 multiple-choice questions that test the everyday "
    "judgement, basic knowledge and aptitude this career needs, pitched at the supplied player level. "
    "Prefer realistic mini-scenarios ('You are on your first day as ...'). Each question has exactly 4 "
    "short options, one clearly best answer, and a one-sentence explanation that teaches something. "
    "Keep questions under 180 characters, options under 80, explanations under 200. No trick questions, "
    "no country-specific laws, no medical dosing, no dangerous instructions. Vary the position of the "
    "correct answer. Return JSON: {\"questions\": [{\"question\": str, \"options\": [4 strings], "
    "\"answer\": index 0-3, \"why\": str}]}"
)


def a(name):
    """'a Doctor' / 'an Athlete'."""
    return ("an " if name[:1].lower() in "aeiou" else "a ") + name


TITLE_NAMES = {title.lower() for titles in TITLES.values() for title in titles}


def catalogue():
    """Every career the player can pick, with extra names they might search for."""
    return [{"id": id_, "name": career["name"], "emoji": career["emoji"], "category": career["category"],
             "aliases": [alias for alias in ALIASES.get(id_, []) if alias.lower() not in TITLE_NAMES],
             "titles": TITLES.get(id_, [])} for id_, career in quiz.CAREERS.items()]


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
        if not question:
            return None
        questions.append({"question": question, "options": [ai_engine.text(option, 100) for option in options],
                          "answer": answer, "why": why})
    return questions


def fallback_questions(career_id, name=None):
    """Pick-the-skill questions built from the catalogue, so the game works without the AI."""
    career = {**quiz.CAREERS[career_id], "name": name or quiz.CAREERS[career_id]["name"]}
    rng = random.Random(career_id)
    others = sorted({skill for id_, other in quiz.CAREERS.items() if other["category"] != career["category"]
                     for skill in other["skills"]} - set(career["skills"]))
    prompts = [
        "Which skill would {a} use most often?",
        "You want to grow as {a}. Which one thing should you practise this week?",
        "Which of these belongs in {a}'s toolkit?",
        "Your mentor says one skill matters a lot as {a}. Which is it most likely to be?",
        "Which skill would you put first on your CV as {a}?",
    ]
    questions = []
    for prompt, skill in zip(prompts, career["skills"]):
        options = [skill, *rng.sample(others, 3)]
        rng.shuffle(options)
        questions.append({"question": prompt.format(a=a(career["name"])), "options": options,
                          "answer": options.index(skill),
                          "why": f"{skill} is one of the core skills employers look for in {a(career['name'])}."})
    return questions


def skill_check(career_id, stage, name=None):
    career = quiz.CAREERS[career_id]
    name = name or career["name"]
    if os.environ.get("GROQ_API_KEY"):
        facts = {"career": name, "player_level": LEVEL_HINT.get(stage, "a student"),
                 "core_skills": career["skills"]}
        try:
            reply = ai_engine.invoke_logged("dream_quiz", ai_engine.build_chain(max_tokens=2200, timeout=20),
                                            PROMPT, facts)
            questions = clean_questions(reply)
            if questions:
                return questions, True
        except Exception:
            print("AI skill check unavailable; using catalogue questions.")
    return fallback_questions(career_id, name), False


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
                      id_) for id_, other in quiz.CAREERS.items() if id_ != career_id), reverse=True)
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
