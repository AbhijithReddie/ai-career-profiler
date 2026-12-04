"""Short booth exploration. The path ranking is repeatable and uses no generated scores."""

import quiz
import study
from roadmaps import roadmap_for

FLOW = "booth-v5"
REVEAL_FLOW = "booth-v4"
LEGACY_FLOW = "booth-v2"
STAGE_EDUCATION = ("degree", "postgrad")
STAGE_CHOICES = {"student": "Student", "fresher": "Fresher", "working": "Working professional"}
STAGE_LABELS = {**STAGE_CHOICES, "fresher": "Fresh graduate", "early": "Early-career professional",
                "experienced": "Experienced professional"}
EDUCATION_ONLY = "education_only"

# Interests, recent behaviour and preferred work are different signals. The playful
# opener has the lowest weight, and the study preference is kept out of trait totals.
LEGACY_ITEMS = [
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
V3_ITEMS = [
    ("booth_scenario", "saturday", "On a free Saturday, what would you try first?", 1, [
        ("Build or fix something", {"tech": 2, "hands": 2}),
        ("Make a video, photo or design", {"creative": 2, "words": 1}),
        ("Help someone learn or solve a problem", {"people": 2}),
        ("Investigate a question that interests me", {"science": 2, "analytic": 1}),
    ]),
    ("booth_done", "school_project", "Which of these have you done before?", 1.5, [
        ("Wrote code or built something digital", {"tech": 3, "analytic": 1}),
        ("Used data or research to answer a question", {"analytic": 2, "science": 2}),
        ("Wrote, designed or made something for an audience", {"creative": 2, "words": 2}),
        ("None yet, or I’m unsure", {}),
    ]),
    ("booth_done_people", "volunteer", "What have you helped do at school, at work or in your community?", 1.5, [
        ("Taught, supported or cared for someone", {"people": 3}),
        ("Built or repaired something physical", {"hands": 3, "active": 1}),
        ("Organised a team, event or shared task", {"lead": 2, "order": 2}),
        ("None yet, or I’m unsure", {}),
    ]),
    ("booth_keep", "best_workday", "Which part of a team task would you most enjoy?", 1.3, [
        ("Finding a pattern or checking a result", {"analytic": 2, "science": 2}),
        ("Creating something and improving it", {"creative": 2, "words": 1}),
        ("Helping someone make progress", {"people": 3}),
        ("Keeping a team or activity on track", {"lead": 2, "order": 2}),
    ]),
    ("booth_day", "office", "What would you like more of in a typical workday?", 1.3, [
        ("Working with people face to face", {"people": 2, "words": 1}),
        ("Making, fixing or working on site", {"hands": 2, "active": 2}),
        ("Working with software or data", {"tech": 2, "analytic": 2}),
        ("Designing, writing or performing", {"creative": 2, "words": 2}),
    ]),
    ("booth_problem", "problem_style", "Your team faces an unfamiliar problem. What would you do first?", 1.3, [
        ("Research what might be causing it", {"science": 3, "analytic": 1}),
        ("Sketch a solution and build a quick test", {"tech": 2, "hands": 2}),
        ("Ask the people affected what they need", {"people": 2, "words": 1}),
        ("Break the work into steps and assign roles", {"order": 2, "lead": 2}),
    ]),
    ("booth_value", "job_offers", "Which trade-off would you choose right now?", 1, [
        ("Clear routines and responsibilities", {"order": 2}),
        ("Space to create and experiment", {"creative": 2, "science": 1}),
        ("A chance to serve people or my community", {"people": 2, "active": 1}),
        ("An opportunity to organise or lead", {"lead": 2, "order": 1}),
    ]),
    LEGACY_ITEMS[-1],  # Training choices are the same in both versions.
]


NONE_CHOICE = ("None of these", {})
SPORT_EXPERIENCE = ("Trained regularly for a sport or competed in one", {"active": 3, "order": 1})


def current_items(*, include_sports=False):
    items = []
    for id_, art, label, weight, choices in V3_ITEMS:
        if id_ == "booth_keep":
            continue  # The workday and problem scenarios already cover preferred tasks.
        if id_ == "booth_done":
            choices = [*choices[:3], ("Planned a budget or tracked expenses", {"analytic": 2, "order": 2})]
        if id_ == "booth_done_people":
            fourth = SPORT_EXPERIENCE if include_sports else (
                "Helped a customer with a question or complaint", {"people": 2, "words": 2})
            choices = [*choices[:3], fourth]
        if id_ == "booth_day" and include_sports:
            choices = [choices[0], ("Staying active and doing hands-on work", choices[1][1]), *choices[2:]]
        items.append((id_, art, label, weight, [*choices, NONE_CHOICE]))
    return items


PRE_SPORTS_ITEMS = current_items()
ITEMS = current_items(include_sports=True)


def items_for(flow):
    if flow in study.SPORTS_FLOWS:
        return ITEMS
    if flow in (*study.FLOWS, FLOW, REVEAL_FLOW):
        return PRE_SPORTS_ITEMS
    if flow == LEGACY_FLOW:
        return LEGACY_ITEMS
    if flow == "booth-v3":
        return V3_ITEMS
    return None


def experience_ids(items):
    return {"booth_done", "booth_keep" if items is LEGACY_ITEMS else "booth_done_people"}


def valid_answers(answers, items):
    return isinstance(answers, list) and len(answers) <= len(items) and all(
        isinstance(answer, dict) and answer.get("q") == item[0] and type(answer.get("o")) is int
        and 0 <= answer["o"] < len(item[4]) for answer, item in zip(answers, items)
    )


def question_at(index, items):
    id_, art, label, _, options = items[index]
    return {"id": id_, "art_id": art, "text": label, "options": [option[0] for option in options]}


def readable_answers(answers, items):
    return [{"question": item[2], "answer": item[4][answer["o"]][0]} for answer, item in zip(answers, items)]


def limited_experience(answers, items):
    ids = experience_ids(items)
    return not any(item[4][answer["o"]][1] for answer, item in zip(answers, items) if item[0] in ids)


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


# Careers suggested to players who are still deciding: well-known, mainstream careers only.
# Every catalogue career (and many more specific titles) can still be searched for on the Dream Path.
DISCOVER = {
    "software_engineer", "ai_engineer", "data_scientist", "data_analyst", "data_engineer", "cybersecurity",
    "cloud_engineer", "devops_engineer", "web_developer", "mobile_developer", "game_developer", "network_engineer",
    "qa_engineer", "ux_designer", "product_manager", "business_analyst", "consultant", "entrepreneur",
    "hr_specialist", "operations_manager", "project_manager", "sales", "digital_marketer", "brand_manager",
    "financial_analyst", "accountant", "bank_officer", "actuary", "financial_planner",
    "doctor", "nurse", "dentist", "pharmacist", "physiotherapist", "counsellor", "vet", "dietitian",
    "lawyer", "civil_servant", "policy_analyst", "uniformed_officer", "military_officer", "firefighter",
    "teacher", "lecturer", "social_worker", "journalist", "content_creator", "copywriter", "graphic_designer",
    "illustrator", "fashion_designer", "interior_designer", "architect", "civil_engineer", "construction_manager",
    "mechanical_engineer", "electrical_engineer", "semiconductor_engineer", "chemical_engineer",
    "aerospace_engineer", "biomedical_engineer", "research_scientist", "biomedical_scientist", "sustainability",
    "chef", "hospitality_manager", "pilot", "logistics_manager", "athlete",
}


STUDY_FIELDS = {"it_eng": {"it_eng"}, "engineering": {"it_eng"}, "science_health": {"science_health"},
                "maths": {"it_eng", "business"}, "business": {"business"}, "arts_media": {"arts_media"},
                "humanities": {"humanities"}}


def suggestions(answers, about, stage, skills, items, *, extended_pathways=False):
    education = about.get("study")
    totals = dict.fromkeys(quiz.TRAITS, 0)
    signals = []
    sport_signal = None
    active_work = False
    for answer, (question_id, _, _, weight, options) in zip(answers, items):
        option = options[answer["o"]]
        label, traits = option
        if weight and traits:
            signal = (question_id, label, traits, weight)
            signals.append(signal)
            if option is SPORT_EXPERIENCE:
                sport_signal = signal
            if question_id == "booth_day" and traits.get("active"):
                active_work = True
            for trait, value in traits.items():
                totals[trait] += weight * value

    # Sports participation is a separate signal from being active at work.
    # Score it alongside the other traits only when both answers support athlete fit.
    athlete_evidence = sport_signal is not None and active_work
    match_traits = quiz.TRAITS
    if athlete_evidence:
        totals["sport"] = sport_signal[3] * 4
        match_traits = (*quiz.TRAITS, "sport")

    training = preference(answers)
    ranks = []
    for id_, career in quiz.CAREERS.items():
        if id_ not in DISCOVER:
            continue
        career_traits = career["traits"]
        if items is ITEMS and id_ == "athlete":
            if not athlete_evidence:
                continue
            career_traits = {**career_traits, "sport": 3}
        alignment = quiz.cosine(totals, career_traits, traits=match_traits)
        score = alignment
        if (stage != "student" and education is not None
                and STUDY_FIELDS.get(education.get("field"), set()) & set(career["path_fields"])):
            score += .07    # graduates and working players lean on the field they studied or work in
        if education is None:
            kind, fields = quiz.CAREER_PATHS[id_]
            have, _ = quiz.skill_gap(id_, skills)
            score += min(len(have), 3) * .025
            if stage not in ("student", EDUCATION_ONLY) and about["field"] in fields:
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
    past_experience = experience_ids(items)
    for id_ in picked:
        career = quiz.CAREERS[id_]
        entry = career_entry(id_, about, stage, extended_pathways=extended_pathways)
        relevant = (sport_signal if id_ == "athlete" and athlete_evidence else
                    max(signals, key=lambda signal: quiz.cosine(signal[2], career["traits"]) * signal[3], default=None))
        entry["evidence_option"] = relevant[1] if relevant and quiz.cosine(relevant[2], career["traits"]) >= .45 else ""
        entry["evidence_type"] = "experience" if entry["evidence_option"] and relevant[0] in past_experience else "preference"
        result.append(entry)
    return result


def career_entry(id_, about, stage, *, extended_pathways=True):
    """A career card with its pathway check, first milestone and a quick way to test interest."""
    education = about.get("study")
    career = quiz.CAREERS[id_]
    category = career["category"]
    entry = {"id": id_, "name": career["name"], "emoji": career["emoji"],
             "category": quiz.CATEGORIES[category], "category_id": category}
    if education is not None and extended_pathways:
        entry["pathway"] = study.extended_pathway_for(id_, career["name"], category, education)
    elif education is not None:
        entry["pathway"] = study.pathway_for(id_, education)
    level = study.profile_education(education)["level"] if education is not None else quiz.EDUCATION[about["education"]]
    route = roadmap_for({"chosen": entry, "stage": stage, "stage_label": "Student" if stage == "student" else "",
                         "education": {"level": level}})
    entry["check_title"], entry["check_detail"] = route["starting_point"] or route["stages"][0]
    entry["try_next"] = ROLE_TESTS.get(id_) or QUICK_TESTS.get(
        category, "Read two local role descriptions, then ask someone in the field what a typical week looks like.")
    return entry
