"""Study intake and sourced Singapore pathway checks, independent of quiz scoring."""

import study_routes

FLOW = "booth-v10"                  # adult, course-aligned questions (see guidance.COACH_ITEMS)
SPORTS_FLOWS = ("booth-v9", "booth-v8")   # older flows whose quiz includes the sports question
EXTENDED_FLOWS = (FLOW, *SPORTS_FLOWS, "booth-v7")
FLOWS = (*EXTENDED_FLOWS, "booth-v6")

LEVELS = {
    "secondary": "Secondary school",
    "preu": "Pre-university (JC, MI or IB)",
    "poly": "Polytechnic",
    "ite": "ITE",
    "ug": "Undergraduate (UG)",
    "pg": "Postgraduate (PG)",
    "finished": "Finished studying",
}
TRACKS = {
    "preu": {"jc": "Junior College (Singapore A-Levels)", "mi": "Millennia Institute (Singapore A-Levels)",
             "ib": "International Baccalaureate (IB)", "nus_high": "NUS High School Diploma",
             "class12": "Other Year 12 qualification", "other": "Other / Not sure"},
    "ite": {"nitec": "Nitec", "higher_nitec": "Higher Nitec", "other": "Other / Not sure"},
    "ug": {"bsc": "BSc / Bachelor of Science", "eng": "BEng / BTech", "ba": "BA / Bachelor of Arts",
           "bba": "BBA / Business degree", "other": "Other bachelor’s degree / Not sure"},
    "pg": {"masters": "Master’s degree", "phd": "PhD / Doctorate", "pgdip": "Postgraduate diploma", "other": "Other / Not sure"},
}
YEARS = {
    "secondary": {"earlier": "Secondary 3 or earlier", "10": "Secondary 4", "later": "Secondary 5 or equivalent"},
    "jc": {"1": "JC1", "2": "JC2"},
    "mi": {"1": "MI Year 1", "2": "MI Year 2", "3": "MI Year 3"},
    "ib": {"1": "IB Year 1", "2": "IB Year 2"},
    "class12": {"1": "Year 11", "2": "Year 12"},
    "ug": {"early": "Before final year", "final": "Final year", "unsure": "Not sure"},
}
SUBJECTS = {"chem": "Chemistry", "bio": "Biology", "physics": "Physics", "math": "Mathematics",
            "fmath": "Further Mathematics", "computing": "Computing", "humanities": "Arts / Humanities",
            "business": "Business / Commerce", "none": "None of these", "unsure": "Not sure"}
SUBJECT_LEVELS = {"jc": "H2", "mi": "H2", "ib": "HL", "nus_high": "NUS High major", "class12": "Year 12 or equivalent"}
FIELDS = {"it_eng": "Computing / IT", "engineering": "Engineering / Technology",
          "science_health": "Science / Health", "maths": "Mathematics / Statistics",
          "business": "Business / Finance", "arts_media": "Arts / Design / Media",
          "humanities": "Humanities / Social Sciences", "other": "Other / Still deciding"}
COMPLETED = {"secondary": "Secondary school (O-Level / N-Level)", "preu": "A-Level, IB or equivalent",
             "ite_diploma": "Polytechnic diploma or ITE (Nitec / Higher Nitec)", "degree": "Bachelor’s degree",
             "postgrad": "Postgraduate qualification", "other": "Other / Not sure"}
STATUSES = {"fresher": "Fresh graduate", "early": "Early-career professional (under 5 years)",
            "mid": "Mid-career professional (5–15 years)", "senior": "Senior professional (15+ years)",
            "returner": "Returning to work or between roles"}
# "working" and "experienced" are from older screens
ACCEPTED_STATUSES = {**STATUSES, "working": "Working professional", "experienced": "Experienced professional (3+ years)"}
WORKING = {"early", "mid", "senior", "returner", "experienced", "working"}


def options():
    return {"levels": LEVELS, "tracks": TRACKS, "years": YEARS, "subjects": SUBJECTS,
            "subjectLevels": SUBJECT_LEVELS, "fields": FIELDS, "completed": COMPLETED, "statuses": STATUSES}


