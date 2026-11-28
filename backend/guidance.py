"""Short booth exploration. The path ranking is repeatable and uses no generated scores."""

import quiz
from roadmaps import roadmap_for

FLOW = "booth-v2"

# Interests, recent behaviour and preferred work are different signals. The playful
# opener has the lowest weight, and the study preference is kept out of trait totals.
ITEMS = [
    ("booth_scenario", "saturday", "On a free Saturday, what would you try first?", 1, [
        ("Build or fix something", {"tech": 2, "hands": 2}),
        ("Make a video, photo or design", {"creative": 2, "words": 1}),
        ("Help someone learn or solve a problem", {"people": 2}),
        ("Investigate a question that interests me", {"science": 2, "analytic": 1}),
        ("Organise an activity with friends", {"order": 2, "lead": 1}),
    ]),
    ("booth_done", "school_project", "Which have you actually done in school, work or your own time?", 2.3, [
        ("Wrote code or built something digital", {"tech": 3, "analytic": 1}),
        ("Used data or research to answer a question", {"analytic": 2, "science": 2}),
        ("Wrote, designed or made something for an audience", {"creative": 2, "words": 2}),
        ("Taught, supported or cared for someone", {"people": 3}),
        ("Built or repaired something physical", {"hands": 3, "active": 1}),
        ("None yet, or I’m unsure", {}),
    ]),
    ("booth_keep", "best_workday", "Which part of a real task have you most enjoyed?", 1.8, [
        ("Getting a tool or system to work", {"tech": 2, "hands": 2}),
        ("Finding a pattern or checking a result", {"analytic": 2, "science": 2}),
        ("Creating something and improving it", {"creative": 2, "words": 1}),
        ("Helping someone make progress", {"people": 3}),
        ("Keeping a team or activity on track", {"lead": 2, "order": 2}),
        ("None yet, or I’m unsure", {}),
    ]),
    ("booth_day", "office", "What would you like more of in a typical workday?", 1.3, [
        ("Working with people face to face", {"people": 2, "words": 1}),
        ("Making, fixing or working on site", {"hands": 2, "active": 2}),
        ("Working with software or data", {"tech": 2, "analytic": 2}),
        ("Designing, writing or performing", {"creative": 2, "words": 2}),
        ("Running projects or making decisions", {"order": 2, "lead": 2}),
        ("Exploring how things work through research", {"science": 3, "analytic": 1}),
    ]),
    ("booth_value", "job_offers", "Which trade-off would you choose right now?", 1, [
        ("Clear routines and responsibilities", {"order": 2}),
        ("Space to create and experiment", {"creative": 2, "science": 1}),
        ("A chance to serve people or my community", {"people": 2, "active": 1}),
        ("More time solving technical problems", {"tech": 2, "analytic": 1}),
        ("An active role with hands-on work", {"active": 2, "hands": 2}),
        ("An opportunity to organise or lead", {"lead": 2, "order": 1}),
    ]),
    ("booth_training", "learning_style", "How much further study or training would you consider?", 0, [
        ("Start working and learn on the job", {}),
        ("A short course or certificate", {}),
        ("A diploma, degree or professional training", {}),
        ("I’m open to different routes", {}),
    ]),
]
BY_ID = {item[0]: item for item in ITEMS}


def valid_answers(answers):
    return isinstance(answers, list) and len(answers) <= len(ITEMS) and all(
        isinstance(answer, dict) and answer.get("q") == item[0] and type(answer.get("o")) is int
        and 0 <= answer["o"] < len(item[4]) for answer, item in zip(answers, ITEMS)
    )


def question_at(index):
    id_, art, label, _, options = ITEMS[index]
    return {"id": id_, "art_id": art, "text": label, "options": [option[0] for option in options]}


def readable_answers(answers):
    return [{"question": BY_ID[answer["q"]][2], "answer": BY_ID[answer["q"]][4][answer["o"]][0]}
            for answer in answers]


