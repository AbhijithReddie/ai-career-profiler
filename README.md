# Your AI Career Coach (AI Career Profiler)

> **Dec 2026 update (mentor feedback):** renamed to *Your AI Career Coach*; calmer, professional look for an older audience (no cartoons or game styling, larger text); life stages now cover mid-career (5–15 years), senior (15+ years) and returning-to-work visitors; the 7 questions were rewritten for working adults; suggested and searchable careers are limited to the roles BELLS short courses, SCTP programmes and diplomas lead into (`backend/courses.py`). The new question set is flow `booth-v10` (`guidance.COACH_ITEMS`).

An adaptive career game for the Singapore job market. In about 3 minutes the player tells us their education and experience, then answers 6–7 fun scenario questions (8 options each). The AI then picks their best careers from 157 careers in the database, explains their strengths and skill gaps, and they get **real, live Singapore job openings** with matched and missing skills, plus a PDF report.

```
Welcome → About you → Game (6-7 questions) → AI picks the careers → Your match → Career plan (why you fit, path & roadmap, jobs, QR) → PDF on phone
          [Task 1]                 [Task 1]   [Task 1]             [Task 2]   [Task 3]
```

| Module | Files |
|---|---|
| Task 1 – Career Assessment & User Profiling | `backend/quiz.py`, `build_profile()` in `backend/app.py` |
| Task 2 – AI Career Intelligence Engine | `backend/ai_engine.py` (LangChain: `langchain-groq` ChatGroq + `langchain-core` prompt & JSON parser) |
| Task 3 – Job Intelligence & Matching Engine | `backend/jobs.py`, `jobs` table in `backend/db.py` / `schema.sql` |
| Task 4 – Application & Integration | `web/src/` (React app: `App.jsx` flow, `screens/` one file per screen, `components/ui.jsx`), `web/scripts/art.py` (cartoons, exported to `web/public/art`), `backend/report.py` (PDF), `backend/access.py` (who may call the API) |
| Tests | Backend: `tests/` (Pytest). Frontend: `web/tests/unit` (Vitest + React Testing Library) and `web/tests/e2e` (Playwright). All run on every push (`.github/workflows/ci.yml`); report in `TESTING.md` |

---

## Line-by-line checklist

### Task 1 – Know Your Player
| Key activity | Done | How |
|---|---|---|
| Design questions for freshers and experienced professionals | ✅ | 36 scenario questions with 8 options each, stored in the `questions` table. Students and freshers get their own questions (first week at a job, favourite school project); working professionals and switchers get theirs (best workday, promotion choice). The About-you step also differs: early experience vs years + job title. |
| Capture education | ✅ | About you: education level + field of study |
| Capture technical skills | ✅ | About you: tap-chips of the skills needed for the player's top careers, plus free text for other skills |
| Capture soft skills | ✅ | 8 soft-skill scores (Communication, Teamwork, Leadership, Problem Solving, Creativity, Organisation, Adaptability, Empathy) calculated from game answers |
| Capture interests | ✅ | 10 interest traits scored 0–100 from game answers |
| Capture work experience | ✅ | Working / switching: years + current job title. Students / freshers: internship, part-time, projects or none |
| Adaptive question flows | ✅ | Each next question is chosen live to split the leading careers (adaptive question selection). Stops early once one career is clearly ahead. |
| Scoring and profiling logic | ✅ | Trait points → shortlist of 20 realistic careers from the 157 in the `careers` table (similarity × education path) → **the AI picks the top 3** → AI match %, skills-ready %, overall fit |
| Structured profile for AI | ✅ | JSON: stage, education, skills, experience, interests, soft_skills, answers, matches, chosen (saved in `profiles`) |

### Task 2 – Find Your Superpower
| Key activity | Done | How |
|---|---|---|
| LLM prompts and AI analysis logic | ✅ | LangChain chain: `ChatPromptTemplate` → `ChatGroq` (`llama-3.3-70b-versatile`, JSON mode) → `JsonOutputParser`; output checked and filled from a backup if anything is missing |
| Strengths, interests, transferable skills | ✅ | 3 strengths with evidence, interest profile, 4–6 transferable skills |
| Recommend career paths and job roles | ✅ | Top 3 career matches, each with AI reasoning and a first step |
| Career-fit scores and reasoning | ✅ | Overall fit = 70% personality match + 30% skills ready, shown for all 3 careers with reasoning |
| Skill gaps for recommended roles | ✅ | Have vs missing skills for every recommended career, plus how to learn each missing skill |
| Personalised learning roadmap | ✅ | 4 steps (this month → 12 months) built around the missing skills, plus a Singapore tip |

