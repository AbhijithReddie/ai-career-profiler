# AI Career Profiler – Test Report

## How to run the tests

```powershell
cd C:\Users\abhij\Downloads\ai-career-profiler
python -m pytest tests -q        # backend: 46 tests
cd web
npm test                         # React: 10 tests (Vitest + React Testing Library)
npm run e2e                      # browser: 3 tests x desktop and phone (Playwright)
```

All tests run offline and cost nothing: Groq and MyCareersFuture are replaced by fakes (the real LangChain chain still runs), the database runs in memory, and the browser tests mock the API. GitHub Actions runs all three suites on every push (`.github/workflows/ci.yml`).

**Latest result (28 Nov 2026): backend 46 passed, React 10 passed, end-to-end 6 passed (3 tests on desktop and phone).**

---

## Automated test cases

### Task 1 – Assessment and profiling (`tests/test_backend.py`)
| # | Test | Checks |
|---|---|---|
| 1 | `test_health_check` | Backend is up |
| 2 | `test_game_length_for_every_stage` | Every stage finishes in 6–9 questions and returns 3 matches |
| 3 | `test_freshers_and_professionals_get_different_questions` | Students and working professionals get their own, non-overlapping stage questions |
| 4 | `test_questions_adapt_to_answers` | Different answers lead to different follow-up questions |
| 5 | `test_about_you_options_depend_on_stage` | Students are asked about early experience; professionals about years; skill chips are offered |
| 6 | `test_invalid_input_is_rejected` | Bad stage, wrong-stage question, bad option, bad About-you, unfinished game → 400 |
| 7 | `test_structured_profile_has_every_field` | Profile has education, skills (tapped + typed), experience, 10 interests, 8 soft skills, matches |
| 8 | `test_working_profile_records_years_and_role` | Years of experience and job title are stored |
| 9 | `test_skill_matching_rules` | Excel ≠ Excellent, Java ≠ JavaScript, SQL ≠ NoSQL, Tableau matches "Power BI / Tableau" |
| 10 | `test_fit_score_formula` | Overall fit = 70% personality + 30% skills ready |
| 11 | `test_engine_finds_the_right_career` | Players who answer mostly in character get their career in the top 3 at least 75% of the time |

### Task 2 – AI engine
| # | Test | Checks |
|---|---|---|
| 12 | `test_ai_receives_full_profile_in_json_mode` | The AI gets education, skills, experience, soft skills and all matches, in JSON mode |
| 13 | `test_ai_analysis_covers_every_point` | Strengths, transferable skills, reasoning for every match, a gap plan for every missing skill, 4-step roadmap, fit scores |
| 14 | `test_ai_reply_with_mistakes_is_repaired` | A wrong career id or missing fields from the AI are fixed automatically |
| 15 | `test_ai_down_uses_career_guide` | If Groq fails, the app still returns a full analysis |
| 15b | `test_ai_engine_uses_langchain` | The engine is a LangChain chain: ChatPromptTemplate → ChatGroq → JsonOutputParser |

### Task 3 – Job matching
| # | Test | Checks |
|---|---|---|
| 16 | `test_job_cleaning_extracts_requirements` | HTML stripped; company, key skills first, years, salary, link extracted |
| 17 | `test_jobs_are_ranked_with_matched_and_missing_skills` | Jobs sorted by match score; matched / missing skills and link present |
| 18 | `test_job_database_cache_avoids_repeat_calls` | 3 players, 1 API call; jobs stored in the job database |
| 19 | `test_experience_flag` | Jobs needing more experience than the player has are flagged |
| 20 | `test_job_site_down_gives_link_instead` | If MyCareersFuture is down, a friendly message and search link are shown |
| 21 | `test_saved_result_includes_jobs` | Saved result has profile, analysis and jobs; unknown id → 404 |
| 22 | `test_api_key_is_enforced` | Requests without the API key (and not from a listed website) are refused (401) |

