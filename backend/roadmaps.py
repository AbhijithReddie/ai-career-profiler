"""Singapore career pathways shared by the booth, mobile pamphlet and PDF."""

import json
from pathlib import Path

DATA = Path(__file__).parent / "data"


def load_roadmaps():
    paths = sorted(DATA.glob("roadmaps-*.json"))
    roadmaps = {}
    for path in paths:
        group = json.loads(path.read_text(encoding="utf-8"))
        if roadmaps.keys() & group.keys():
            raise ValueError(f"Duplicate career roadmap in {path.name}")
        roadmaps.update(group)
    return roadmaps


ROADMAPS = load_roadmaps()

FALLBACK = {
    "stages": [
        ("Confirm the route", "Compare Singapore entry roles and official training pathways. Check whether the occupation requires a recognised qualification or registration."),
        ("Choose relevant training", "Compare course outcomes and entry conditions with job listings. Ask an education and career guidance adviser which route fits your starting point."),
        ("Get supervised experience", "Look for an internship, apprenticeship or workplace placement with feedback. Keep examples of work you can discuss with permission."),
        ("Check entry requirements", "Read current employer and regulator guidance, prepare evidence of your experience and apply for suitable entry roles or further training."),
    ],
    "do": "Use current Singapore requirements to confirm your next step.",
    "dont": "Treat a quiz result or a short course as a professional qualification.",
    "sources": [("MOE post-secondary pathways", "https://www.moe.gov.sg/post-secondary"),
                ("Skills Framework", "https://www.skillsfuture.gov.sg/skills-framework")],
}


def roadmap_for(profile):
    chosen = profile["chosen"]
    route = ROADMAPS.get(chosen["id"], FALLBACK)
    education = profile.get("education", {}).get("level", "").lower()
    school_stage = profile.get("stage_label") == "Student" or profile.get("stage") == "education_only"
    school = route.get("school") if school_stage and "secondary" in education else None
    pathway = chosen.get("pathway")
    if pathway:
        if pathway["sources"] or school is None:
            school = (pathway["title"], pathway["detail"])
        sources = {}
        for label, url in [*pathway["sources"], *route["sources"]]:
            sources.setdefault(url, label)
        return {**route, "starting_point": school, "sources": [(label, url) for url, label in sources.items()]}
    return {**route, "starting_point": school}


def starting_title(route):
    stage = route["starting_point"] or route["stages"][0]
    return stage[0]
