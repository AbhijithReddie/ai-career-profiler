import { act, render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import App from "../../src/App.jsx";
import ErrorBoundary from "../../src/ErrorBoundary.jsx";

// ---------- A fake backend that answers like the Flask API ----------

const QUESTIONS = ["saturday", "zombie", "first_week", "hawker", "superpower", "office", "mrt"];

function question(id, number) {
  return { done: false, number, max: 7, question: { id, emoji: "🙂", text: `Question about ${id}?`,
    options: Array.from({ length: 8 }, (_, i) => `${id} option ${i + 1}`) } };
}

const MATCHES = [
  { id: "data_analyst", name: "Data Analyst", emoji: "📈", category: "Technology", category_id: "tech", fit: 91,
    reason: "You love numbers.", path: { type: "open", label: "🟢 Open to everyone", note: "Anyone can start." } },
  { id: "teacher", name: "Teacher", emoji: "🍎", category: "Education", category_id: "education", fit: 80,
    reason: "You enjoy explaining.", path: { type: "bridge", label: "🟡 Bridge path", note: "1-2 years." } },
  { id: "chef", name: "Chef", emoji: "👨‍🍳", category: "Hospitality", category_id: "hospitality", fit: 70,
    reason: "Hands-on.", path: { type: "open", label: "🟢 Open to everyone", note: "Anyone can start." } },
];

function careerCard(match) {
  return { ...match, overall_fit: 75, personality_fit: match.fit, skills_ready: 40, have_skills: ["Excel"],
           missing_skills: ["SQL"], route: "Take a course." };
}

const STORY = {
  reveal_message: "Congratulations on finishing! Try a small data project to see what you enjoy.",
  headline: "Numbers person with a plan", summary: "You like data.", ai_used: true,
  strengths: [{ title: "Analytical", detail: "You chose the data options." }],
  transferable_skills: ["Excel", "Communication"],
  careers: MATCHES.map((m) => ({ id: m.id, why: `Why ${m.name}.`, first_step: "Start." })),
  gap_plan: [{ skill: "SQL", how: "Take a beginner SQL course." }],
  roadmap: [{ step: "This month", action: "Learn SQL." }], singapore_tip: "Use SkillsFuture Credit.",
};

function fakeBackend(overrides = {}) {
  const calls = [];
  const handler = async (url, options = {}) => {
    const path = new URL(url).pathname;
    const body = options.body ? JSON.parse(options.body) : null;
    calls.push({ path, body });
    const reply = (data, status = 200) => ({ ok: status === 200, status, json: async () => data });
    if (overrides[path]) return overrides[path](body, reply, calls);
    if (path === "/api/health") return reply({ status: "ok", ai: "groq", locked: false });
    if (path === "/api/about") {
      return reply({ study: { levels: { finished: "Finished studying", preu: "Pre-university", secondary: "Secondary" },
        tracks: { preu: { jc: "Junior College" } }, years: { jc: { "2": "JC2" } },
        subjectLevels: { jc: "H2" }, subjects: { chem: "Chemistry", physics: "Physics", unsure: "Not sure" },
        fields: { it_eng: "Computing / IT" }, completed: { degree: "Bachelor's degree" },
        statuses: { fresher: "Fresher", working: "Working professional" } } });
    }
    if (path === "/api/next") {
      const n = body.answers.length;
      return reply(n >= 6 ? { done: true, traits: [] } : question(QUESTIONS[n], n + 1));
    }
    if (path === "/api/match") {
      return reply({ matches: MATCHES, ai_used: true, traits: ["💻 Tech builder"], dream: null, signature: "sig" });
    }
    if (path === "/api/result") {
      const chosen = careerCard(MATCHES.find((m) => m.id === body.career_id) || MATCHES[0]);
      return reply({ profile_id: "p1", report_url: "https://api.example/r/p1", analysis: STORY,
        profile: { name: body.name, chosen, matches: MATCHES.map(careerCard),
                   education: { level: "Bachelor's degree", field: "IT / Engineering" }, career_skills: ["SQL"],
                   interests: { "💻 Tech builder": 90 }, soft_skills: { Teamwork: 60 } } });
    }
    if (path === "/api/careers") {
      return reply({ categories: { health: "Healthcare", sports: "Sports" }, careers: [
        { id: "doctor", name: "Doctor", emoji: "🩺", category: "health", aliases: [], titles: ["Cardiologist"] },
        { id: "athlete", name: "Athlete / Sportsperson", emoji: "🏅", category: "sports", aliases: ["cricketer"] }] });
    }
    if (path === "/api/dream/quiz") {
      return reply({ ai_used: true, questions: Array.from({ length: 7 }, (_, i) => ({
        question: `Challenge ${i + 1} for ${body.career_id}`, options: ["W", "X", "Y", "Z"], answer: 1, why: `Because ${i}` })) });
    }
    if (path === "/api/dream/result") {
      const chosen = { id: body.career_id, name: "Doctor", emoji: "🩺", category: "Healthcare" };
      return reply({ profile_id: "p2", report_url: "https://api.example/r/p2",
        analysis: { reveal_message: `You scored ${body.score}/${body.total}.` },
        roadmap: { steps: [{ title: "Plan your subjects", detail: "Pick sciences." }], do: "Shadow a doctor.", dont: "" },
        profile: { name: body.name, chosen, matches: [chosen], career_skills: ["Biology"],
                   dream: { score: body.score, total: body.total, label: "Strong start", level: 3 },
                   nearby: [{ id: "nurse", name: "Nurse" }] } });
    }
    if (path === "/api/jobs") {
      return reply({ jobs: [], total_found: 0, search_term: "data analyst", message: "No jobs today.",
                     search_url: "https://www.mycareersfuture.gov.sg/" });
    }
    return reply({ error: "Not found" }, 404);
  };
  vi.spyOn(globalThis, "fetch").mockImplementation(handler);
  return calls;
}

async function startGame(user) {
  render(<ErrorBoundary><App /></ErrorBoundary>);
  await user.click(await screen.findByRole("button", { name: "Play" }));
  await user.click(await screen.findByRole("button", { name: "Continue" }));
  await screen.findByRole("heading", { name: "Where are you right now?" });
}

async function fillAbout(user) {
  await user.click(screen.getByRole("radio", { name: /Fresh graduate/ }));
  await user.click(screen.getByRole("button", { name: "Bachelor's degree" }));
  await user.click(screen.getByRole("button", { name: "Computing / IT" }));
  await user.click(screen.getByRole("button", { name: "Continue →" }));
  await user.click(await screen.findByRole("button", { name: /Not yet, help me discover/ }));
}

async function answerAll(user) {
  for (let i = 0; i < 6; i++) {
    await screen.findByText(`Question ${i + 1} · the AI may guess early 👀`);
    await user.click(screen.getAllByRole("button", { name: /option 1$/ })[0]);
  }
}

// ---------- Tests ----------

describe("Career Orbit", () => {
  it("asks only the questions that fit the chosen life stage", async () => {
    const user = userEvent.setup();
    fakeBackend();
    await startGame(user);
    expect(screen.queryByRole("button", { name: "Continue →" })).not.toBeInTheDocument();
    const school = screen.getByRole("radio", { name: /School student/ });
    await user.click(school);
    expect(school).toHaveAttribute("aria-checked", "true");
    expect(screen.getByRole("button", { name: "Continue →" })).toBeDisabled();
    expect(screen.queryByRole("group", { name: "Highest qualification" })).not.toBeInTheDocument();
    const preu = screen.getByRole("button", { name: "Pre-university" });
    await user.click(preu);
    expect(preu).toHaveAttribute("aria-pressed", "true");
    await user.click(screen.getByRole("button", { name: "Junior College" }));
    await user.click(screen.getByRole("button", { name: "JC2" }));
    await user.click(screen.getByRole("button", { name: "Not sure" }));
    await user.click(screen.getByRole("button", { name: "Chemistry" }));
    expect(screen.getByRole("button", { name: "Not sure" })).toHaveAttribute("aria-pressed", "false");
    await user.click(screen.getByRole("button", { name: "Continue →" }));
    await user.click(await screen.findByRole("button", { name: /Not yet, help me discover/ }));
    expect(await screen.findByRole("heading", { name: /Question about/ })).toBeInTheDocument();
  });

  it("goes back to the home page from the logo and has no picture gallery on boarding", async () => {
    const user = userEvent.setup();
    fakeBackend();
    await startGame(user);
    await user.click(within(screen.getByRole("banner")).getByRole("link", { name: "Career Orbit" }));
    expect(await screen.findByRole("button", { name: "Play" })).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Play" }));
    expect(screen.queryByText(/illustrated stories/i)).not.toBeInTheDocument();
  });

  it("asks working players for their qualification and shows a job title box", async () => {
    const user = userEvent.setup();
    const calls = fakeBackend();
    await startGame(user);
    await user.click(screen.getByRole("radio", { name: /Experienced/ }));
    expect(screen.queryByRole("group", { name: "Which class are you in?" })).not.toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Bachelor's degree" }));
    await user.click(screen.getByRole("button", { name: "Computing / IT" }));
    await user.type(screen.getByLabelText("Current job title (optional)"), "Analyst");
    await user.click(screen.getByRole("button", { name: "Continue →" }));
    await user.click(await screen.findByRole("button", { name: /Not yet, help me discover/ }));
    await screen.findByRole("heading", { name: /Question about/ });
    const next = calls.find((c) => c.path === "/api/next").body;
    expect(next.stage).toBe("experienced");
    expect(next.about.study).toMatchObject({ level: "finished", status: "experienced", role: "Analyst" });
  });

  it("takes a player with a career in mind through the skill check to a roadmap", async () => {
    const user = userEvent.setup();
    const calls = fakeBackend();
    await startGame(user);
    await user.click(screen.getByRole("radio", { name: /Fresh graduate/ }));
    await user.click(screen.getByRole("button", { name: "Bachelor's degree" }));
    await user.click(screen.getByRole("button", { name: "Computing / IT" }));
    await user.click(screen.getByRole("button", { name: "Continue →" }));
    await user.click(await screen.findByRole("button", { name: /Yes, I have one in mind/ }));
    await user.type(await screen.findByLabelText("Which career?"), "cardio");
    await user.click(await screen.findByRole("radio", { name: /Cardiologist/ }));
    await user.click(screen.getByRole("button", { name: /Test-drive Cardiologist/ }));
    await user.click(await screen.findByRole("button", { name: "Start the skill check" }));
    for (let i = 0; i < 7; i++) {
      await screen.findByRole("heading", { name: `Challenge ${i + 1} for doctor` });
      expect(screen.getByText(["Warm-up", "Warm-up", "Building up", "Building up", "Building up", "Medium", "Medium"][i]))
        .toBeInTheDocument();
      await user.click(screen.getByRole("button", { name: i < 6 ? /X/ : /W/ }));
      await user.click(screen.getByRole("button", { name: i < 6 ? /Next challenge/ : /See my score/ }));
    }
    expect(await screen.findByRole("heading", { name: "Strong start" })).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: /See my roadmap/ }));
    expect(await screen.findByRole("heading", { name: "Scan for your full plan" })).toBeInTheDocument();
    expect(screen.getByText("Skill check 6/7 · Strong start")).toBeInTheDocument();
    expect(calls.find((c) => c.path === "/api/dream/quiz").body).toMatchObject({ career_id: "doctor", title: "Cardiologist" });
    expect(calls.find((c) => c.path === "/api/dream/result").body)
      .toMatchObject({ career_id: "doctor", title: "Cardiologist", score: 6, total: 7 });
    expect(calls.some((c) => c.path === "/api/next")).toBe(false);
  });

  it("plays a full game: questions, AI guess, career plan and QR part", async () => {
    const user = userEvent.setup();
    const calls = fakeBackend();
    await startGame(user);
    await fillAbout(user);
    await answerAll(user);
    expect(await screen.findByRole("heading", { name: "Data Analyst" })).toBeInTheDocument();
    expect(screen.getByText("Your strongest match")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Yes, that's me!" }));
    expect(await screen.findByRole("heading", { name: "Scan for your full plan" })).toBeInTheDocument();
    // the plan request carries the server's signature for the AI picks
    expect(calls.find((c) => c.path === "/api/result").body.signature).toBe("sig");
    expect(screen.getByRole("link", { name: /Open career pamphlet/ })).toBeInTheDocument();
    const plan = within(screen.getByRole("region", { name: "Data Analyst" }));
    expect(plan.getByText(STORY.reveal_message)).toBeInTheDocument();
    // The booth screen stays short: the detail lives behind the QR code
    expect(plan.queryByRole("region", { name: "Primary skills" })).not.toBeInTheDocument();
    expect(plan.queryByRole("heading", { name: "How to get there" })).not.toBeInTheDocument();
    expect(plan.getByRole("heading", { name: "Scan for your full plan" })).toBeInTheDocument();
    expect(calls.find((c) => c.path === "/api/match").body.about.study)
      .toMatchObject({ level: "finished", completed: "degree", field: "it_eng", status: "fresher" });
    await user.click(screen.getByRole("button", { name: "Back to Home" }));
    expect(within(screen.getByRole("banner")).getByRole("img", { name: "Career Orbit" })).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "Find what fits. See where it leads." })).toBeInTheDocument();
    expect(screen.getAllByRole("button")).toEqual([screen.getByRole("button", { name: "Play" })]);
  });

  it("requests a plan only after the visitor chooses a career", async () => {
    const user = userEvent.setup();
    const calls = fakeBackend();
    await startGame(user);
    await fillAbout(user);
    await answerAll(user);
    await screen.findByRole("heading", { name: "Data Analyst" });
    expect(calls.filter((c) => c.path === "/api/result")).toHaveLength(0);
    await user.click(screen.getByRole("button", { name: "Show another match" }));
    expect(calls.filter((c) => c.path === "/api/result")).toHaveLength(0);
    await user.click(screen.getByRole("button", { name: "Yes, that's me!" }));
    await screen.findByText("Scan for your full plan");
    expect(calls.filter((c) => c.path === "/api/result").map((c) => c.body.career_id)).toEqual(["teacher"]);
  });

  it("ignores a double tap on an answer", async () => {
    const user = userEvent.setup();
    const calls = fakeBackend();
    await startGame(user);
    await fillAbout(user);
    await screen.findByText("Question 1 · the AI may guess early 👀");
    await user.dblClick(screen.getAllByRole("button", { name: /option 1$/ })[0]);
    await screen.findByText("Question 2 · the AI may guess early 👀");
    const answered = calls.filter((c) => c.path === "/api/next").map((c) => c.body.answers.length);
    expect(answered).toEqual([0, 1]);
  });

  it("keeps the game after a page refresh", async () => {
    const user = userEvent.setup();
    fakeBackend();
    await startGame(user);
    await fillAbout(user);
    await screen.findByText("Question 1 · the AI may guess early 👀");
    await user.click(screen.getAllByRole("button", { name: /option 1$/ })[0]);
    await screen.findByText("Question 2 · the AI may guess early 👀");
    screen.getByText("Question 2 · the AI may guess early 👀");
    // simulate a refresh: throw the page away and load it again
    document.body.innerHTML = "";
    render(<App />);
    expect(await screen.findByText("Question 2 · the AI may guess early 👀")).toBeInTheDocument();
  });

  it("reveals ranked careers one at a time and lets the visitor review them", async () => {
    const user = userEvent.setup();
    fakeBackend();
    await startGame(user);
    await fillAbout(user);
    await answerAll(user);
    await screen.findByRole("heading", { name: "Data Analyst" });
    expect(screen.queryByRole("heading", { name: "Teacher" })).not.toBeInTheDocument();
    expect(screen.queryByRole("heading", { name: "Chef" })).not.toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Show another match" }));
    expect(screen.getByRole("heading", { name: "Teacher" })).toBeInTheDocument();
    expect(screen.queryByRole("heading", { name: "Data Analyst" })).not.toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Show another match" }));
    expect(screen.getByRole("heading", { name: "Chef" })).toBeInTheDocument();
    expect(screen.queryByRole("heading", { name: "Teacher" })).not.toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Review from the first match" }));
    expect(screen.getByRole("heading", { name: "Data Analyst" })).toBeInTheDocument();
  });

  it("offers Try again when the AI matching fails", async () => {
    const user = userEvent.setup();
    let failures = 1;
    fakeBackend({
      "/api/match": (body, reply) => (failures-- > 0 ? reply({ error: "Server busy" }, 500)
        : reply({ matches: MATCHES, ai_used: true, traits: [], dream: null, signature: "sig" })),
    });
    await startGame(user);
    await fillAbout(user);
    await answerAll(user);
    expect(await screen.findByText("Server busy")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Try again" }));
    expect(await screen.findByRole("heading", { name: "Data Analyst" })).toBeInTheDocument();
  });

  it("explains a missing QR code when the result could not be saved", async () => {
    const user = userEvent.setup();
    fakeBackend({
      "/api/result": (body, reply) => reply({ profile_id: null, report_url: null, analysis: STORY,
        profile: { name: "", chosen: careerCard(MATCHES[0]), matches: MATCHES.map(careerCard),
                   education: { level: "Bachelor's degree", field: "IT" }, skills: [],
                   experience: { summary: "Internship" }, interests: {}, soft_skills: {} } }),
    });
    await startGame(user);
    await fillAbout(user);
    await answerAll(user);
    await user.click(await screen.findByRole("button", { name: "Yes, that's me!" }));
    expect(await screen.findByText("Your career pamphlet could not be saved.")).toBeInTheDocument();
  });

  it("shows a friendly screen instead of a blank page if a screen crashes", async () => {
    vi.spyOn(console, "error").mockImplementation(() => {});
    function Broken() { throw new Error("boom"); }
    render(<ErrorBoundary><Broken /></ErrorBoundary>);
    expect(screen.getByText("Oops, something went wrong")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Start again/ })).toBeInTheDocument();
  });

  it("says clearly when the server cannot be reached", async () => {
    vi.spyOn(globalThis, "fetch").mockRejectedValue(new TypeError("offline"));
    await act(async () => { render(<App />); });
    await userEvent.setup().click(screen.getByRole("button", { name: "Play" }));
    expect(await screen.findByText(/Can't reach the server/)).toBeInTheDocument();
  });
});