### Task 4 – React app (`web/tests/unit/app.test.jsx`)
| # | Test | Checks |
|---|---|---|
| 23 | About-you validation | Missing answers show a message; chips announce their state (`aria-pressed`) |
| 24 | Full game | Welcome → About you → 6 questions → AI guess → 4-part plan → QR code; the plan request carries the server's signature |
| 25 | Plan written in the background | Accepting the first guess uses the plan prepared while the player read it (one AI call, not two) |
| 26 | Double tap | A double tap answers only once |
| 27 | Refresh | Reloading the page resumes the same question |
| 28 | Guess again | "Not quite" shows the next guess |
| 29 | AI matching fails | Clear message and a working "Try again" |
| 30 | Result not saved | The QR part explains why there is no code |
| 31 | Crash | A broken screen shows "Start again" instead of a blank page |
| 32 | Server down | The welcome page says the server cannot be reached |

### End-to-end in a real browser (`web/tests/e2e/game.spec.js`, desktop and phone)
| # | Test | Checks |
|---|---|---|
| 33 | Welcome to QR code | The built app plays through to the QR code |
| 34 | Back button | Back goes to the previous question and stays on the site |
| 35 | Refresh | A reload keeps the game |

### Security and reliability fixes from the 28 Nov 2026 audit (`tests/test_backend.py`)
| Test | Checks |
|---|---|
| `test_ai_endpoints_are_rate_limited_and_cannot_be_dodged` | A fake `X-Forwarded-For` header does not reset the per-IP limit |
| `test_daily_ai_cap_stops_all_ai_calls` | After the daily AI cap, AI calls return 429 |
| `test_result_only_accepts_picks_signed_by_the_server` | Missing or edited career picks are rejected |
| `test_non_object_json_body_is_a_clean_400` | A JSON list body no longer crashes the server |
| `test_security_headers_are_sent` | `nosniff` and `X-Frame-Options` on every response |
| `test_report_works_for_non_latin_names` | Chinese, Tamil and Hindi names download and print in the PDF |
| `test_database_failure_still_returns_the_plan` | A database outage still returns the career plan |
| `test_ai_story_with_wrong_types_is_repaired` | A malformed AI reply falls back field by field |
| `test_ai_guesses_are_sorted_by_score` | Guesses always run from the highest score down |

### QR code report links (`tests/test_backend.py`)
| # | Test | Checks |
|---|---|---|
| 29 | `test_report_link_opens_mobile_page_and_pdf` | `/r/<id>` shows the mobile page; `/r/<id>/report.pdf` returns a PDF as a download |
| 30 | `test_report_links_are_unique` | Every player gets a different link |
| 31 | `test_report_link_expires` | Old links return 410 (expired); unknown links return 404 |
| 32 | `test_report_links_work_without_api_key` | Phones can open report links even when the API key is switched on |

---

## Manual browser checks (done)
- Desktop (1000 px) and phone (400 px) layouts: questions, answer buttons, pictures, dashboard tabs.
- Speed: 0.1–0.4 s from tap to next question.
- Cartoon picture for all 21 questions and all 39 careers.
- PDF opens correctly and its "Apply" links are clickable.
- QR code decoded with a QR reader: it points to the player's own link, and opening it on a phone-sized browser starts the PDF download automatically.

## Integration issues found and fixed
| Issue | Cause | Fix |
|---|---|---|
| Each click took 3–4 s on Windows | `localhost` tries IPv6 first and waits ~2 s | Frontend uses `127.0.0.1`; one redraw per click |
| Answer options appeared in alphabetical order | Flask sorts JSON keys by default | `app.json.sort_keys = False` |
| "Excel" matched "Excellent communication" | Substring matching | Whole-word skill matching |
| Old frontend talking to new backend | Old files left after unzipping | Clear "can't reach server / server error" messages; replace the whole folder |

## Still to verify live (needs your keys / network)
These are covered by automated tests with fakes, but should be checked once for real:
- [ ] Groq: run with `GROQ_API_KEY` set; the dashboard must **not** say "AI was unavailable".
- [ ] MyCareersFuture: `python backend\test_live_jobs.py` prints real Singapore jobs.
- [ ] Supabase: after one game, `profiles` and `jobs` tables have new rows.
- [ ] QR code: scan with a real phone (see README, "Testing the QR code with your real phone") and the PDF downloads.
- [ ] Deployment: Vercel `/api/health` shows `"database": "supabase", "ai": "groq"`; both the Vercel and Render sites work end to end.
