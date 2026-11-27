"""
Quick live test of Task 3 (job collection + matching) against MyCareersFuture.

Run from the backend folder:
    python test_live_jobs.py
    python test_live_jobs.py data_analyst "SQL, Excel, Python" 0
"""

import sys

import jobs
import quiz

career_id = sys.argv[1] if len(sys.argv) > 1 else "data_analyst"
skills = [skill.strip() for skill in (sys.argv[2] if len(sys.argv) > 2 else "SQL, Excel, Python").split(",")]
years = int(sys.argv[3]) if len(sys.argv) > 3 else 0

profile = {"chosen": {"id": career_id}, "skills": skills, "experience": {"years": years}}
print(f"Searching MyCareersFuture for '{quiz.CAREERS[career_id]['search']}' with skills {skills}, {years} years ...\n")

result = jobs.find_jobs(profile)
if result["message"]:
    print(result["message"])
print(f"Jobs collected: {result.get('total_found', 0)}   |   Showing top {len(result['jobs'])}\n")

for job in result["jobs"]:
    print(f"{job['match_score']:>3}%  {job['title']}  -  {job['company']}")
    print(f"      salary {job['salary_min']}-{job['salary_max']}  |  min {job['min_experience']} yrs")
    print(f"      matched: {', '.join(job['matched_skills']) or '-'}")
    print(f"      missing: {', '.join(job['missing_skills']) or '-'}")
    print(f"      {job['url']}\n")
