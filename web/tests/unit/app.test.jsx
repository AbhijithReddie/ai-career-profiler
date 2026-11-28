import { act, render, screen, waitFor } from "@testing-library/react";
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
      return reply({ education: { degree: "Bachelor's degree" }, field: { it_eng: "IT / Engineering" },
                     experience: { internship: "Internship" }, skills: { it_eng: ["SQL", "Python"] } });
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
        profile: { name: body.name, chosen, matches: MATCHES.map(careerCard), education: { field: "IT / Engineering" },
                   interests: { "💻 Tech builder": 90 }, soft_skills: { Teamwork: 60 } } });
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
  await user.click(await screen.findByRole("button", { name: /Fresh graduate/ }));
  await screen.findByText(/First, a little about you/);
}

async function fillAbout(user) {
  await user.click(screen.getByRole("button", { name: "Bachelor's degree" }));
  await user.click(screen.getByRole("button", { name: "IT / Engineering" }));
  await user.click(screen.getByRole("button", { name: "Internship" }));
  await user.click(screen.getByRole("button", { name: /Start the questions/ }));
}

async function answerAll(user) {
  for (let i = 0; i < 6; i++) {
    await screen.findByText(`Question ${i + 1} · the AI may guess early 👀`);
    await user.click(screen.getAllByRole("button", { name: /option 1$/ })[0]);
  }
}

// ---------- Tests ----------

describe("AI Career Profiler", () => {
  it("asks for the required About-you answers and marks chosen chips for screen readers", async () => {
    const user = userEvent.setup();
    fakeBackend();
    await startGame(user);
    await user.click(screen.getByRole("button", { name: /Start the questions/ }));
    expect(screen.getByRole("alert")).toHaveTextContent("Please answer the questions marked with *.");
    const degree = screen.getByRole("button", { name: "Bachelor's degree" });
    expect(degree).toHaveAttribute("aria-pressed", "false");
    await user.click(degree);
    expect(degree).toHaveAttribute("aria-pressed", "true");
    expect(screen.queryByRole("alert")).not.toBeInTheDocument();
  });

  it("plays a full game: questions, AI guess, career plan and QR part", async () => {
    const user = userEvent.setup();
    const calls = fakeBackend();
    await startGame(user);
    await fillAbout(user);
    await answerAll(user);
    expect(await screen.findByRole("heading", { name: "Data Analyst" })).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "Careers worth exploring" })).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "See roadmap for Data Analyst" }));
    expect(await screen.findByRole("heading", { name: "Scan for your full plan" })).toBeInTheDocument();
    // the plan request carries the server's signature for the AI picks
    expect(calls.find((c) => c.path === "/api/result").body.signature).toBe("sig");
    expect(screen.getByRole("link", { name: /Open career pamphlet/ })).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Back to Home" }));
    expect(screen.getByRole("heading", { name: "AI Career Profiler" })).toBeInTheDocument();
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
    await user.click(screen.getByRole("button", { name: "See roadmap for Data Analyst" }));
    await screen.findByText("Scan for your full plan");
    expect(calls.filter((c) => c.path === "/api/result")).toHaveLength(1);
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

  it("shows multiple career ideas at once", async () => {
    const user = userEvent.setup();
    fakeBackend();
    await startGame(user);
    await fillAbout(user);
    await answerAll(user);
    await screen.findByRole("heading", { name: "Data Analyst" });
    expect(screen.getByRole("heading", { name: "Teacher" })).toBeInTheDocument();
    expect(screen.getByRole("heading", { name: "Chef" })).toBeInTheDocument();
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
                   education: { field: "IT" }, interests: {}, soft_skills: {} } }),
    });
    await startGame(user);
    await fillAbout(user);
    await answerAll(user);
    await user.click(await screen.findByRole("button", { name: "See roadmap for Data Analyst" }));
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