def preference(answers):
    return answers[-1]["o"]


QUICK_TESTS = {
    "tech": "Try a beginner task in the role and explain how you checked your work.",
    "health": "Compare entry requirements and ask a school adviser about an approved observation opportunity.",
    "law": "Read an official role profile and ask an adviser about a supervised way to observe the work.",
    "security": "Compare the official entry routes and note which criteria you would need to check.",
    "education": "Ask about a supervised tutoring or classroom observation opportunity.",
    "engineering": "Try a safe design exercise and ask someone in the field for feedback.",
    "finance": "Use public data to complete a small example task and explain your reasoning.",
    "design": "Make one small sample and ask a practitioner for specific feedback.",
    "media": "Create a short sample for an audience and ask what came across clearly.",
}
ROLE_TESTS = {
    "data_engineer": "Move a small public dataset into tables and check whether the output is complete.",
    "software_engineer": "Build a small app that solves one problem. Ask someone to try it.",
    "data_analyst": "Use a public dataset to answer one question and explain the limits of your answer.",
    "doctor": "Compare medical-school prerequisites and discuss an approved observation opportunity with a school adviser.",
    "uniformed_officer": "Compare SPF Sergeant and Inspector requirements, then discuss the routes with an adviser.",
}


def suggestions(answers, about, stage, skills):
    totals = dict.fromkeys(quiz.TRAITS, 0)
    signals = []
    for index, answer in enumerate(answers):
        _, _, _, weight, options = ITEMS[index]
        label, traits = options[answer["o"]]
        if weight and traits:
            signals.append((index, label, traits, weight))
            for trait, value in traits.items():
                totals[trait] += weight * value

    training = preference(answers)
    ranks = []
    for id_, career in quiz.CAREERS.items():
        kind, fields = quiz.CAREER_PATHS[id_]
        alignment = quiz.cosine(totals, career["traits"])
        have, _ = quiz.skill_gap(id_, skills)
        related_studies = about["field"] in fields
        score = alignment + min(len(have), 3) * .025
        if stage != "student" and related_studies:
            score += .035
        if training in (0, 1) and kind in {"degree", "bridge"}:
            score -= (.17 if kind == "degree" else .08) if training == 0 else (.12 if kind == "degree" else .035)
        ranks.append((score, id_))
    ranks.sort(key=lambda pair: (-pair[0], pair[1]))

    picked = [id_ for _, id_ in ranks[:3]]
    category = quiz.CAREERS[picked[0]]["category"]
    if all(quiz.CAREERS[id_]["category"] == category for id_ in picked):
        alternative = next((id_ for score, id_ in ranks[3:]
                            if score >= ranks[2][0] - .10 and quiz.CAREERS[id_]["category"] != category), None)
        if alternative:
            picked[-1] = alternative

    result = []
    for id_ in picked:
        career = quiz.CAREERS[id_]
        category = career["category"]
        entry = {"id": id_, "name": career["name"], "emoji": career["emoji"],
                 "category": quiz.CATEGORIES[category], "category_id": category}
        route = roadmap_for({"chosen": entry, "stage_label": "Student" if stage == "student" else "",
                             "education": {"level": quiz.EDUCATION[about["education"]]}})
        relevant = max(signals, key=lambda signal: quiz.cosine(signal[2], career["traits"]) * signal[3])
        similarity = quiz.cosine(relevant[2], career["traits"])
        entry["evidence_option"] = relevant[1] if similarity >= .45 else ""
        entry["evidence_type"] = "experience" if relevant[0] in (1, 2) and entry["evidence_option"] else "preference"
        milestone = route["starting_point"] or route["stages"][0]
        entry["check_title"], entry["check_detail"] = milestone
        entry["try_next"] = ROLE_TESTS.get(id_) or QUICK_TESTS.get(
            category, "Read two local role descriptions, then ask someone in the field what a typical week looks like.")
        result.append(entry)
    return result
