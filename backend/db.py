"""
Database (Supabase / Postgres)
- careers   : the career catalogue (name, category, traits, skills, path type, route...)
- questions : the scenario question bank (8 options each, with trait points)
- profiles  : every player's structured profile (Task 1), AI analysis (Task 2) and job matches (Task 3)
- jobs      : the structured job database collected from MyCareersFuture (Task 3)
- api_calls : one row per AI or job call, for the shared rate limit and the daily AI cap

If SUPABASE_URL / SUPABASE_KEY are not set, everything is kept in memory
(handy for local testing; it is lost when the server restarts).
"""

import json
import os
import uuid
from datetime import datetime, timedelta, timezone

SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")
CACHE_HOURS = 12

if SUPABASE_URL and SUPABASE_KEY:
    from supabase import create_client
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
else:
    supabase = None
    memory_profiles = {}
    memory_jobs = {}
    memory_calls = []          # (time, ip, path)

JOB_COLUMNS = ["id", "search_term", "title", "company", "salary_min", "salary_max", "salary_type",
               "min_experience", "skills", "position_level", "employment_type", "location",
               "description", "url", "posted_date", "expiry_date"]


DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


# ---------- Careers and questions ----------

def load_catalog():
    """Return (categories, careers, questions). Careers is a dict keyed by id.
    Reads the Supabase tables; falls back to data/*.json if Supabase is not set up or still empty."""
    with open(os.path.join(DATA_DIR, "careers.json"), encoding="utf-8") as file:
        seed = json.load(file)
    categories = seed["categories"]
    careers, questions = [], []
    # Preview deployments test catalogue edits before they are seeded into the shared database
    if supabase and os.environ.get("VERCEL_ENV") != "preview":
        try:
            careers = supabase.table("careers").select("*").execute().data
            questions = supabase.table("questions").select("*").order("position").execute().data
        except Exception as error:
            print("Could not read careers/questions from Supabase, using data/*.json:", error)
            careers, questions = [], []
    if not careers or not questions:
        careers = seed["careers"]
        with open(os.path.join(DATA_DIR, "questions.json"), encoding="utf-8") as file:
            questions = json.load(file)["questions"]
    # data/careers.json is the source of truth for which careers exist and what they are called;
    # database rows only add to it, so a catalogue edit works before it is re-seeded
    stored = {career["id"]: career for career in careers}
    careers = [{**stored.get(career["id"], {}), **career} for career in seed["careers"]]
    for question in questions:
        question.pop("position", None)
        if not question.get("stages"):
            question.pop("stages", None)          # no stages = asked to everyone
    return categories, {career["id"]: career for career in careers}, questions


# ---------- Profiles ----------

def save_result(profile, analysis, keep_days=30):
    """Save the profile and AI result, and return the new id. Results older than keep_days are deleted."""
    row = {
        "name": profile["name"],
        "stage": profile["stage"],
        "career": profile["chosen"]["name"],
        "profile": profile,
        "analysis": analysis,
    }
    if supabase:
        result = supabase.table("profiles").insert(row).execute()
        try:
            cutoff = (datetime.now(timezone.utc) - timedelta(days=keep_days)).isoformat()
            supabase.table("profiles").delete().lt("created_at", cutoff).execute()
        except Exception as error:
            print("Could not delete old results:", error)
        return result.data[0]["id"]

    profile_id = str(uuid.uuid4())
    memory_profiles[profile_id] = {"id": profile_id, **row, "jobs": None,
                                   "created_at": datetime.now(timezone.utc).isoformat()}
    return profile_id


def get_result(profile_id):
    if supabase:
        result = supabase.table("profiles").select("*").eq("id", profile_id).execute()
        return result.data[0] if result.data else None
    return memory_profiles.get(profile_id)


def save_job_matches(profile_id, job_matches):
    if supabase:
        supabase.table("profiles").update({"jobs": job_matches}).eq("id", profile_id).execute()
    else:
        memory_profiles[profile_id]["jobs"] = job_matches


# ---------- Jobs ----------

def save_jobs(jobs):
    now = datetime.now(timezone.utc).isoformat()
    rows = [{**{column: job.get(column) for column in JOB_COLUMNS}, "fetched_at": now} for job in jobs]
    if not rows:
        return
    if supabase:
        supabase.table("jobs").upsert(rows).execute()
        # Listings older than a week are stale: drop them so the table stays small
        week_ago = (datetime.now(timezone.utc) - timedelta(days=7)).isoformat()
        supabase.table("jobs").delete().lt("fetched_at", week_ago).execute()
    else:
        for row in rows:
            memory_jobs[row["id"]] = row


def get_cached_jobs(search_term):
    """Jobs fetched for this keyword in the last CACHE_HOURS hours (or an empty list)."""
    since = datetime.now(timezone.utc) - timedelta(hours=CACHE_HOURS)
    if supabase:
        result = (supabase.table("jobs").select("*").eq("search_term", search_term)
                  .gte("fetched_at", since.isoformat()).execute())
        rows = result.data
    else:
        rows = [row for row in memory_jobs.values()
                if row["search_term"] == search_term and datetime.fromisoformat(row["fetched_at"]) >= since]
    return [{column: row.get(column) for column in JOB_COLUMNS} for row in rows]


# ---------- API call counter (shared rate limit + daily AI cap) ----------

def record_api_call(ip, path, window_minutes, ai_paths):
    """Log this call and return (calls by this IP to this path in the window, AI calls in the last 24 hours)."""
    now = datetime.now(timezone.utc)
    window_start = (now - timedelta(minutes=window_minutes)).isoformat()
    day_start = (now - timedelta(days=1)).isoformat()
    if supabase:
        supabase.table("api_calls").insert({"ip": ip, "path": path}).execute()
        by_ip = (supabase.table("api_calls").select("id", count="exact", head=True)
                 .eq("ip", ip).eq("path", path).gte("at", window_start).execute()).count or 0
        today = (supabase.table("api_calls").select("id", count="exact", head=True)
                 .in_("path", ai_paths).gte("at", day_start).execute()).count or 0
        if by_ip == 1 and today % 50 == 1:          # now and then, drop rows older than 2 days
            supabase.table("api_calls").delete().lt("at", (now - timedelta(days=2)).isoformat()).execute()
        return by_ip, today

    memory_calls.append((now.isoformat(), ip, path))
    memory_calls[:] = [call for call in memory_calls if call[0] >= day_start]
    by_ip = sum(1 for at, who, where in memory_calls if who == ip and where == path and at >= window_start)
    today = sum(1 for at, who, where in memory_calls if where in ai_paths)
    return by_ip, today