### Task 3 – Hunt the Opportunity
| Key activity | Done | How |
|---|---|---|
| Research job portals, APIs and data sources | ✅ | MyCareersFuture.gov.sg (Workforce Singapore's national job portal). Its public search API returns live listings with skills, salary and experience. |
| Collect and clean job listing data | ✅ | `collect_jobs()` + `clean_job()`: strip HTML, pick title, company, salary, experience, skills, level, location, dates, link |
| Extract requirements, skills, experience | ✅ | Skills list (key skills first), minimum years of experience, position level, employment type |
| Build a structured job database | ✅ | `jobs` table in Supabase, upserted by job id and re-used for 12 hours as a cache |
| Profile-to-job matching | ✅ | Score = 50% skill overlap + 30% title match + 20% experience fit |
| Rank opportunities | ✅ | Sorted by match score, top 8 shown |
| Matched and missing skills per job | ✅ | ✓ skills you have / + skills to build on every job card, plus the "Apply on MyCareersFuture" link |


### Task 4 – Build the Final Experience
| Key activity | Done | How |
|---|---|---|
| Design and develop the application interface | ✅ | React app with cartoon art for every question and career; works on desktop and phone, survives a refresh, Back button works, WCAG AA colour contrast |
| Build the complete user journey | ✅ | Welcome → game → AI guess (with "Not quite") → About you → dashboard → scan QR for the PDF, with Undo and Play again |
| Integrate assessment, AI and job-matching modules | ✅ | Frontend calls `/api/next` (Task 1), `/api/result` (Task 1 + 2) and `/api/jobs` (Task 3); everything is saved in one profile row |
| Career dashboard: strengths, career fit, skill gaps, job matches | ✅ | KPI row (overall fit, personality, skills ready, live jobs) + tabs: Dashboard (strengths, career-fit comparison, interests, soft skills, transferable skills), Skill gap & roadmap (coverage ring, have / missing, how to close each gap, roadmap), Job matches (ranked live jobs, experience filter, Apply links) |
| Personalised downloadable career report | ✅ | The dashboard shows a unique QR code. The player scans it, and the PDF (profile, scores, strengths, skill gap plan, roadmap, career matches, job links) downloads on their own phone - nothing is saved on the booth computer. Links expire after 30 days. |
| End-to-end testing and troubleshooting | ✅ | 46 backend tests, 10 React tests and 3 end-to-end browser tests (desktop + phone), run automatically on GitHub; see `TESTING.md` |

---

## API

| Method | Endpoint | Body | Returns |
|---|---|---|---|
| GET | `/api/health` | – | server, database and AI status |
| POST | `/api/next` | `{"stage", "answers": [{"q": "zombie", "o": 2}]}` | next question, or `done` + top 3 matches + About-you options |
| POST | `/api/result` | `{"name", "stage", "answers", "career_id", "about": {...}}` | structured profile + AI analysis (saved) |
| POST | `/api/jobs` | `{"profile_id"}` | ranked Singapore jobs with matched / missing skills |
| GET | `/api/result/<id>` | – | saved profile, analysis and jobs |
| GET | `/r/<id>` | – | mobile page opened by the QR code; starts the PDF download (public, no API key) |
| GET | `/r/<id>/report.pdf` | – | the player's PDF report |

`stage`: `student`, `fresher`, `working` or `switcher`.
`about`: `education`, `field`, `skills` (list), `other_skills` (text), plus `experience` (students / freshers) or `years` + `role` (working / switching).

---

## Run locally (Windows PowerShell)

```powershell
# Terminal 1 – backend
cd C:\Users\abhij\Downloads\ai-career-profiler\backend
pip install -r requirements.txt
$env:GROQ_API_KEY="your-groq-key"        # optional; without it the career-guide fallback is used
python app.py

# Terminal 2 – frontend (React)
cd C:\Users\abhij\Downloads\ai-career-profiler\web
npm install
npm run dev                              # opens http://localhost:5173
```
The React app calls `http://127.0.0.1:5000` by default; set `VITE_BACKEND_URL` in `web/.env.local` to change it.

Run all automated tests:
```powershell
python -m pytest tests -q          # backend (project folder)
cd web
npm test                           # React unit tests
npx playwright install chromium    # once
npm run e2e                        # end-to-end tests in a real browser (backend mocked)
```

Test the live job search on its own (backend folder):
```powershell
python test_live_jobs.py
python test_live_jobs.py software_engineer "Python, Java, Git" 1
```

Without Supabase keys the app keeps data in memory; to save to Supabase also set `$env:SUPABASE_URL` and `$env:SUPABASE_KEY` before `python app.py`.


### Testing the QR code with your real phone (same Wi-Fi)
On your laptop the backend normally listens only to itself (`127.0.0.1`), which a phone cannot reach. To try the QR code locally:
1. Find your laptop's Wi-Fi address: run `ipconfig` and copy the **IPv4 Address** (for example `192.168.1.25`).
2. Start the backend like this (allow Python through the Windows firewall if asked):
```powershell
$env:HOST="0.0.0.0"
$env:PUBLIC_BACKEND_URL="http://192.168.1.25:5000"
python app.py
```
3. Play a game, scan the QR code with a phone on the **same Wi-Fi**, and the report downloads.

After deployment none of this is needed: the QR code automatically points to your Vercel URL.

---

## Deploy (private first)

1. **GitHub:** push this folder to a private repo (never commit `.env`).
2. **Supabase:** New project (Singapore) → SQL Editor → run `backend/schema.sql`. Copy the Project URL and the service_role key, then load the careers and questions: set `$env:SUPABASE_URL` / `$env:SUPABASE_KEY` and run `python seed_catalog.py` in the backend folder.
   (If you created tables from an older version, run `drop table if exists profiles, jobs;` first.)
3. **Groq:** console.groq.com → API Keys → create a key.
4. **Vercel (backend):** import the repo, Root Directory `backend`. Environment variables: `GROQ_API_KEY`, `SUPABASE_URL`, `SUPABASE_KEY`, `API_KEY` (any long random text, for trusted scripts), `ALLOWED_ORIGINS`, optional `RATE_LIMIT`, `DAILY_AI_LIMIT`, `APP_PASSWORD`, `REPORT_DAYS` (see `backend/.env.example`). Deploy and check `/api/health`. Under Settings → Deployment Protection, turn **Vercel Authentication off**. `vercel.json` runs it in Singapore (`sin1`).
5. **Vercel (frontend):** import the same repo as a second project, Root Directory `web` (Vite is detected automatically). Environment variable: `VITE_BACKEND_URL` (the backend's Vercel URL). Then add the frontend's address to the **backend** project as `ALLOWED_ORIGINS` (comma-separated if more than one) and redeploy the backend.
   - A React app runs in the browser and cannot hide a key, so the backend accepts calls from the listed websites instead of `API_KEY`. Because scripts can copy a website's address, the AI endpoints also have a per-IP limit (`RATE_LIMIT`, default 20 per 10 minutes) and a daily cap for everyone (`DAILY_AI_LIMIT`, default 1500), both counted in the `api_calls` table so every server instance shares them. `/api/result` only accepts career picks signed by `/api/match`.
6. **Render (optional second address):** `render.yaml` builds the same React app from `web/` and serves it with `web/scripts/serve.py` (security headers included). Add its address to `ALLOWED_ORIGINS` (or `ALLOWED_ORIGIN_REGEX`) on the backend. The free plan sleeps when idle, so Vercel stays the main address.

### Notes
- Job data comes from MyCareersFuture's public search API, the same one its website uses. It is not a formally documented open-data API, so check Workforce Singapore's terms of use before a public launch, and keep the 12-hour cache to stay gentle on it.
- If Groq or MyCareersFuture is unavailable, the app still works: the career guide replaces the AI text, and the job section shows a link to search MyCareersFuture directly.
- The React frontend loads instantly on Vercel; the Render copy can take about 50 seconds to wake up after being idle. The AI steps take 5-20 seconds; the first guess's plan is prepared while the player reads it.

## Using your own pictures
Cartoons are drawn in code (`web/scripts/art.py`) and exported as SVG files with `python web/scripts/export_art.py`. To use your own artwork, replace the SVG in `web/public/art/careers/` or `web/public/art/questions/` (keep the file name).


## Career and question database

- `backend/data/careers.json` - 157 careers in 19 categories (traits, 5 key skills, job search term, path type, usual route)
- `backend/data/questions.json` - 36 scenario questions, 8 options each
- `python seed_catalog.py` copies both into the Supabase tables `careers` and `questions` (run again after editing the files).
- The backend reads the tables at start-up. Without Supabase keys (or if the tables are empty) it reads the JSON files directly.
