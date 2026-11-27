"""
End-to-end tests: the real Streamlit app talking to the real Flask backend
(with fake Groq and fake MyCareersFuture so it runs offline).
Uses Streamlit's built-in AppTest, so no browser is needed.
Run:  python tests/run_tests.py
"""

import os
import threading
import time

from helpers import ROOT, install_fakes

install_fakes()

from streamlit.testing.v1 import AppTest  # noqa: E402

from app import app as flask_app  # noqa: E402
import requests  # noqa: E402

PORT = 5099
os.environ["BACKEND_URL"] = f"http://127.0.0.1:{PORT}"
os.environ.pop("APP_PASSWORD", None)
threading.Thread(target=lambda: flask_app.run(port=PORT, use_reloader=False), daemon=True).start()
time.sleep(1)

APP_FILE = str(ROOT / "frontend" / "app.py")


def widget(app_test, kind, key):
    return next(item for item in app_test.get(kind) if item.key == key)


def fill_about(app_test, working=False):
    widget(app_test, "button_group", "about_education").set_value("degree")
    widget(app_test, "button_group", "about_field").set_value("it_eng")
    if working:
        widget(app_test, "button_group", "about_years").set_value("3_5")
    else:
        widget(app_test, "button_group", "about_experience").set_value("internship")
    app_test.run()                                          # skill chips appear once a field is chosen
    chips = app_test.session_state.about_options["skills"]["it_eng"]
    widget(app_test, "button_group", "about_skills_it_eng").set_value(chips[:2])
    app_test.run()


def start_questions(app_test):
    next(b for b in app_test.button if "Start the questions" in b.label).click().run()


def play_until_reveal(app_test, stage="fresher", option=0, working=False):
    app_test.text_input(key="name_input").set_value("Tester").run()
    app_test.button(key=f"stage_{stage}").click().run()
    assert app_test.session_state.page == "about", "About you comes before the questions"
    fill_about(app_test, working)
    start_questions(app_test)
    questions = 0
    while app_test.session_state.page == "quiz":
        question_id = app_test.session_state.current["question"]["id"]
        app_test.button(key=f"opt_{question_id}_{option}").click().run()
        questions += 1
        assert not app_test.exception, app_test.exception
    return questions


def all_markdown(app_test):
    return " ".join(item.value for item in app_test.markdown)


def open_plan(app_test):
    next(b for b in app_test.button if "See my career plan" in b.label).click().run()
    assert not app_test.exception, app_test.exception
    assert app_test.session_state.page == "result"


def next_part(app_test):
    next(b for b in app_test.button if b.label.startswith("Next:")).click().run()
    assert not app_test.exception, app_test.exception


def test_about_you_is_required_before_questions():
    app_test = AppTest.from_file(APP_FILE, default_timeout=60).run()
    app_test.button(key="stage_fresher").click().run()
    start_questions(app_test)
    assert app_test.session_state.page == "about", "must not start without the required answers"
    assert "marked with *" in app_test.error[0].value


def test_full_journey_fresher():
    app_test = AppTest.from_file(APP_FILE, default_timeout=60).run()
    assert not app_test.error, "backend should be reachable"
    questions = play_until_reveal(app_test, "fresher")
    assert 6 <= questions <= 9
    assert app_test.session_state.page == "reveal"
    text = all_markdown(app_test)
    assert app_test.session_state.current["matches"][0]["name"] in text
    assert "your personal career plan" in text, "the guess page must say there is more to come"

    open_plan(app_test)
    assert app_test.session_state.part == "fit"
    expected_by_part = {
        "fit": ["Why you fit", "Overall fit", "Your strengths", "Your top careers", "Your interests",
                "Your soft skills", "Transferable skills"],
        "path": ["Your path from", "The usual route", "Skills you have", "Skills to build",
                 "Courses & ways to close the gap", "learning roadmap"],
        "jobs": ["Real jobs for you", "Apply on MyCareersFuture"],
        "home": ["Scan to download your career plan"],
    }
    for part, expected in expected_by_part.items():
        assert app_test.session_state.part == part
        text = all_markdown(app_test)
        for phrase in expected:
            assert phrase in text, (part, phrase)
        if part != "home":
            next_part(app_test)
    assert any("next player" in b.label for b in app_test.button)


def test_plan_parts_can_be_opened_directly():
    app_test = AppTest.from_file(APP_FILE, default_timeout=60).run()
    play_until_reveal(app_test, "fresher")
    open_plan(app_test)
    app_test.button(key="part_jobs").click().run()
    assert app_test.session_state.part == "jobs"
    assert "Real jobs for you" in all_markdown(app_test)


def test_working_professional_journey():
    app_test = AppTest.from_file(APP_FILE, default_timeout=60).run()
    play_until_reveal(app_test, "working", option=2, working=True)
    open_plan(app_test)
    assert app_test.session_state.result["profile"]["experience"]["years"] == 3


def test_not_quite_offers_other_guesses():
    app_test = AppTest.from_file(APP_FILE, default_timeout=60).run()
    play_until_reveal(app_test, "student", option=1)
    names = []
    for _ in range(3):
        names.append(app_test.session_state.current["matches"][app_test.session_state.guess]["name"])
        next(b for b in app_test.button if "Not quite" in b.label).click().run()
    assert len(set(names)) == 3
    assert "hard to read" in all_markdown(app_test)


def test_undo_goes_back_one_question():
    app_test = AppTest.from_file(APP_FILE, default_timeout=60).run()
    app_test.button(key="stage_fresher").click().run()
    fill_about(app_test)
    start_questions(app_test)
    first = app_test.session_state.current["question"]["id"]
    app_test.button(key=f"opt_{first}_0").click().run()
    next(b for b in app_test.button if "Undo" in b.label).click().run()
    assert app_test.session_state.current["question"]["id"] == first
    assert app_test.session_state.answers == []


def test_matching_step_can_run_again_safely():
    app_test = AppTest.from_file(APP_FILE, default_timeout=60).run()
    play_until_reveal(app_test, "fresher")
    answers = list(app_test.session_state.answers)
    # Re-entering the AI matching step (e.g. a refresh) must not crash or change the answers
    app_test.session_state.page = "matching"
    app_test.run()
    assert not app_test.exception, app_test.exception
    assert app_test.session_state.page == "reveal"
    assert app_test.session_state.answers == answers


def test_qr_code_gives_report_on_phone():
    app_test = AppTest.from_file(APP_FILE, default_timeout=60).run()
    play_until_reveal(app_test, "fresher")
    open_plan(app_test)
    app_test.button(key="part_home").click().run()
    text = all_markdown(app_test)
    assert "Scan to download your career plan" in text
    assert "data:image/svg+xml" in text                                  # the QR code image
    assert not any("Download" in b.label for b in app_test.button)       # no download on the booth screen

    report_url = app_test.session_state.result["report_url"]
    phone = requests.Session()                                           # acts like the phone
    page = phone.get(report_url, timeout=10)
    assert page.status_code == 200 and "report.pdf" in page.text
    pdf = phone.get(report_url + "/report.pdf", timeout=10)
    assert pdf.headers["Content-Type"] == "application/pdf" and pdf.content.startswith(b"%PDF")


def test_server_down_shows_clear_message():
    os.environ["BACKEND_URL"] = "http://127.0.0.1:5999"      # nothing runs here
    try:
        app_test = AppTest.from_file(APP_FILE, default_timeout=60).run()
        assert app_test.error and "Can't reach the server" in app_test.error[0].value
    finally:
        os.environ["BACKEND_URL"] = f"http://127.0.0.1:{PORT}"
