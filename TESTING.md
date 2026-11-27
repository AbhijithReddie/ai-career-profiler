# AI Career Profiler – Test Report

## How to run the tests

```powershell
cd C:\Users\abhij\Downloads\ai-career-profiler
python tests\run_tests.py
```

The tests run offline and cost nothing: only the network calls to Groq and MyCareersFuture are replaced by fakes (the real LangChain chain still runs), and the database runs in memory. The Streamlit app is driven with Streamlit's built-in `AppTest`, so no browser is needed.

**Latest result: 33 passed, 0 failed (about 6 seconds).**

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
| 22 | `test_api_key_is_enforced` | Requests without the API key are refused (401) |

### Task 4 – Full app, end to end (`tests/test_app.py`)
| # | Test | Checks |
|---|---|---|
| 23 | `test_full_journey_fresher` | Welcome → game → guess → About you (blocked until required answers given) → dashboard with all sections, 3 tabs and job links |
| 24 | `test_working_professional_journey` | Same journey for a working professional; years of experience saved |
| 25 | `test_not_quite_offers_other_guesses` | "Not quite" shows 3 different guesses, then the "hard to read" picker |
| 26 | `test_undo_goes_back_one_question` | Undo returns to the previous question |
| 27 | `test_qr_code_gives_report_on_phone` | Dashboard shows a QR code and no download button; the QR link opens the phone page and returns the PDF |
| 28 | `test_server_down_shows_clear_message` | If the backend is not running, the welcome page says so clearly |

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
| Long answer options were cut off with "…" | Streamlit button text does not wrap | CSS to wrap button text |
| "Excel" matched "Excellent communication" | Substring matching | Whole-word skill matching |
| `streamlit` blocked by Windows Smart App Control | The `streamlit.exe` launcher is blocked | Start with `python -m streamlit run app.py` |
| Old frontend talking to new backend | Old files left after unzipping | Clear "can't reach server / server error" messages; replace the whole folder |
| Health check stuck on an old answer | Check was cached for any server address | Cache keyed on the server address |

## Still to verify live (needs your keys / network)
These are covered by automated tests with fakes, but should be checked once for real:
- [ ] Groq: run with `GROQ_API_KEY` set; the dashboard must **not** say "AI was unavailable".
- [ ] MyCareersFuture: `python backend\test_live_jobs.py` prints real Singapore jobs.
- [ ] Supabase: after one game, `profiles` and `jobs` tables have new rows.
- [ ] QR code: scan with a real phone (see README, "Testing the QR code with your real phone") and the PDF downloads.
- [ ] Deployment: Vercel `/api/health` shows `"database": "supabase", "ai": "groq"`; the Render site works end to end.