def normalize(about, stage):
    raw = about.get("study") if isinstance(about, dict) else None
    if not isinstance(raw, dict):
        raise ValueError("Please choose your current study stage.")

    def choice(key, values):
        value = raw.get(key)
        if not isinstance(value, str) or value not in values:
            raise ValueError("Please complete your study details.")
        return value

    level = choice("level", LEVELS)
    info = {"level": level}
    if level in TRACKS:
        info["track"] = choice("track", TRACKS[level])
    track = info.get("track")
    years = YEARS.get(track if level == "preu" else level)
    if years:
        info["year"] = choice("year", years)
    if level == "finished":
        if stage != choice("status", ACCEPTED_STATUSES):
            raise ValueError("Please choose your current status.")
        info["status"] = stage
        info["completed"] = choice("completed", COMPLETED)
        role = raw.get("role")
        if stage in WORKING and isinstance(role, str) and role.strip():
            info["role"] = role.strip()[:60]
    elif stage != "student":
        raise ValueError("Please choose your current study stage.")

    if track in SUBJECT_LEVELS:
        selected = raw.get("subjects")
        if (not isinstance(selected, list) or not selected or len(selected) > len(SUBJECTS)
                or any(not isinstance(value, str) or value not in SUBJECTS for value in selected)
                or ({"none", "unsure"}.intersection(selected) and len(selected) != 1)):
            raise ValueError("Please select your subjects or choose Not sure.")
        info["subjects"] = sorted(set(selected))
    else:
        info["field"] = choice("field", FIELDS)
    programme = raw.get("programme")
    if level in {"poly", "ite", "ug", "pg"} and isinstance(programme, str) and programme.strip():
        info["programme"] = programme.strip()[:100]
    return info


def profile_education(info):
    level = info["level"]
    pathway = COMPLETED[info["completed"]] if level == "finished" else LEVELS[level]
    details = []
    if info.get("track"):
        details.append(TRACKS[level][info["track"]])
    if info.get("year"):
        details.append(YEARS[info["track"] if level == "preu" else level][info["year"]])
    if info.get("subjects"):
        details.extend(SUBJECTS[key] for key in info["subjects"])
    elif info.get("field"):
        details.append(FIELDS[info["field"]])
    if info.get("programme"):
        details.append(info["programme"])
    return {"level": pathway, "field": " · ".join(details)}


NUS = ("NUS Medicine", "https://medicine.nus.edu.sg/prospective-students/nus-medicine-pre-requisites/")
NTU = ("NTU Medicine", "https://www.ntu.edu.sg/medicine/education/bachelor-of-medicine-and-bachelor-of-surgery-(mbbs)/entry-requirements")
DUKE = ("Duke-NUS MD admissions", "https://www.duke-nus.edu.sg/admissions/duke-nus-medicine-programmes/admissions-requirements")
DENTISTRY = ("NUS Dentistry", "https://www.dentistry.nus.edu.sg/ug/prospective-students/")
PHARMACY = ("NUS Pharmacy", "https://pharmacy.nus.edu.sg/study/undergraduate/bachelor-of-pharmacy/")
NURSING = ("NUS Nursing", "https://medicine.nus.edu.sg/nursing/education-admissions/undergraduate/bachelor-of-science-nursing-bachelor-of-science-nursing-honours/admission-requirements/")
RULES = {"doctor": ((NUS, NTU, DUKE), {"bio", "physics"}),
         "dentist": ((DENTISTRY,), {"bio", "physics"}),
         "pharmacist": ((PHARMACY,), {"bio", "physics", "math", "fmath"}),
         "nurse": ((NURSING,), set())}


