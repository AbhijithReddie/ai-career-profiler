"""
Shared setup for the tests: paths, fake Groq, fake MyCareersFuture.
The tests never call the real Groq or MyCareersFuture, so they run offline and for free.
"""

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))     # "app" = the Flask backend

# Always test with the in-memory database and a fake AI key
for name in ["SUPABASE_URL", "SUPABASE_KEY", "API_KEY"]:
    os.environ.pop(name, None)
os.environ["GROQ_API_KEY"] = "test-key"
os.environ["RATE_LIMIT"] = "0"

SAMPLE_JOBS = json.loads((ROOT / "tests" / "fixtures" / "mcf_sample.json").read_text())


class FakeJobResponse:
    def raise_for_status(self):
        pass

    def json(self):
        return SAMPLE_JOBS


job_api_calls = []


def fake_job_api(url, params=None, **kwargs):
    job_api_calls.append(params["search"])
    return FakeJobResponse()


def broken_job_api(*args, **kwargs):
    import requests
    raise requests.ConnectionError("network down")


def fake_story(data):
    """A Groq-like answer built from the profile the model receives."""
    chosen = data["chosen_career"]
    return {
        "headline": "A test headline",
        "summary": "A test summary.",
        "strengths": [{"title": "Strength", "detail": "Because of an answer."}] * 3,
        "transferable_skills": ["Excel", "Teamwork", "Planning", "Problem solving"],
        "careers": [{"id": match["id"], "why": f"Why {match['name']}.", "first_step": "Step."}
                    for match in data["career_matches"]],
        "gap_plan": [{"skill": skill, "how": f"Learn {skill}."} for skill in chosen["missing_skills"]],
        "roadmap": [{"step": "This month", "action": "Start."}, {"step": "Months 2-3", "action": "Build."},
                    {"step": "Months 4-6", "action": "Project."}, {"step": "6-12 months", "action": "Apply."}],
        "singapore_tip": "A Singapore tip.",
    }


def fake_match(data):
    """A Groq-like career pick. It deliberately chooses from the BOTTOM of our shortlist,
    so the tests can prove the AI's decision is the one that is used."""
    shortlist = data["shortlist"]
    picks = [shortlist[-1], shortlist[-2], shortlist[0]]
    return {"matches": [{"id": item["id"], "fit": 90 - index * 5, "reason": f"AI reason for {item['name']}."}
                        for index, item in enumerate(picks)]}


class FakeGroq:
    """Replaces only the network call inside the Groq library, so the real
    LangChain chain (ChatPromptTemplate -> ChatGroq -> JsonOutputParser) still runs."""
    last_request = {}
    broken = False

    @staticmethod
    def create(self, **kwargs):
        import time
        from groq.types.chat import ChatCompletion
        if FakeGroq.broken:
            raise RuntimeError("Groq is down")
        FakeGroq.last_request = kwargs
        data = json.loads(kwargs["messages"][1]["content"])
        if "selected_answer" in data:
            reply = {"message": f"Congratulations! Explore {data['career']} and see how the day-to-day work feels."}
        else:
            reply = fake_match(data) if "shortlist" in data else fake_story(data)
        return ChatCompletion.model_validate({
            "id": "test", "object": "chat.completion", "created": int(time.time()), "model": kwargs["model"],
            "choices": [{"index": 0, "finish_reason": "stop",
                         "message": {"role": "assistant", "content": json.dumps(reply)}}],
            "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2},
        })


def install_fakes():
    import requests
    from groq.resources.chat.completions import Completions
    requests.get = fake_job_api
    Completions.create = FakeGroq.create


ABOUT_DEFAULT = {"education": "degree", "field": "it_eng", "experience": "internship", "skills": []}


def play_game(client, stage, target_career=None, pick=0, about=None):
    """Answer the game through the API, then ask the AI for the matches.
    With a target career, answer like that career would."""
    import quiz
    about = about or (ABOUT_WORKING if stage in ["working", "switcher"] else ABOUT_DEFAULT)
    answers = []
    while True:
        reply = client.post("/api/next", json={"stage": stage, "answers": answers, "about": about}).get_json()
        if reply["done"]:
            done = client.post("/api/match", json={"stage": stage, "answers": answers, "about": about})
            return answers, done.get_json()
        question = quiz.QUESTIONS_BY_ID[reply["question"]["id"]]
        if target_career:
            traits = quiz.CAREERS[target_career]["traits"]
            pick_index = max(range(len(question["options"])), key=lambda i: quiz.cosine(question["options"][i]["traits"], traits))
        else:
            pick_index = pick
        answers.append({"q": question["id"], "o": pick_index})


ABOUT_FRESHER = {"education": "degree", "field": "it_eng", "skills": ["SQL", "Excel"],
                 "other_skills": "Python, Canva", "experience": "internship"}
ABOUT_WORKING = {"education": "ite_diploma", "field": "business", "skills": ["Excel"],
                 "years": "3_5", "role": "Operations Executive"}
