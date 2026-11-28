"""
AI Career Profiler - Task 3: Hunt the Opportunity (Job Intelligence & Matching Engine)

Data source: MyCareersFuture (mycareersfuture.gov.sg), Singapore's national job portal
run by Workforce Singapore. Its public search API returns live listings with title,
company, salary, minimum years of experience, a skills list and the job link.

Steps
-----
1. collect   : search the API with the career's keyword (cached for 12 hours in the database)
2. clean     : turn each raw listing into a tidy record (strip HTML, pick the fields we need)
3. extract   : requirements = skills list + minimum years of experience + position level
4. store     : save the clean jobs in the "jobs" table (Supabase) = the structured job database
5. match     : compare each job with the player's skills, target career and experience
6. rank      : sort by match score and keep the best ones
7. explain   : matched skills vs missing skills for every job, plus the application link
"""

import html
import re
from urllib.parse import quote_plus

import requests

import db
import quiz

API_URL = "https://api.mycareersfuture.gov.sg/v2/jobs"
SEARCH_PAGE = "https://www.mycareersfuture.gov.sg/search?search="
FETCH_LIMIT = 40
SHOW_TOP = 8


# ---------- 1. Collect ----------

def collect_jobs(search_term):
    """Return clean jobs for a keyword: from the cache if fresh, otherwise from the API."""
    try:
        cached = db.get_cached_jobs(search_term)
    except Exception as error:
        print("Could not read the job cache:", error)
        cached = []
    if cached:
        return cached

    response = requests.get(API_URL, params={"search": search_term, "limit": FETCH_LIMIT},
                            headers={"User-Agent": "AI-Career-Profiler/1.0"}, timeout=10)
    response.raise_for_status()
    raw_jobs = response.json().get("results", [])

    jobs = [clean_job(raw, search_term) for raw in raw_jobs]
    jobs = [job for job in jobs if job["title"] and job["url"]]
    try:
        db.save_jobs(jobs)
    except Exception as error:          # the listings are still shown, just not cached
        print("Could not cache jobs:", error)
    return jobs


# ---------- 2 + 3. Clean and extract requirements ----------

def clean_text(text):
    text = re.sub(r"<[^>]+>", " ", text or "")
    return " ".join(html.unescape(text).split())


def clean_job(raw, search_term):
    company = (raw.get("hiringCompany") or {}).get("name") or (raw.get("postedCompany") or {}).get("name") or ""
    salary = raw.get("salary") or {}
    metadata = raw.get("metadata") or {}
    address = raw.get("address") or {}
    districts = address.get("districts") or []

    # Key skills first, then the rest
    skills = sorted(raw.get("skills") or [], key=lambda item: not item.get("isKeySkill"))
    skill_names = [item.get("skill", "").strip() for item in skills if item.get("skill")]

    return {
        "id": raw.get("uuid", ""),
        "search_term": search_term,
        "title": clean_text(raw.get("title")),
        "company": company.title(),
        "salary_min": salary.get("minimum"),
        "salary_max": salary.get("maximum"),
        "salary_type": ((salary.get("type") or {}).get("salaryType")) or "Monthly",
        "min_experience": raw.get("minimumYearsExperience") or 0,
        "skills": skill_names[:20],
        "position_level": ", ".join(item.get("position", "") for item in raw.get("positionLevels") or []),
        "employment_type": ", ".join(item.get("employmentType", "") for item in raw.get("employmentTypes") or []),
        "location": districts[0].get("region", "") if districts else "",
        "description": clean_text(raw.get("description"))[:600],
        "url": metadata.get("jobDetailsUrl", ""),
        "posted_date": metadata.get("newPostingDate"),
        "expiry_date": metadata.get("expiryDate"),
    }


# ---------- 5 + 6 + 7. Match, rank and explain ----------

def match_job(job, career_id, user_skills, user_years):
    job_text = (job["title"] + " " + " ".join(job["skills"]) + " " + job["description"]).lower()

    # Skills: which of the job's listed skills does the player already have?
    matched = [skill for skill in job["skills"] if any(quiz.same_skill(skill, mine) for mine in user_skills)]
    # The player's skills that the job description mentions also count
    for mine in user_skills:
        if mine not in matched and not any(quiz.same_skill(mine, skill) for skill in matched):
            if any(part.strip() and quiz.contains_words(part.strip(), job_text) for part in mine.lower().split("/")):
                matched.append(mine)
    missing = [skill for skill in job["skills"] if skill not in matched][:5]
    listed = max(1, min(len(job["skills"]), 8))
    skill_score = min(1, len(matched) / listed)

    # Title: does the job title match the target career?
    words = quiz.CAREERS[career_id]["search"].lower().split()
    title = job["title"].lower()
    title_score = 1 if all(word in title for word in words) else 0.5 if any(word in title for word in words) else 0

    # Experience: can the player meet the minimum years?
    gap = (job["min_experience"] or 0) - user_years
    experience_score = 1 if gap <= 0 else 0.5 if gap <= 2 else 0

    score = round(100 * (0.5 * skill_score + 0.3 * title_score + 0.2 * experience_score))
    return {**job, "match_score": score, "matched_skills": matched, "missing_skills": missing,
            "experience_ok": gap <= 0}


def find_jobs(profile):
    """Ranked Singapore jobs for the player's chosen career."""
    career_id = profile["chosen"]["id"]
    search_term = quiz.CAREERS[career_id]["search"]
    search_url = SEARCH_PAGE + quote_plus(search_term)

    try:
        jobs = collect_jobs(search_term)
    except Exception as error:
        print("Job search failed:", error)
        return {"jobs": [], "search_term": search_term, "search_url": search_url,
                "message": "Live job listings are not available right now."}

    ranked = [match_job(job, career_id, profile["skills"], profile["experience"]["years"]) for job in jobs]
    ranked.sort(key=lambda job: job["match_score"], reverse=True)
    for job in ranked:
        job.pop("description", None)
    return {"jobs": ranked[:SHOW_TOP], "search_term": search_term, "search_url": search_url,
            "total_found": len(jobs), "message": "" if ranked else "No open listings found for this role right now."}