def pathway_for(career_id, info):
    sources, companions = RULES.get(career_id, ((), set()))
    level, track = info["level"], info.get("track")
    subjects = set(info.get("subjects", ()))

    def note(title, detail):
        return {"title": title, "detail": detail, "sources": sources}

    if career_id == "doctor" and (level in {"ug", "pg"} or info.get("completed") in {"degree", "postgrad"}):
        return note("Explore a graduate route",
                    "Duke-NUS accepts applicants in the final year of, or with, a bachelor’s degree in any discipline. Check its other requirements, including the MCAT or GAMSAT.")
    if sources and level == "secondary":
        detail = ("When you choose a pre-university route, look for Chemistry plus Biology or Physics at the required level."
                  if career_id != "pharmacist" else
                  "When choosing pre-university subjects, check the required level of Chemistry and a second accepted science or mathematics subject.")
        if career_id == "nurse":
            detail = "Compare recognised nursing diploma and degree routes. For NUS Nursing via A-Levels, check which two H2 subjects are accepted."
        return note("Plan your subjects", detail)
    if sources and level == "poly":
        return note("Check your diploma route",
                    "Look up your exact diploma on the university’s accepted list and check its grades and selection requirements.")
    if career_id == "nurse" and track in {"jc", "mi", "nus_high"} and "unsure" not in subjects:
        if len(subjects.intersection({"bio", "chem", "computing", "physics", "math"})) >= 2:
            return note("Subject combination matches", "You selected two subjects accepted for this NUS Nursing route. Check grades and the other entry requirements.")
        return note("Check a missing prerequisite", "This NUS Nursing route asks for two subjects from Biology, Chemistry, Computing, Physics and Mathematics at the required level.")
    checked_subjects = track in SUBJECT_LEVELS and (career_id in {"doctor", "dentist"} or
                                                   (career_id == "pharmacist" and track in {"jc", "mi"}))
    if sources and checked_subjects and "unsure" not in subjects:
        if "chem" in subjects and subjects.intersection(companions):
            detail = ("Your selected subjects match a published subject combination. Check grades, your exact qualification, and any tests or interviews.")
            if career_id == "doctor" and track == "class12":
                detail = "Your selected subjects match NUS Medicine’s published Year 12 subject combination. Check your exact qualification, final results and supplementary requirements."
            return note("Subject combination matches", detail)
        if "chem" not in subjects:
            detail = "Chemistry is missing from the subjects you selected. Check whether you can take it at the required level or use another recognised route."
        elif career_id == "pharmacist":
            detail = "Add Biology, Physics, Mathematics or Further Mathematics at the required level to plan this A-Level route."
        else:
            detail = "Biology or Physics is missing from the subjects you selected. Check the accepted subject levels and alternative routes."
        return note("Check a missing prerequisite", detail)
    if sources:
        return note("Check entry requirements", "Use the university’s rules for your exact qualification, subjects and grades.")
    detail = {
        "secondary": "Compare post-secondary courses that give you a way to explore this career.",
        "preu": "Check which courses lead to this career and compare their entry subjects with yours.",
        "poly": "Check which roles or further courses accept your diploma.",
        "ite": "Compare entry roles, apprenticeships and diploma pathways in this field.",
        "ug": "Check which entry routes or further courses fit your degree and major.",
        "pg": "Compare specialist entry routes and any professional qualifications for this career.",
    }.get(level, "Compare your completed qualification with the role’s entry and training requirements.")
    return note("Explore the education pathway", detail)


PRACTICE_REQUIREMENTS = {
    "doctor": "Medical practice in Singapore requires Singapore Medical Council registration and a valid practising certificate.",
    "dentist": "Dental practice in Singapore requires Singapore Dental Council registration and a valid practising certificate.",
    "pharmacist": "Pharmacy practice in Singapore requires Singapore Pharmacy Council registration and a valid practising certificate.",
    "nurse": "Nursing in Singapore requires Singapore Nursing Board registration or enrolment and a valid practising certificate.",
}


def extended_pathway_for(career_id, name, category, info):
    if career_id not in PRACTICE_REQUIREMENTS:
        return study_routes.pathway_for(career_id, name, category, info)
    if info["level"] == "finished" and info["completed"] == "secondary":
        info = {**info, "level": "secondary"}
    pathway = pathway_for(career_id, info)
    if career_id == "doctor":
        pathway["sources"] = (*pathway["sources"], study_routes.SMC)
    if info.get("track") == "class12" and career_id in {"doctor", "dentist"}:
        pathway["detail"] += " Check NUS’s rules for your specific qualification and when final results must be available."
    return {**pathway, "requirement": PRACTICE_REQUIREMENTS[career_id]}
